"""T-145: khuôn nháp 4 (``seo_app/storage/drafts.py``): trường ảnh AI của ``DraftImage``,
``DraftSnapshot.auto``, ``save(expected_saved_at=…)``, ``check_generated_images``.

Lá Chắn: LC-T140-13 (ảnh AI không có mã công trình, khu vực, giai đoạn), LC-T140-20 (khuôn 4 kiểm
chặt, nháp cũ đọc như cũ, mất ảnh trên máy thì về trống, không tự tạo lại), LC-T141-4 (không ghi
duyệt), LC-T141-11 (so giờ lưu trong cùng giao dịch, lệch thì dừng, không thử lại), LC-T141-17
(``seo_write`` trong nháp tự động). Kho nháp trong thư mục tạm, không mạng.
"""

from __future__ import annotations

import json
import sqlite3
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from pydantic import ValidationError

from seo_app.ai import cloudflare_images, registry
from seo_app.ai.base import AI_ERROR_KINDS
from seo_app.images.generated import AIImageStore, AIImageStoreError
from seo_app.sanitize import break_autolinks
from seo_app.storage import drafts
from seo_app.storage.drafts import (
    AI_IMAGE_GENERATOR,
    SCHEMA_VERSION,
    AutoState,
    DraftConflictError,
    DraftError,
    DraftGoneError,
    DraftImage,
    DraftPart,
    DraftSnapshot,
    DraftStore,
    check_generated_images,
)

VN = ZoneInfo("Asia/Ho_Chi_Minh")
NOW = datetime(2026, 12, 3, 16, 0, tzinfo=VN)
SHA_A = "a" * 64
SHA_B = "b" * 64
SHA_C = "c" * 64
PROMPT = (
    "Realistic documentary photograph, square format. Plain unmarked surfaces in a generic "
    "everyday setting. A rusted hinge on a black gate. Empty scene. Clean unmarked metal."
)


@pytest.fixture
def store(tmp_path) -> DraftStore:
    return DraftStore(path=tmp_path / "data" / "drafts.sqlite")


def generated(**changes) -> DraftImage:
    data = {
        "alt": "Minh họa bản lề cổng sắt bị gỉ",
        "caption": "Ảnh minh họa (AI): bản lề cần tra mỡ",
        "category": "Cổng sắt",
        "prompt": PROMPT,
        "generated_sha256": SHA_A,
        "generator": AI_IMAGE_GENERATOR,
        "steps": 4,
        "history": [{"sha256": SHA_B, "prompt": PROMPT}],
    }
    data.update(changes)
    return DraftImage(**data)


def library_image(**changes) -> DraftImage:
    data = {"source": "that", "root_index": 0, "rel_path": "CT012 - Cổng inox/anh.jpg"}
    data.update(changes)
    return DraftImage(**data)


def auto_state(**changes) -> AutoState:
    data = {
        "origin": "plan",
        "done": ["research", "outline", "write"],
        "stop": "busy",
        "attempts": 2,
        "images_made": 1,
        "notes": ["notes_masked", "no_web_search"],
        "gaps": [
            {"section": 1, "sentence": "Thời gian thay tùy loại.", "need": "Thời gian ở xưởng"}
        ],
        "seo_write": True,
        "started_at": NOW,
        "updated_at": NOW + timedelta(minutes=3),
    }
    data.update(changes)
    return AutoState(**data)


def snapshot(*images: DraftImage | None, auto: AutoState | None = None) -> DraftSnapshot:
    parts = [
        DraftPart(heading=f"Mục {i}", versions=[f"Phần {i}."], image="ảnh", chosen_image=image)
        for i, image in enumerate(images)
    ]
    return DraftSnapshot(keyword="sửa cổng sắt", parts=parts, auto=auto)


def read_row(store: DraftStore, draft_id: str) -> dict:
    with sqlite3.connect(store.path) as conn:
        (data,) = conn.execute("SELECT data FROM drafts WHERE id = ?", (draft_id,)).fetchone()
    return json.loads(data)


