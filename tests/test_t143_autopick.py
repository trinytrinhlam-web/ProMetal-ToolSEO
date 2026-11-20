"""T-143 yêu cầu 2–5, 8: tự chọn ảnh thư mục cho cả bài (``seo_app.images.autopick``).

Điều kiện Lá Chắn: LC-T140-11 (chỉ đọc tên: ``list_folder`` trang ≤ 200, tối đa 5 thư mục, 1.000
ảnh; không ``read_image_bytes``; không ``list_folder`` từ đường dẫn của nháp), LC-T140-12 (bản sửa
theo T-141: không tự duyệt, không đè «Để trống chỗ này» hay lựa chọn tay), LC-T141-4 (hàm gán ảnh
không ghi duyệt). Thư mục ảnh giả tạo trong ``tmp_path``; không mạng, không AI.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from seo_app.images import autopick
from seo_app.images.autopick import (
    REASON_DECIDED,
    REASON_NO_FOLDERS,
    REASON_NO_MATCH,
    REASON_NO_SUBJECT,
    REASON_SCAN_LIMIT,
    ImageFingerprint,
    ImageSlot,
    SlotFacets,
    pick_images,
    score,
)
from seo_app.images.folders import ImageEntry, ImageFolderError, ImageLibrary, ImageRef
from seo_app.images.tags import ImageTags, text_facets
from seo_app.storage.image_tags import ImageTagStore

BASE_TIME = 1_763_500_000  # giây kể từ epoch (11/2025), cho giờ sửa cố định


class SpyLibrary(ImageLibrary):
    """Thư viện ảnh thật trên thư mục tạm, ghi lại mọi lần gọi; mở file ảnh thì báo hỏng ca."""

    def __init__(self, folders, **kwargs):
        super().__init__(folders, **kwargs)
        self.listed: list[tuple[int, str, bool, int, int]] = []
        self.reads = 0
        self.stats = 0

    def list_folder(self, root_index, rel_dir="", *, page=1, page_size=48, recursive=False, **kw):
        self.listed.append((root_index, rel_dir, recursive, page, page_size))
        return super().list_folder(
            root_index, rel_dir, page=page, page_size=page_size, recursive=recursive, **kw
        )

    def read_image_bytes(self, ref):
        self.reads += 1
        raise AssertionError("tự chọn ảnh không được mở file ảnh")

    def stat_image(self, ref):
        self.stats += 1
        raise AssertionError("tự chọn ảnh chỉ đọc tên và stat của lần quét")


def add_image(root: Path, rel: str, *, size: int = 10, mtime: float = BASE_TIME) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"x" * size)
    os.utime(path, (mtime, mtime))
    return path


@pytest.fixture
def root(tmp_path: Path) -> Path:
    folder = tmp_path / "Anh cong trinh"
    folder.mkdir()
    return folder


@pytest.fixture
def store(tmp_path: Path) -> ImageTagStore:
    return ImageTagStore(path=tmp_path / "the-anh.sqlite")


def run(root: Path, store: ImageTagStore, slots, **kwargs):
    library = SpyLibrary([root])
    result = pick_images(slots, library=library, tag_store=store, **kwargs)
    return result, library


def picked(result) -> dict[str, str | None]:
    return {
        pick.slot_id: (pick.entry.ref.rel_path if pick.entry else pick.reason)
        for pick in result.picks
    }


# ================================================================ chấm điểm (bảng ca cố định)


def facets(objects=(), materials=(), actions=(), area="", phase="") -> SlotFacets:
    return SlotFacets(
        objects=tuple(objects),
        materials=tuple(materials),
        actions=tuple(actions),
        area=area,
        phase=phase,
    )


# (mặt thẻ chỗ, thẻ ảnh, điểm, đủ hợp)
SCORE_CASES = {
    "vat-trung-dung": (facets(["cửa kéo"]), ImageTags(category="Cửa kéo"), 6, True),
    "hai-vat-trung": (
        facets(["bản lề", "cửa kéo"]),
        ImageTags(category="Bản lề cửa kéo"),
        12,
        True,
    ),
    "vat-cung-ho-mot-minh": (facets(["cửa"]), ImageTags(category="Cửa kéo"), 3, False),
    "vat-cung-ho-nguoc": (facets(["cửa kéo"]), ImageTags(category="Cửa"), 3, False),
    "cung-ho-du-5": (
        facets(["cửa"], ["inox"]),
        ImageTags(category="Cửa kéo inox"),
        5,
        True,
    ),
    "cung-ho-co-khu-vuc-giai-doan": (
        facets(["cửa"], area="Tân Phú", phase="sau"),
        ImageTags(category="Cửa kéo", area="Tân Phú", phase="sau"),
        7,
        True,
    ),
    "vat-lieu-khac-han": (facets(["cổng"], ["inox"]), ImageTags(category="Cổng sắt"), 4, True),
    "vat-lieu-cung-ho": (
        facets(["cổng"], ["sắt"]),
        ImageTags(category="Cổng sắt mạ kẽm"),
        6,
        True,
    ),
    "viec-trung": (facets(["cổng"], actions=["sơn"]), ImageTags(category="Sơn lại cổng"), 7, True),
    "khu-vuc-trung": (
        facets(["cổng"], area="Tân Phú"),
        ImageTags(category="Cổng", area="Tân Phú"),
        8,
        True,
    ),
    "khu-vuc-khac": (
        facets(["cổng"], area="Tân Phú"),
        ImageTags(category="Cổng", area="Quận 7"),
        6,
        True,
    ),
    "giai-doan-trung": (
        facets(["cổng"], phase="truoc"),
        ImageTags(category="Cổng", phase="truoc"),
        8,
        True,
    ),
    "giai-doan-nguoc": (
        facets(["cổng"], phase="truoc"),
        ImageTags(category="Cổng", phase="sau"),
        4,
        True,
    ),
    "khong-vat-chi-khu-vuc-giai-doan": (
        facets(["cổng"], area="Tân Phú", phase="sau"),
        ImageTags(category="Cửa kéo", area="Tân Phú", phase="sau"),
        4,
        False,
    ),
    "la-cua-khong-cung-ho-cua": (facets(["cửa"]), ImageTags(category="Lá cửa"), 0, False),
    "anh-khong-hang-muc": (facets(["cổng"], area="Tân Phú"), ImageTags(area="Tân Phú"), 2, False),
    "anh-ai-chi-hang-muc": (facets(["cổng"]), ImageTags.for_ai_image("Cổng inox"), 6, True),
}


@pytest.mark.parametrize("case", list(SCORE_CASES), ids=list(SCORE_CASES))
def test_bang_ca_cham_diem(case):
    wanted, tags, expected, qualifies = SCORE_CASES[case]
    match = score(wanted, text_facets(tags.category), tags)
    assert (match.score, match.qualifies) == (expected, qualifies)


# Chữ tự do của chỗ ảnh (có dấu, không dấu, dính chữ) cho cùng kết quả chọn.
@pytest.mark.parametrize(
    "description",
    ["Cận cảnh bánh xe cửa kéo", "can canh banh xe cua keo", "BanhXe CuaKeo"],
    ids=["co-dau", "khong-dau", "dinh-chu"],
)
def test_chu_mo_ta_co_dau_khong_dau_dinh_chu_chon_cung_anh(root, store, description):
    add_image(root, "CT013 - Thay bánh xe cửa kéo - Quận 7/a.jpg")
    add_image(root, "CT014 - Cổng inox/b.jpg")
    result, _library = run(root, store, [ImageSlot("img-1", description)])
    assert picked(result) == {"img-1": "CT013 - Thay bánh xe cửa kéo - Quận 7/a.jpg"}


# ================================================================ chỉ đọc tên


def test_tim_anh_khong_mo_file_nao(root, store):
    for index in range(30):
        add_image(root, f"CT012 - Cổng inox - Tân Phú/truoc/{index:02d}.jpg")
    result, library = run(root, store, [ImageSlot("img-1", "Cổng inox bị gỉ")])
    assert result.picked_count == 1
    assert library.reads == 0
    assert library.stats == 0


def test_chi_list_folder_tu_goc_xuong_khong_tu_duong_dan_cua_nhap(root, store):
    add_image(root, "CT012 - Cổng inox - Tân Phú/truoc/a.jpg")
    add_image(root, "CT012 - Cổng inox - Tân Phú/sau/b.jpg")
    add_image(root, "Kho cũ/Cổng inox/c.jpg")
    hand = ImageRef(0, "Kho cũ/Cổng inox/c.jpg")  # ảnh bạn đã chọn tay (lấy từ nháp)
    slots = [ImageSlot("img-1", "cổng inox", chosen=hand), ImageSlot("img-2", "Cổng inox")]
    result, library = run(root, store, slots)
    first = library.listed[0]
    assert first == (0, "", False, 1, 200)  # thư mục gốc, không quét cả cây
    top_level = {"CT012 - Cổng inox - Tân Phú", "Kho cũ"}
    for _root, rel_dir, recursive, _page, page_size in library.listed[1:]:
        assert recursive and rel_dir in top_level  # chỉ thư mục con tầng đầu của lần quét gốc
        assert page_size <= 200
    assert "Kho cũ/Cổng inox" not in {call[1] for call in library.listed}
    assert picked(result)["img-1"] == REASON_DECIDED


def test_trang_toi_da_200_anh_va_quet_du_cac_trang(root, store):
    for index in range(450):
        add_image(root, f"CT012 - Cổng inox/{index:03d}.jpg", mtime=BASE_TIME + index)
    result, library = run(root, store, [ImageSlot("img-1", "Cổng inox")])
    pages = [call for call in library.listed if call[2]]
    assert [call[3] for call in pages] == [1, 2, 3]
    assert all(call[4] == 200 for call in library.listed)
    assert result.images_seen == 450
    assert result.complete
    assert picked(result) == {"img-1": "CT012 - Cổng inox/449.jpg"}  # sửa gần nhất


@pytest.mark.parametrize("max_folders", [5, 99], ids=["mac-dinh", "xin-nhieu-hon"])
def test_toi_da_5_thu_muc(root, store, max_folders):
    for index in range(7):
        add_image(root, f"CT0{index}0 - Cổng inox/a{index}.jpg")
    slots = [ImageSlot("img-1", "Cổng inox")]
    result, library = run(root, store, slots, max_folders=max_folders)
    scanned = {call[1] for call in library.listed if call[2]}
    assert len(scanned) == 5
    assert result.folders_scanned == 5
    assert not result.complete  # còn thư mục chưa xem


def test_toi_da_1000_anh_khong_noi_duoc_qua_tran(root, store, monkeypatch):
    monkeypatch.setattr(autopick, "MAX_IMAGES", 3)
    for index in range(5):
        add_image(root, f"CT012 - Cổng inox/{index}.jpg")
    add_image(root, "CT013 - Cổng inox - Quận 7/z.jpg")
    slots = [ImageSlot("img-1", "Cổng inox")]
    result, _library = run(root, store, slots, max_images=10_000, max_folders=99)
    assert result.images_seen == 3
    assert not result.complete
    assert autopick.MAX_FOLDERS == 5 and autopick.PAGE_SIZE == 200


def test_mac_dinh_1000_anh():
    assert autopick.MAX_IMAGES == 1000


def test_het_ngan_sach_quet_thi_ly_do_scan_limit(root, store):
    add_image(root, "CT012 - Cửa kéo/a.jpg")
    add_image(root, "CT013 - Cổng xếp/b.jpg")
    ticks = iter(range(0, 1000, 20))  # mỗi lần hỏi giờ trôi 20 giây
    result, _library = run(
        root,
        store,
        [ImageSlot("img-1", "Cổng xếp")],
        max_seconds=30,
        clock=lambda: next(ticks),
    )
    assert not result.complete
    assert picked(result) == {"img-1": REASON_SCAN_LIMIT}


def test_thu_muc_khac_han_khong_bi_quet(root, store):
    add_image(root, "CT012 - Mái tôn - Quận 7/a.jpg")
    add_image(root, "CT013 - Cổng inox/b.jpg")
    add_image(root, "2024/c.jpg")  # thư mục chưa ghi vật: vẫn được xét, xếp sau
    _result, library = run(root, store, [ImageSlot("img-1", "Cổng inox")])
    scanned = [call[1] for call in library.listed if call[2]]
    assert scanned == ["CT013 - Cổng inox", "2024"]


def test_thu_muc_loi_khi_doc_thi_bo_qua(root, store, monkeypatch):
    add_image(root, "CT012 - Cổng inox/a.jpg")
    add_image(root, "CT013 - Cổng inox - Quận 7/b.jpg")
    original = SpyLibrary.list_folder

    def broken(self, root_index, rel_dir="", **kwargs):
        if rel_dir == "CT012 - Cổng inox":
            raise ImageFolderError("Không đọc được mục này.")
        return original(self, root_index, rel_dir, **kwargs)

    monkeypatch.setattr(SpyLibrary, "list_folder", broken)
    result, _library = run(root, store, [ImageSlot("img-1", "Cổng inox")])
    assert not result.complete
    assert picked(result) == {"img-1": "CT013 - Cổng inox - Quận 7/b.jpg"}


# ================================================================ gán cho cả bài


def test_mot_anh_khong_dung_hai_lan_ban_sao_tinh_la_mot(root, store):
    add_image(root, "CT012 - Cổng inox/IMG_1.jpg", size=99, mtime=BASE_TIME + 0.4)
    add_image(root, "CT013 - Cổng inox - Quận 7/img_1.JPG", size=99, mtime=BASE_TIME)  # bản sao
    slots = [ImageSlot("img-1", "Cổng inox"), ImageSlot("img-2", "Cổng inox")]
    result, _library = run(root, store, slots)
    assert sum(pick.picked for pick in result.picks) == 1
    assert picked(result)["img-2"] == REASON_NO_MATCH


def test_khong_de_chon_tay_va_de_trong(root, store):
    add_image(root, "CT012 - Cổng inox/a.jpg")
    add_image(root, "CT013 - Cổng inox/b.jpg", mtime=BASE_TIME + 60)
    slots = [
        ImageSlot("img-1", "Cổng inox", decided=True),  # «Để trống chỗ này»
        ImageSlot("img-2", "Cổng inox", chosen=ImageRef(0, "CT013 - Cổng inox/b.jpg")),
        ImageSlot("img-3", "Cổng inox"),
    ]
    result, _library = run(root, store, slots)
    assert picked(result) == {
        "img-1": REASON_DECIDED,
        "img-2": REASON_DECIDED,
        "img-3": "CT012 - Cổng inox/a.jpg",  # ảnh b đã được chọn tay ở chỗ khác
    }


def test_anh_chon_tay_khong_tu_chon_lai_ca_ban_sao(root, store):
    add_image(root, "CT012 - Cổng inox/IMG_7.jpg", size=50)
    add_image(root, "CT013 - Cổng inox/IMG_7.jpg", size=50)  # bản sao
    slots = [
        ImageSlot("img-1", "Cổng inox", chosen=ImageRef(0, "CT012 - Cổng inox/IMG_7.jpg")),
        ImageSlot("img-2", "Cổng inox"),
    ]
    result, _library = run(root, store, slots)
    assert picked(result)["img-2"] == REASON_NO_MATCH


def test_ly_do_co_dinh(root, store, tmp_path):
    add_image(root, "CT012 - Cổng inox/a.jpg")
    slots = [
        ImageSlot("img-1", "Sơ đồ quy trình báo giá"),
        ImageSlot("img-2", "Mái tôn chống nóng"),
        ImageSlot("img-3", "Cổng inox"),
    ]
    result, _library = run(root, store, slots)
    assert picked(result) == {
        "img-1": REASON_NO_SUBJECT,
        "img-2": REASON_NO_MATCH,
        "img-3": "CT012 - Cổng inox/a.jpg",
    }
    assert all(pick.reason in autopick.REASONS for pick in result.picks if not pick.picked)
    missing = SpyLibrary([tmp_path / "khong-co"])
    alone = pick_images([ImageSlot("img-1", "Cổng inox")], library=missing, tag_store=store)
    assert picked(alone) == {"img-1": REASON_NO_FOLDERS}
    assert missing.listed == []


def test_tieu_de_muc_roi_tu_khoa_bo_sung_khi_mo_ta_thieu_vat(root, store):
    add_image(root, "CT012 - Cửa cuốn/a.jpg")
    add_image(root, "CT013 - Cổng inox/b.jpg")
    slots = [
        ImageSlot("img-1", "Ảnh cận cảnh", heading="Khi nào nên thay cửa cuốn"),
        ImageSlot("img-2", "Ảnh tổng thể"),
    ]
    result, _library = run(root, store, slots, keyword="sửa cổng inox")
    assert picked(result) == {"img-1": "CT012 - Cửa cuốn/a.jpg", "img-2": "CT013 - Cổng inox/b.jpg"}


def test_khu_vuc_cua_bai_cong_diem(root, store):
    add_image(root, "CT012 - Cổng inox - Quận 7/a.jpg", mtime=BASE_TIME + 60)
    add_image(root, "CT013 - Cổng inox - Tân Phú/b.jpg")
    result, _library = run(root, store, [ImageSlot("img-1", "Cổng inox")], area="tan phu")
    assert picked(result) == {"img-1": "CT013 - Cổng inox - Tân Phú/b.jpg"}
    assert result.picks[0].score == 6 + 2 + 2  # cổng, inox, Tân Phú


def test_mo_ta_khong_noi_tinh_trang_uu_tien_anh_sau(root, store):
    add_image(root, "CT012 - Cổng inox/truoc/a.jpg", mtime=BASE_TIME + 60)
    add_image(root, "CT012 - Cổng inox/sau/b.jpg")
    result, _library = run(root, store, [ImageSlot("img-1", "Cổng inox")])
    assert picked(result) == {"img-1": "CT012 - Cổng inox/sau/b.jpg"}


def test_mo_ta_noi_hu_hong_chon_anh_truoc(root, store):
    add_image(root, "CT012 - Cổng inox/truoc/a.jpg")
    add_image(root, "CT012 - Cổng inox/sau/b.jpg", mtime=BASE_TIME + 60)
    result, _library = run(root, store, [ImageSlot("img-1", "Cổng inox bị gỉ sét")])
    assert picked(result) == {"img-1": "CT012 - Cổng inox/truoc/a.jpg"}


def test_hoa_diem_uu_tien_anh_chua_dung_o_bai_khac(root, store):
    add_image(root, "CT012 - Cổng inox/a.jpg", mtime=BASE_TIME + 60)  # mới hơn nhưng đã dùng
    add_image(root, "CT012 - Cổng inox/b.jpg")
    used = {ImageFingerprint("a.jpg", 10, BASE_TIME + 60)}
    result, _library = run(root, store, [ImageSlot("img-1", "Cổng inox")], used=used)
    assert picked(result) == {"img-1": "CT012 - Cổng inox/b.jpg"}
    assert not result.picks[0].used_elsewhere
    only = run(
        root, store, [ImageSlot("img-1", "Cổng inox"), ImageSlot("img-2", "Cổng inox")], used=used
    )[0]
    assert [pick.used_elsewhere for pick in only.picks] == [False, True]


def test_hoa_diem_roi_thu_tu_image_ref(root, store):
    add_image(root, "CT012 - Cổng inox/b.jpg")
    add_image(root, "CT012 - Cổng inox/a.jpg")
    result, _library = run(root, store, [ImageSlot("img-1", "Cổng inox")])
    assert picked(result) == {"img-1": "CT012 - Cổng inox/a.jpg"}


def test_the_sua_tay_duoc_dung(root, store):
    add_image(root, "2024/IMG_1.jpg")
    store.set(ImageRef(0, "2024/IMG_1.jpg"), ImageTags(category="Cổng xếp"))
    result, _library = run(root, store, [ImageSlot("img-1", "Cổng xếp")])
    assert picked(result) == {"img-1": "2024/IMG_1.jpg"}


# ================================================================ ảnh AI, không tự duyệt


def test_anh_ai_trong_thu_muc_van_la_anh_ai(root, store):
    add_image(root, "Ảnh AI minh họa/Cổng inox/a.png")
    result, _library = run(root, store, [ImageSlot("img-1", "Cổng inox")])
    pick = result.picks[0]
    assert pick.tags == ImageTags.for_ai_image("Cổng inox")
    assert pick.draft_image().source == "ai"


def test_thu_muc_goc_anh_ai(tmp_path, store):
    ai_root = tmp_path / "Ảnh AI"
    add_image(ai_root, "CT012 - Cổng inox - Tân Phú/truoc/a.jpg")
    other = tmp_path / "Kho"
    add_image(other, "CT012 - Cổng inox - Tân Phú/truoc/a.jpg")
    for library, ai_roots in ((SpyLibrary([ai_root]), ()), (SpyLibrary([other]), (0,))):
        result = pick_images(
            [ImageSlot("img-1", "Cổng inox")], library=library, tag_store=store, ai_roots=ai_roots
        )
        tags = result.picks[0].tags
        assert tags.is_ai and not (tags.project_code or tags.area or tags.phase)


def test_anh_tu_chon_khong_bao_gio_tu_duyet(root, store):
    add_image(root, "CT012 - Cổng inox/a.jpg")
    add_image(root, "CT013 - Cửa kéo/b.jpg")
    slots = [ImageSlot("img-1", "Cổng inox"), ImageSlot("img-2", "Cửa kéo")]
    result, _library = run(root, store, slots)
    images = [pick.draft_image() for pick in result.picks]
    assert len(images) == 2
    for image in images:
        assert image.alt_approved is False
        assert image.approved_sha256 == ""
        assert image.alt == ""
    assert not hasattr(result.picks[0], "alt_approved")


def test_draft_image_khi_khong_co_anh_thi_bao_loi():
    with pytest.raises(ValueError):
        autopick.SlotPick("img-1", reason=REASON_NO_MATCH).draft_image()


def test_dau_van_tay_lam_tron_giay_chu_thuong():
    entry = ImageEntry(ImageRef(0, "A/IMG_01.JPG"), "IMG_01.JPG", 123, BASE_TIME + 0.6)
    assert ImageFingerprint.of(entry) == ImageFingerprint("img_01.jpg", 123, BASE_TIME + 1)
    with pytest.raises(TypeError):
        ImageFingerprint.of(ImageRef(0, "A/IMG_01.JPG"))


def test_cho_chi_nhan_image_slot(root, store):
    with pytest.raises(TypeError):
        pick_images([{"slot_id": "img-1"}], library=SpyLibrary([root]), tag_store=store)
    with pytest.raises(TypeError):
        ImageSlot("img-1", chosen="A/a.jpg")


def test_khong_ghi_gi_vao_thu_muc_anh(root, store):
    add_image(root, "CT012 - Cổng inox/a.jpg")
    before = sorted(str(path.relative_to(root)) for path in root.rglob("*"))
    run(root, store, [ImageSlot("img-1", "Cổng inox")])
    assert sorted(str(path.relative_to(root)) for path in root.rglob("*")) == before
