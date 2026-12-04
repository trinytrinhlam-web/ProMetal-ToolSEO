"""T-143 yêu cầu 6–8: kho đếm lượt, sổ ảnh đã gửi (``seo_app.storage.image_usage``).

Điều kiện Lá Chắn: LC-T140-7 (kho qua ``sqlite_file.guard``, ngày UTC, ước tính trước khi gọi, ghi
trước khi gửi, 3036 ghi đầy, trần 9.000), LC-T141-12 (ghi **mỗi** request Gemini trước khi gửi),
LC-T140-11 (sổ ảnh ≤ 10.000 dòng, không dùng để mở file). File kho trong thư mục tạm.
"""

from __future__ import annotations

import os
import sqlite3
import threading
from contextlib import closing
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from seo_app.ai.limits import pacific_day  # khóa ngày của sổ đếm Gemini (T-148)
from seo_app.config import PROJECT_ROOT
from seo_app.images.autopick import ImageFingerprint
from seo_app.images.data_dir import MSG_DATA_DIR_LINK
from seo_app.images.folders import ImageEntry, ImageRef
from seo_app.storage import image_usage
from seo_app.storage.image_usage import (
    NEURON_DAILY_CAP,
    ImageUsageError,
    ImageUsageStore,
    UsageLimitReached,
    estimate_neurons,
    utc_day,
)

VN = ZoneInfo("Asia/Ho_Chi_Minh")
MODEL = "gemini-3.8-flash"
NOW = datetime(2026, 11, 19, 3, 0, tzinfo=UTC)


def link_dir(link: Path, target: Path) -> None:
    """Liên kết thư mục không cần quyền quản trị: junction trên Windows, symlink trên Mac/Linux."""
    if os.name == "nt":
        import _winapi

        _winapi.CreateJunction(str(target), str(link))
    else:
        os.symlink(target, link, target_is_directory=True)


def raw_sql(path: Path, *statements: str) -> None:
    with closing(sqlite3.connect(path)) as conn, conn:
        for sql in statements:
            conn.execute(sql)


@pytest.fixture
def project(tmp_path: Path, monkeypatch) -> Path:
    root = tmp_path / "du-an"
    root.mkdir()
    monkeypatch.setattr(image_usage, "PROJECT_ROOT", root)
    return root


@pytest.fixture
def store(project: Path) -> ImageUsageStore:
    return ImageUsageStore(path=project / "data" / "image_usage.sqlite", clock=lambda: NOW)


def entry(rel: str, *, size: int = 100, modified: float = 1_763_500_000.0) -> ImageEntry:
    ref = ImageRef(0, rel)
    return ImageEntry(ref, ref.name, size, modified)


# ================================================================ ước tính neuron


@pytest.mark.parametrize(
    ("steps", "width", "height", "expected"),
    [(4, 1024, 1024, 57.6), (8, 1024, 1024, 96.0), (1, 512, 512, 14.4), (4, 1025, 1024, 67.2)],
    ids=["4-buoc", "8-buoc", "1-o", "lam-tron-len"],
)
def test_uoc_tinh_neuron(steps, width, height, expected):
    assert estimate_neurons(steps, width, height) == pytest.approx(expected)


@pytest.mark.parametrize("steps", [0, 9, True, 4.0, "4", None], ids=str)
def test_so_buoc_sai_bi_tu_choi(steps):
    with pytest.raises(ValueError):
        estimate_neurons(steps)


# ================================================================ neuron Cloudflare


def test_ghi_truoc_khi_gui_va_giu_khi_lenh_loi(store):
    reservation = store.reserve_cloudflare_image(4)
    # Lệnh tạo ảnh lỗi mạng, hết giờ sau khi gửi: không có bước «trả lại»; số đã ghi vẫn còn.
    again = ImageUsageStore(path=store.path, clock=lambda: NOW)
    today = again.cloudflare_today()
    assert (today.neurons, today.images) == (pytest.approx(57.6), 1)
    assert reservation.day == date(2026, 11, 19)