def write_row(store: DraftStore, draft_id: str, data: dict) -> None:
    with sqlite3.connect(store.path) as conn:
        conn.execute("UPDATE drafts SET data = ? WHERE id = ?", (json.dumps(data), draft_id))


# ----------------------------------------------------------------- khuôn 4: ảnh AI


def test_schema_is_four_and_three_still_opens():
    assert SCHEMA_VERSION == 4
    assert {1, 2, 3} == set(drafts._OLD_SCHEMA_VERSIONS)
    assert DraftSnapshot(schema_version=3).schema_version == 4


def test_generated_image_round_trip_keeps_every_field(store):
    saved = store.save(snapshot(generated(), library_image(), None))
    loaded = store.load(saved.id)
    assert loaded.parts[0].chosen_image == generated()
    assert loaded.parts[1].chosen_image == library_image()
    assert loaded.dropped_images == 0
    stored = read_row(store, saved.id)["parts"]
    assert stored[0]["chosen_image"]["generated_sha256"] == SHA_A
    assert stored[0]["chosen_image"]["generator"] == "cloudflare-flux-1-schnell"
    assert stored[0]["chosen_image"]["steps"] == 4
    assert stored[0]["chosen_image"]["history"] == [{"sha256": SHA_B, "prompt": PROMPT}]


def test_images_without_new_fields_keep_the_old_json(store):
    """Trường mới để trống thì không ghi vào JSON: nháp cũ, ảnh thư mục giữ đúng khuôn cũ."""
    saved = store.save(snapshot(library_image(), DraftImage(prompt="A gate.")))
    stored = read_row(store, saved.id)
    new_keys = {"generated_sha256", "generator", "steps", "history"}
    for part in stored["parts"]:
        assert not new_keys & set(part["chosen_image"])
    assert "auto" not in stored


BAD_IMAGES = {
    "hex-ngan": {"generated_sha256": "a" * 63},
    "hex-hoa": {"generated_sha256": "A" * 64},
    "hex-la": {"generated_sha256": "g" * 64},
    "hex-so": {"generated_sha256": 7},
    "cong-cu-la": {"generator": "midjourney"},
    "cong-cu-rong-thieu": {"generator": ""},
    "buoc-0": {"steps": 0},
    "buoc-9": {"steps": 9},
    "buoc-true": {"steps": True},
    "buoc-thuc": {"steps": 4.0},
    "buoc-chu": {"steps": "4"},
    "buoc-thieu": {"steps": None},
    "bam-thieu": {"generated_sha256": ""},
    "lich-su-4": {"history": [{"sha256": SHA_B, "prompt": PROMPT}] * 4},
    "lich-su-hex": {"history": [{"sha256": "x", "prompt": PROMPT}]},
    "lich-su-prompt-dai": {"history": [{"sha256": SHA_B, "prompt": "a" * 2049}]},
    "lich-su-prompt-rong": {"history": [{"sha256": SHA_B, "prompt": "   "}]},
    "lich-su-thua-khoa": {"history": [{"sha256": SHA_B, "prompt": PROMPT, "url": "x"}]},
    "ma-cong-trinh": {"project_code": "CT012"},
    "khu-vuc": {"area": "Tân Phú"},
    "giai-doan": {"phase": "truoc"},
}


@pytest.mark.parametrize("change", list(BAD_IMAGES.values()), ids=list(BAD_IMAGES))
def test_bad_ai_image_fields_are_refused(change):
    with pytest.raises(ValidationError):
        generated(**change)


def test_history_prompt_of_exactly_2048_characters_is_kept():
    long_prompt = "a" * drafts.MAX_SENT_PROMPT_CHARS
    image = generated(history=[{"sha256": SHA_B, "prompt": long_prompt}] * 3)
    assert len(image.history) == 3 and image.history[0].prompt == long_prompt


@pytest.mark.parametrize(
    "change",
    [
        {"generated_sha256": SHA_A, "generator": AI_IMAGE_GENERATOR, "steps": 4},
        {"history": [{"sha256": SHA_B, "prompt": PROMPT}]},
    ],
    ids=["anh-tao", "lich-su"],
)
def test_library_image_never_carries_generated_fields(change):
    with pytest.raises(ValidationError):
        library_image(**change)


def test_broken_ai_image_in_file_drops_only_that_image(store):
    saved = store.save(snapshot(generated(), library_image()))
    data = read_row(store, saved.id)
    data["parts"][0]["chosen_image"]["steps"] = 99
    write_row(store, saved.id, data)
    loaded = store.load(saved.id)
    assert loaded.parts[0].chosen_image is None and loaded.dropped_images == 1
    assert loaded.parts[1].chosen_image == library_image()
    assert [part.text for part in loaded.parts] == ["Phần 0.", "Phần 1."]


def test_v3_draft_from_before_opens_unchanged(store):
    """Nháp khuôn 3 (trước T-145, không có trường mới) mở được, nâng lên khuôn 4 khi mở."""
    saved = store.save(snapshot(library_image(), DraftImage(prompt="A gate.")))
    data = read_row(store, saved.id)
    data["schema_version"] = 3
    write_row(store, saved.id, data)
    loaded = store.load(saved.id)
    assert loaded.schema_version == 4 and loaded.dropped_images == 0 and loaded.auto is None
    assert loaded.parts[0].chosen_image == library_image()
    assert loaded.parts[1].chosen_image == DraftImage(prompt="A gate.")


def test_v2_draft_opens_too(store):
    saved = store.save(snapshot(library_image()))
    data = read_row(store, saved.id)
    data["schema_version"] = 2
    data.pop("plan", None)
    write_row(store, saved.id, data)
    assert store.load(saved.id).parts[0].chosen_image == library_image()


def test_next_unknown_version_is_refused():
    with pytest.raises(ValidationError):
        DraftSnapshot(schema_version=5)


def test_limits_match_the_cloudflare_client_and_registry():
    assert drafts.MAX_IMAGE_STEPS == registry.IMAGE_MAX_STEPS == 8
    assert drafts.MIN_IMAGE_STEPS == 1
    assert drafts.MAX_SENT_PROMPT_CHARS == cloudflare_images.MAX_PROMPT_CHARS == 2048
    assert drafts.MAX_IMAGE_HISTORY == 3


# ----------------------------------------------------------------- khuôn 4: lượt chạy tự động


def test_auto_state_round_trip(store):
    saved = store.save(snapshot(None, auto=auto_state()))
    loaded = store.load(saved.id)
    assert loaded.auto == auto_state()
    assert read_row(store, saved.id)["auto"]["origin"] == "plan"


def test_seo_write_is_on_by_default_for_auto_drafts():
    state = AutoState(origin="keyword", started_at=NOW, updated_at=NOW)
    assert state.seo_write is True and state.stop == "" and state.done == []
    assert DraftSnapshot().auto is None  # bài soạn tay: không có phần tự động