def test_ngay_utc_doi_luc_7_gio_sang_viet_nam(store):
    before = datetime(2026, 11, 20, 6, 59, 59, tzinfo=VN)  # 23:59:59 UTC ngày 19
    after = datetime(2026, 11, 20, 7, 0, 0, tzinfo=VN)  # 00:00 UTC ngày 20
    store.reserve_cloudflare_image(4, now=before)
    store.reserve_cloudflare_image(4, now=before)
    store.reserve_cloudflare_image(4, now=after)
    assert store.cloudflare_today(before).images == 2
    assert store.cloudflare_today(after).images == 1
    assert utc_day(before) == date(2026, 11, 19) and utc_day(after) == date(2026, 11, 20)


def test_cham_tran_9000_thi_khong_ghi_khong_gui(store):
    count = 0
    with pytest.raises(UsageLimitReached):
        for _ in range(200):  # quá 156 lượt: kho không ghi, không chặn thì test hỏng chứ không treo
            store.reserve_cloudflare_image(4)
            count += 1
    assert count == int(NEURON_DAILY_CAP // 57.6) == 156
    today = store.cloudflare_today()
    assert today.images == 156 and today.neurons <= NEURON_DAILY_CAP
    assert today.images_left() == 0


def test_3036_ghi_day_ca_ngay(store):
    store.reserve_cloudflare_image(4)
    store.mark_cloudflare_day_full()
    assert store.cloudflare_today().remaining == 0
    with pytest.raises(UsageLimitReached):
        store.reserve_cloudflare_image(1)
    tomorrow = NOW + timedelta(days=1)
    assert store.reserve_cloudflare_image(4, now=tomorrow).day == date(2026, 11, 20)


def test_sua_theo_co_anh_that(store):
    reservation = store.reserve_cloudflare_image(4)
    store.settle_cloudflare_image(reservation, 2048, 1024)  # 8 ô
    assert store.cloudflare_today().neurons == pytest.approx(8 * 4.8 + 4 * 9.6)
    small = store.reserve_cloudflare_image(4)
    store.settle_cloudflare_image(small, 512, 512)  # 1 ô
    assert store.cloudflare_today().neurons == pytest.approx(76.8 + 4.8 + 38.4)


def test_sua_theo_co_anh_dung_ngay_cua_lan_ghi(store):
    late = datetime(2026, 11, 19, 23, 59, tzinfo=UTC)
    reservation = store.reserve_cloudflare_image(4, now=late)
    store.settle_cloudflare_image(reservation, 2048, 2048)
    assert store.cloudflare_today(late).neurons == pytest.approx(16 * 4.8 + 38.4)
    assert store.cloudflare_today(late + timedelta(minutes=2)).neurons == 0


def test_thoi_diem_phai_kem_mui_gio(store):
    with pytest.raises(ValueError):
        store.reserve_cloudflare_image(4, now=datetime(2026, 11, 19, 3, 0))


def test_hai_luong_cung_ghi_khong_mat_lan_nao(store):
    store.cloudflare_today()  # tạo file trước

    def work():
        for _ in range(5):
            ImageUsageStore(path=store.path, clock=lambda: NOW).reserve_cloudflare_image(4)

    threads = [threading.Thread(target=work) for _ in range(6)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert store.cloudflare_today().images == 30


# ================================================================ lần gọi Gemini


def test_moi_request_gemini_ghi_mot_lan(store):
    day = pacific_day(NOW)
    assert [store.record_gemini_request(day, MODEL) for _ in range(3)] == [1, 2, 3]
    store.record_gemini_request(day, "gemini-3.8-flash-lite")
    assert store.gemini_requests(day, MODEL) == 3
    assert store.gemini_requests(day) == 4


def test_tran_gemini_khong_ghi_khi_da_toi(store):
    day = pacific_day(NOW)
    store.record_gemini_request(day, MODEL, cap=2)
    store.record_gemini_request(day, MODEL, cap=2)
    with pytest.raises(UsageLimitReached):
        store.record_gemini_request(day, MODEL, cap=2)
    assert store.gemini_requests(day, MODEL) == 2
    assert store.record_gemini_request(day, MODEL) == 3  # cap 0: chưa biết trần, không chặn


# Mỗi cặp: hai thời điểm UTC sát nhau quanh nửa đêm giờ Thái Bình Dương (ngày Google đặt lại hạn
# mức), quanh hai mốc đổi giờ mùa hè của Mỹ năm 2026 (08/3 và 01/11).
PACIFIC_EDGES = {
    "truoc-doi-gio-thang-3": ("2026-03-08T07:59:59", "2026-03-08T08:00:00", "2026-03-07"),
    "sau-doi-gio-thang-3": ("2026-03-09T06:59:59", "2026-03-09T07:00:00", "2026-03-08"),
    "truoc-doi-gio-thang-11": ("2026-11-01T06:59:59", "2026-11-01T07:00:00", "2026-10-31"),
    "sau-doi-gio-thang-11": ("2026-11-02T07:59:59", "2026-11-02T08:00:00", "2026-11-01"),
}


@pytest.mark.parametrize("edge", list(PACIFIC_EDGES), ids=list(PACIFIC_EDGES))
def test_ngay_thai_binh_duong_qua_moc_doi_gio(store, edge):
    before_text, after_text, before_day = PACIFIC_EDGES[edge]
    before = datetime.fromisoformat(before_text).replace(tzinfo=UTC)
    after = datetime.fromisoformat(after_text).replace(tzinfo=UTC)
    assert pacific_day(before).isoformat() == before_day
    assert pacific_day(after) == pacific_day(before) + timedelta(days=1)
    store.record_gemini_request(pacific_day(before), MODEL)
    store.record_gemini_request(pacific_day(before), MODEL)
    store.record_gemini_request(pacific_day(after), MODEL)
    assert store.gemini_requests(pacific_day(before), MODEL) == 2
    assert store.gemini_requests(pacific_day(after), MODEL) == 1


def test_gio_viet_nam_dat_lai_gemini_15h_mua_dong_14h_mua_he():
    winter = datetime(2026, 11, 19, 15, 0, tzinfo=VN)
    summer = datetime(2026, 7, 1, 14, 0, tzinfo=VN)
    for moment in (winter, summer):
        assert pacific_day(moment) == pacific_day(moment - timedelta(seconds=1)) + timedelta(days=1)


@pytest.mark.parametrize(
    ("day", "model"),
    [
        (datetime(2026, 11, 19, tzinfo=UTC), MODEL),  # datetime, không phải date
        ("2026-11-19", MODEL),
        (date(2026, 11, 19), ""),
        (date(2026, 11, 19), "gemini flash"),
        (date(2026, 11, 19), "a" * 101),
        (date(2026, 11, 19), None),
    ],
    ids=["datetime", "chu", "ten-rong", "co-dau-cach", "qua-dai", "none"],
)
def test_ngay_mo_hinh_sai_bi_tu_choi(store, day, model):
    with pytest.raises(ValueError):
        store.record_gemini_request(day, model)


# ================================================================ sổ ảnh đã gửi


def test_so_anh_ghi_va_doc_dau_van_tay(store):
    assert store.record_sent([entry("CT012/IMG_1.JPG"), entry("CT013/b.jpg", size=7)])
    assert store.used_fingerprints() == {
        ImageFingerprint("img_1.jpg", 100, 1_763_500_000),
        ImageFingerprint("b.jpg", 7, 1_763_500_000),
    }
    # Ảnh dời thư mục (cùng tên, cỡ, giờ sửa): vẫn một dòng.
    assert store.record_sent([entry("Kho/IMG_1.JPG")])
    assert store.sent_count() == 2


def test_so_anh_toi_da_10000_dong_bo_dong_cu_nhat(store):
    assert image_usage.MAX_SENT_IMAGES == 10_000
    first = [entry(f"A/{index:05d}.jpg") for index in range(10_000)]
    assert store.record_sent(first)
    assert store.record_sent([entry("B/moi-1.jpg"), entry("B/moi-2.jpg")])
    assert store.sent_count() == 10_000
    marks = store.used_fingerprints()
    names = {mark.name for mark in marks}
    assert {"moi-1.jpg", "moi-2.jpg"} <= names
    assert "00000.jpg" not in names and "00001.jpg" not in names
    assert "00002.jpg" in names


def test_ghi_lai_anh_cu_dua_len_dau_so(store, monkeypatch):
    monkeypatch.setattr(image_usage, "MAX_SENT_IMAGES", 3)
    store.record_sent([entry("A/1.jpg"), entry("A/2.jpg"), entry("A/3.jpg")])
    store.record_sent([entry("A/1.jpg")])  # gửi lại ảnh 1: thành mới nhất
    store.record_sent([entry("A/4.jpg")])
    assert {mark.name for mark in store.used_fingerprints()} == {"1.jpg", "3.jpg", "4.jpg"}


def test_so_anh_chi_nhan_image_entry(store):
    with pytest.raises(TypeError):
        store.record_sent([ImageRef(0, "A/1.jpg")])


def test_dong_sai_khuon_trong_so_bi_bo(store):
    store.record_sent([entry("A/1.jpg")])
    raw_sql(
        store.path,
        "INSERT INTO sent_images VALUES ('x.jpg', -1, 0, 0, 'A/x.jpg')",
        "INSERT INTO sent_images VALUES ('y.jpg', 'to', 0, 0, 'A/y.jpg')",
        "INSERT INTO sent_images VALUES ('', 1, 0, 0, 'A/z.jpg')",
    )
    assert {mark.name for mark in store.used_fingerprints()} == {"1.jpg"}


# ================================================================ file hỏng, liên kết


def test_file_hong_thi_tao_lai(store):
    store.path.parent.mkdir(parents=True)
    store.path.write_bytes(b"day khong phai sqlite" * 50)
    assert store.reserve_cloudflare_image(4).neurons == pytest.approx(57.6)
    assert store.reset_count == 1


@pytest.mark.parametrize(
    "change",
    [
        "CREATE TRIGGER t AFTER INSERT ON cf_usage BEGIN UPDATE cf_usage SET neurons = 0; END",
        "CREATE TABLE extra (x TEXT)",
        "CREATE VIEW v AS SELECT * FROM cf_usage",
        "CREATE INDEX i ON sent_images (rel_path)",
    ],
    ids=["trigger", "bang-la", "khung-nhin", "chi-muc"],
)
def test_cau_truc_la_thi_bo_file(store, change):
    store.reserve_cloudflare_image(4)
    raw_sql(store.path, change)
    assert store.cloudflare_today().neurons == 0  # file lạ bị bỏ, tạo lại
    assert store.reset_count >= 1
    store.reserve_cloudflare_image(4)
    assert store.cloudflare_today().images == 1


@pytest.mark.parametrize(
    "value",
    ["'nhieu'", "-5", "1e300", "9e999"],
    ids=["chu", "am", "qua-lon", "vo-cuc"],
)
def test_so_dem_sai_khuon_thi_bo_file(store, value):
    store.reserve_cloudflare_image(4)
    raw_sql(store.path, f"UPDATE cf_usage SET neurons = {value}")
    assert store.cloudflare_today().neurons == 0
    assert store.reset_count == 1


def test_data_la_lien_ket_thi_khong_ghi_gi(project, tmp_path):
    outside = tmp_path / "ben-ngoai"
    outside.mkdir()
    link_dir(project / "data", outside)
    store = ImageUsageStore(path=project / "data" / "image_usage.sqlite", clock=lambda: NOW)
    with pytest.raises(ImageUsageError) as caught:
        store.reserve_cloudflare_image(4)
    assert str(caught.value) == MSG_DATA_DIR_LINK
    with pytest.raises(ImageUsageError):
        store.record_gemini_request(pacific_day(NOW), MODEL)
    assert store.record_sent([entry("A/1.jpg")]) is False  # sổ ảnh: không ném lỗi
    assert store.used_fingerprints() == frozenset()
    assert list(outside.iterdir()) == []


def test_chinh_file_la_hard_link_thi_chi_go_lien_ket(store, tmp_path):
    # File ngoài là kho đếm đúng cấu trúc: không gỡ liên kết thì app ghi thẳng vào file ngoài
    # (file rác thì bước kiểm sức khỏe cũng bỏ, test không phân biệt được).
    outside_store = ImageUsageStore(
        path=tmp_path / "ngoai" / "image_usage.sqlite", clock=lambda: NOW
    )
    outside_store.cloudflare_today()
    before = outside_store.path.read_bytes()
    store.path.parent.mkdir(parents=True)
    os.link(outside_store.path, store.path)
    store.reserve_cloudflare_image(4)
    assert outside_store.path.read_bytes() == before
    assert outside_store.cloudflare_today().images == 0
    assert store.cloudflare_today().images == 1


def test_cau_truc_doi_sau_buoc_chuan_bi_van_bi_bat(store, monkeypatch):
    """Kiểm cấu trúc trong **cùng giao dịch** với thao tác: file bị đổi sau bước chuẩn bị (tab
    khác, chương trình khác) vẫn bị bỏ, trigger lạ không chạy."""
    create = image_usage._create_tables
    zero_out = (
        "CREATE TRIGGER t AFTER INSERT ON cf_usage BEGIN UPDATE cf_usage SET neurons = 0; END"
    )

    def create_then_tamper(path: Path) -> None:
        create(path)
        if store.reset_count == 0:
            raw_sql(path, zero_out)

    monkeypatch.setattr(image_usage, "_create_tables", create_then_tamper)
    store.reserve_cloudflare_image(4)
    assert store.reset_count == 1
    assert store.cloudflare_today().neurons == pytest.approx(57.6)
    with closing(sqlite3.connect(store.path)) as conn:
        assert conn.execute(
            "SELECT count(*) FROM sqlite_master WHERE type = 'trigger'"
        ).fetchone() == (0,)


def test_file_qua_co_thi_bo(store, monkeypatch):
    store.reserve_cloudflare_image(4)
    monkeypatch.setattr(image_usage, "_MAX_FILE_BYTES", store.path.stat().st_size - 1)
    assert store.cloudflare_today().images == 0
    assert store.reset_count == 1


def test_file_nhat_ky_la_lien_ket_thi_go(store, tmp_path):
    store.cloudflare_today()
    outside = tmp_path / "nhat-ky-ngoai"
    outside.write_bytes(b"giu nguyen")
    journal = store.path.with_name(store.path.name + "-journal")
    os.link(outside, journal)
    store.reserve_cloudflare_image(4)
    assert outside.read_bytes() == b"giu nguyen"


def test_loi_ghi_thi_bao_cau_co_dinh(store, monkeypatch):
    def refuse(*_args, **_kwargs):
        raise PermissionError(13, "Access is denied")

    monkeypatch.setattr(Path, "mkdir", refuse)
    with pytest.raises(ImageUsageError) as caught:
        store.reserve_cloudflare_image(4)
    assert str(store.path) not in str(caught.value)


# ================================================================ conftest (yêu cầu 7)


def test_conftest_tro_kho_ra_ngoai_du_an(request):
    assert "_never_touch_real_image_usage" in request.fixturenames
    default = image_usage.DEFAULT_IMAGE_USAGE_FILE
    assert not default.is_relative_to(PROJECT_ROOT)
    assert ImageUsageStore().path == default


def test_kho_mac_dinh_khong_ghi_vao_data_that():
    data = PROJECT_ROOT / "data"
    before = sorted(str(path) for path in data.rglob("*")) if data.exists() else []
    store = ImageUsageStore()
    store.reserve_cloudflare_image(4)
    store.record_gemini_request(date(2026, 11, 19), MODEL)
    store.record_sent([entry("A/1.jpg")])
    after = sorted(str(path) for path in data.rglob("*")) if data.exists() else []
    assert after == before
    assert store.path.is_file()