BAD_AUTO = {
    "nguon-la": {"origin": "manual"},
    "buoc-la": {"done": ["research", "publish"]},
    "buoc-trung": {"done": ["research", "research"]},
    "dung-chu-tu-do": {"stop": "AI bận, thử lại sau"},
    "dung-dang-chay": {"stop": "running"},
    "thu-21": {"attempts": 21},
    "thu-am": {"attempts": -1},
    "thu-bool": {"attempts": True},
    "anh-9": {"images_made": 9},
    "ghi-chu-la": {"notes": ["ghi chú tự do"]},
    "ghi-chu-trung": {"notes": ["notes_price", "notes_price"]},
    "seo-chu": {"seo_write": "yes"},
    "seo-so": {"seo_write": 1},
    "bat-dau-khong-mui-gio": {"started_at": datetime(2026, 12, 3, 16, 0)},
    "cap-nhat-khong-mui-gio": {"updated_at": "2026-12-03T16:00:00"},
    "thieu-gio": {"started_at": None},
    "gap-11": {"gaps": [{"section": 0, "sentence": "Câu.", "need": "Ý"}] * 11},
    "gap-phan-am": {"gaps": [{"section": -1, "sentence": "Câu.", "need": "Ý"}]},
    "gap-can-dai": {"gaps": [{"section": 0, "sentence": "Câu.", "need": "x" * 201}]},
    "gap-can-link": {"gaps": [{"section": 0, "sentence": "Câu.", "need": "Xem example.org"}]},
    "gap-can-so": {"gaps": [{"section": 0, "sentence": "Câu.", "need": "Gọi 0909 123 456"}]},
    "gap-hai-dong": {"gaps": [{"section": 0, "sentence": "Câu\nhai dòng.", "need": "Ý"}]},
    "gap-rong": {"gaps": [{"section": 0, "sentence": "", "need": "Ý"}]},
    # SL-T145-1: câu chỉ được có ký tự rộng 0 mà break_autolinks chèn, đúng chỗ nó chèn.
    "gap-cau-rong-0-sai-cho": {
        "gaps": [{"section": 0, "sentence": "Cổng" + chr(0x200B) + " cũ.", "need": "Ý"}]
    },
    "gap-cau-link-chua-ngat": {
        "gaps": [{"section": 0, "sentence": "Xem www.example.vn nhé.", "need": "Ý"}]
    },
    "gap-cau-email-chua-ngat": {
        "gaps": [{"section": 0, "sentence": "Gửi ban@example.vn nhé.", "need": "Ý"}]
    },
    "gap-cau-rlm": {
        "gaps": [{"section": 0, "sentence": "Cổng" + chr(0x200F) + " cũ.", "need": "Ý"}]
    },
    "gap-cau-gach-mem": {
        "gaps": [{"section": 0, "sentence": "Cổng" + chr(0x00AD) + " cũ.", "need": "Ý"}]
    },
    "gap-can-rong-0": {
        "gaps": [{"section": 0, "sentence": "Câu.", "need": "Ý" + chr(0x200B) + " thêm"}]
    },
    "thua-khoa": {"running": True},
}


@pytest.mark.parametrize("change", list(BAD_AUTO.values()), ids=list(BAD_AUTO))
def test_bad_auto_fields_are_refused(change):
    with pytest.raises(ValidationError):
        auto_state(**change)


def test_stop_codes_are_fixed_codes_only():
    expected = {*AI_ERROR_KINDS, "user", "conflict", "app_closed"}
    assert set(drafts.AUTO_STOPS) == expected
    for code in drafts.AUTO_STOPS:
        assert auto_state(stop=code).stop == code


def test_broken_auto_in_file_drops_only_the_auto_part(store):
    saved = store.save(snapshot(generated(), auto=auto_state()))
    data = read_row(store, saved.id)
    data["auto"]["stop"] = "chữ tự do lạ"
    write_row(store, saved.id, data)
    loaded = store.load(saved.id)
    assert loaded.auto is None  # mở như bài soạn tay: «Ghi SEO» về mặc định tắt
    assert loaded.parts[0].chosen_image == generated() and loaded.dropped_images == 0
    assert loaded.keyword == "sửa cổng sắt"


def test_broken_auto_built_in_code_is_an_error():
    with pytest.raises(ValidationError):
        DraftSnapshot(auto={"origin": "manual", "started_at": NOW, "updated_at": NOW})


def test_gap_sentence_keeps_the_break_the_body_has(store):
    """SL-T145-1: câu chép từ thân bài (đã qua ``clean_ai_text``) mang ký tự rộng 0 ở địa chỉ web,
    email. ``DraftGap`` nhận đúng ký tự đó ở đúng chỗ; nháp lưu, mở lại giữ nguyên từng ký tự."""
    sentences = [
        break_autolinks("Xem bảng màu tại www.example-son.vn trước khi chọn."),
        break_autolinks("Gửi ảnh cổng về ban@example.vn để được báo giá."),
        break_autolinks("Mẫu ở https://example-son.vn/bang-mau nhé."),
    ]
    assert all(chr(0x200B) in sentence for sentence in sentences)
    gaps = [{"section": 1, "sentence": s, "need": "Ảnh bảng màu thật"} for s in sentences]
    saved = store.save(snapshot(None, auto=auto_state(gaps=gaps)))
    loaded = store.load(saved.id)
    assert loaded.auto is not None
    assert [gap.sentence for gap in loaded.auto.gaps] == sentences


def test_gap_sentence_with_unbroken_link_in_file_drops_the_auto_part(store):
    """Nháp bị sửa tay: câu có địa chỉ web chưa ngắt (có thể thành link bấm được khi hiện) thì bỏ
    cả phần ``auto``, bài vẫn mở như bài soạn tay."""
    saved = store.save(snapshot(None, auto=auto_state()))
    data = read_row(store, saved.id)
    data["auto"]["gaps"][0]["sentence"] = "Xem www.example-son.vn trước khi chọn."
    write_row(store, saved.id, data)
    loaded = store.load(saved.id)
    assert loaded.auto is None and loaded.keyword == "sửa cổng sắt"


# ----------------------------------------------------------------- save so giờ lưu (LC-T141-11)


def test_save_with_matching_time_writes(store):
    first = store.save(snapshot(None))
    loaded = store.load(first.id)
    second = store.save(
        loaded.model_copy(update={"keyword": "mới"}), expected_saved_at=loaded.saved_at
    )
    assert second.saved_at >= first.saved_at
    assert store.load(first.id).keyword == "mới"


def test_same_instant_in_another_time_zone_matches(store):
    first = store.save(snapshot(None))
    utc = first.saved_at.astimezone(UTC)
    store.save(first.model_copy(update={"keyword": "mới"}), expected_saved_at=utc)
    assert store.load(first.id).keyword == "mới"


def test_two_tabs_second_save_is_refused_and_nothing_is_written(store):
    """Hai tab (hai kho trên cùng một file) mở cùng một nháp; tab A lưu trước."""
    tab_a = DraftStore(path=store.path)
    tab_b = DraftStore(path=store.path)
    first = store.save(snapshot(None))
    seen_a, seen_b = tab_a.load(first.id), tab_b.load(first.id)
    saved_a = tab_a.save(
        seen_a.model_copy(update={"keyword": "của tab A"}), expected_saved_at=seen_a.saved_at
    )
    with pytest.raises(DraftConflictError) as info:
        tab_b.save(
            seen_b.model_copy(update={"keyword": "của tab B"}), expected_saved_at=seen_b.saved_at
        )
    assert isinstance(info.value, DraftError) and "của tab B" not in str(info.value)
    now = store.load(first.id)
    assert now.keyword == "của tab A" and now.saved_at == saved_a.saved_at


def test_deleted_draft_is_not_recreated(store):
    first = store.save(snapshot(None))
    assert store.delete(first.id)
    with pytest.raises(DraftGoneError):
        store.save(first, expected_saved_at=first.saved_at)
    assert store.list_drafts().drafts == []


def test_must_exist_and_expected_time_together(store):
    first = store.save(snapshot(None))
    again = store.save(first, must_exist=True, expected_saved_at=first.saved_at)
    with pytest.raises(DraftConflictError):
        store.save(first, must_exist=True, expected_saved_at=first.saved_at)
    assert store.load(first.id).saved_at == again.saved_at


@pytest.mark.parametrize(
    "expected",
    [datetime(2026, 12, 3, 16, 0), "2026-12-03T16:00:00+07:00", 1764752400],
    ids=["khong-mui-gio", "chu", "so"],
)
def test_expected_time_must_be_an_aware_datetime(store, expected):
    first = store.save(snapshot(None))
    with pytest.raises(DraftError):
        store.save(first, expected_saved_at=expected)
    assert store.load(first.id).saved_at == first.saved_at


def test_compare_and_write_hold_the_write_lock(store, monkeypatch):
    """So giờ lưu chạy **trong** giao dịch giữ khóa ghi: đúng lúc so, kết nối khác không ghi được.
    Lệch thì báo lỗi một lần, không đọc lại, không thử lại."""
    first = store.save(snapshot(None))
    original = drafts._Checked.execute
    seen: list[str] = []

    def spy(self, sql, parameters=()):
        cursor = original(self, sql, parameters)
        if sql.startswith("SELECT saved_at"):
            other = sqlite3.connect(store.path, timeout=0)
            try:
                other.execute("UPDATE drafts SET title = 'chen ngang'")
                other.commit()
                seen.append("ghi-duoc")
            except sqlite3.OperationalError:
                seen.append("bi-khoa")
            finally:
                other.close()
        return cursor

    monkeypatch.setattr(drafts._Checked, "execute", spy)
    store.save(first, expected_saved_at=first.saved_at)
    assert seen == ["bi-khoa"]
    seen.clear()
    with pytest.raises(DraftConflictError):
        store.save(first, expected_saved_at=first.saved_at)
    assert seen == ["bi-khoa"]  # một lần so, không thử lại


def test_plain_save_is_unchanged(store):
    first = store.save(snapshot(None))
    store.delete(first.id)
    again = store.save(first)  # không must_exist, không so giờ: tạo lại như trước T-145
    assert store.load(again.id).keyword == "sửa cổng sắt"


# ----------------------------------------------------------------- mất ảnh AI trên máy


class FakeImageStore:
    """Kho ảnh AI giả: chỉ có các băm trong ``present``; không có hàm ghi (không tự tạo lại)."""

    def __init__(self, *present: str) -> None:
        self.present = set(present)
        self.loaded: list[str] = []

    def load(self, sha256: str) -> bytes:
        self.loaded.append(sha256)
        if sha256 not in self.present:
            raise AIImageStoreError("Ảnh AI không còn trên máy này. Bấm Tạo lại.")
        return b"webp"


def test_missing_ai_image_becomes_empty_and_is_reported():
    approved = generated(alt_approved=True)
    missing = generated(generated_sha256=SHA_C, alt_approved=True)
    original = snapshot(approved, library_image(), missing, None)
    fake = FakeImageStore(SHA_A)
    checked, messages = check_generated_images(original, fake)
    assert fake.loaded == [SHA_A, SHA_C]
    assert messages == {2: "Ảnh AI không còn trên máy này. Bấm Tạo lại."}
    emptied = checked.parts[2].chosen_image
    assert (emptied.generated_sha256, emptied.generator, emptied.steps) == ("", "", None)
    assert emptied.alt_approved is False
    assert emptied.prompt == PROMPT and emptied.alt == missing.alt
    assert emptied.history == missing.history
    assert checked.parts[0].chosen_image == approved  # ảnh còn: giữ nguyên, kể cả đã duyệt
    assert checked.parts[1].chosen_image == library_image()
    assert original.parts[2].chosen_image == missing  # nháp đầu vào không bị sửa


def test_nothing_missing_returns_the_same_draft():
    original = snapshot(generated(), None)
    checked, messages = check_generated_images(original, FakeImageStore(SHA_A))
    assert checked is original and messages == {}


def test_real_store_without_the_file_reports_missing(tmp_path):
    store = AIImageStore(tmp_path / "data" / "ai_images")
    checked, messages = check_generated_images(snapshot(generated()), store)
    assert set(messages) == {0} and messages[0]
    assert checked.parts[0].chosen_image.generated_sha256 == ""


def test_new_draft_code_never_writes_approval():
    import inspect

    for function in (check_generated_images, DraftStore.save):
        source = inspect.getsource(function)
        assert "alt_approved=True" not in source and '"alt_approved": True' not in source
