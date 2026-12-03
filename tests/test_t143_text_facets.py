"""T-143 yêu cầu 1: ``tags.text_facets`` rút mặt thẻ từ chữ tự do (thiết kế T-140 mục 1.2).

Điều kiện Lá Chắn LC-T140-11: kết quả chỉ gồm giá trị của danh sách cố định; chữ tự do, chữ có
dấu, không dấu, dính chữ không lọt thành thẻ. Cách đọc tên thư mục giữ nguyên (chữ giai đoạn mới
chỉ dùng cho chữ tự do).
"""

from __future__ import annotations

import pytest

from seo_app.images import tags
from seo_app.images.tags import (
    AREAS,
    TagError,
    TextFacets,
    tags_for_folder,
    text_facets,
)

ZWSP = chr(0x200B)  # dấu cách rộng 0
RLO = chr(0x202E)  # đảo hướng chữ

# (chữ, vật, vật liệu, việc, khu vực, giai đoạn)
CASES = {
    "co-dau": (
        "Cận cảnh bản lề cổng inox bị gỉ ở Tân Phú",
        ("bản lề", "cổng"),
        ("inox",),
        (),
        ("Tân Phú",),
        "truoc",
    ),
    "khong-dau": (
        "can canh ban le cong inox bi gi o tan phu",
        ("bản lề", "cổng"),
        ("inox",),
        (),
        ("Tân Phú",),
        "truoc",
    ),
    "hoa-thuong": ("CỬA KÉO INOX QUẬN 7", ("cửa kéo",), ("inox",), (), ("Quận 7",), ""),
    "dinh-chu": ("CửaKéo Q7 TanPhu", ("cửa kéo",), (), (), ("Quận 7", "Tân Phú"), ""),
    "dinh-chu-thuong": ("cuakeo inox q7", ("cửa kéo",), ("inox",), (), ("Quận 7",), ""),
    "dau-kieu-cu": ("Khoá cửa cuốn bị kẹt", ("khóa", "cửa cuốn"), (), (), (), "truoc"),
    "cum-dai-nhat": (
        "Thay bánh xe cửa kéo sau khi sơn lại",
        ("bánh xe", "cửa kéo"),
        (),
        ("thay", "sơn lại"),
        (),
        "sau",
    ),
    "vat-lieu-dai": (
        "Cổng sắt mỹ thuật hoàn thiện ở quận 7",
        ("cổng",),
        ("sắt mỹ thuật",),
        (),
        ("Quận 7",),
        "sau",
    ),
    "ca-hai-giai-doan": ("Ảnh trước và sau khi sửa cổng", ("cổng",), (), (), (), ""),
    "truoc-khi-sua": ("Cổng sắt trước khi sửa", ("cổng",), ("sắt",), (), (), "truoc"),
    "ten-tinh-khac": ("Lắp cửa cuốn ở Sài Gòn", ("cửa cuốn",), (), ("lắp",), ("TP.HCM",), ""),
    "tien-to-quan": (
        "Sửa cổng xếp TP Thủ Đức, Q.12",
        ("cổng xếp",),
        (),
        ("sửa",),
        ("Thủ Đức", "Quận 12"),
        "",
    ),
    "ky-tu-an": (
        f"c{ZWSP}ửa kéo {RLO}inox",
        ("cửa kéo",),
        ("inox",),
        (),
        (),
        "",
    ),
}


@pytest.mark.parametrize("case", list(CASES), ids=list(CASES))
def test_bang_ca_cham_mat_the(case):
    text, objects, materials, actions, areas, phase = CASES[case]
    assert text_facets(text) == TextFacets(
        objects=objects, materials=materials, actions=actions, areas=areas, phase=phase
    )


# Chữ của danh sách khi bỏ dấu, hay nằm trong cụm khác nghĩa, không thành thẻ.
NOT_TAGS = {
    "kinh-nghiem": "Kinh nghiệm chọn thợ uy tín",  # «kinh» ≠ «kính»
    "ke-ca": "Kể cả ngày lễ vẫn nhận việc",  # «kể» ≠ «kệ»
    "cua-hang": "Mặt tiền cửa hàng tạp hóa",
    "tu-khoa": "Từ khóa chính của bài",
    "khung-gio": "Khung giờ buổi sáng",
    "phia-sau": "Nhìn từ phía sau và mặt trước",  # «sau», «trước» một mình không là giai đoạn
    "chi-phia-sau": "Lối đi phía sau nhà",  # chỉ một chữ: không được ra giai đoạn «sau»
    "chi-mat-truoc": "Mặt trước nhà phố",
    "xe-may": "Chỗ để xe máy rộng",  # «xe» không dấu không là «xệ»
    "ket": "Két tiền đặt ở góc",  # «két» ≠ «kẹt»
    "gi": "Gì cũng được",  # «gì» ≠ «gỉ»
}


@pytest.mark.parametrize("case", list(NOT_TAGS), ids=list(NOT_TAGS))
def test_chu_trung_khi_bo_dau_khong_thanh_the(case):
    assert text_facets(NOT_TAGS[case]) == TextFacets()


@pytest.mark.parametrize(
    "text",
    ["Cổng bị xệ", "cong bi xe", "Cửa kéo kẹt", "Bản lề hư hỏng", "Cổng gỉ sét", "Cửa sắt bị rỉ"],
    ids=["xe-co-dau", "xe-khong-dau", "ket", "hu-hong", "gi-set", "bi-ri"],
)
def test_chu_tinh_trang_hu_moi_la_truoc(text):
    assert text_facets(text).phase == "truoc"


def test_chu_mot_tu_de_nham_khi_bo_dau_luon_so_co_dau():
    # «xe» (gõ không dấu) có thể là «xe máy»: không thành «xệ». «bi xe» (cụm hai chữ) thì nhận.
    assert text_facets("cong xe").phase == ""
    assert text_facets("cong bi xe").phase == "truoc"


def test_chu_tu_do_khong_lot_thanh_the():
    text = (
        "Nhà anh Tuấn 45 Nguyễn Trãi, gọi 0909 123 456, email a@b.vn — Cổng inox CT012 "
        "https://vi-du.com <script>x</script> [shortcode] Ảnh AI Gemini"
    )
    facets = text_facets(text)
    assert facets == TextFacets(objects=("cổng",), materials=("inox",))
    every = (*facets.objects, *facets.materials, *facets.actions, *facets.areas)
    for value in every:
        assert value in (*tags._CATEGORY_OBJECTS, *tags._CATEGORY_MATERIALS, *AREAS)


@pytest.mark.parametrize(
    "text",
    [
        "Cửa kéo cổng xếp bản lề inox sắt hộp nhôm kính Xingfa sửa thay sơn Tân Phú Quận 7 "
        "Bình Dương Vũng Tàu trước khi sửa hoàn thiện mô tơ motor",
        "cua keo cong xep ban le inox sat hop nhom kinh xingfa sua thay son tan phu quan 7",
        "abc " * 400,
        "🙂" * 50 + " cửa",
    ],
    ids=["nhieu-co-dau", "nhieu-khong-dau", "chu-rac", "emoji"],
)
def test_moi_gia_tri_tra_ve_thuoc_danh_sach(text):
    facets = text_facets(text)
    assert set(facets.objects) <= set(tags._CATEGORY_OBJECTS)
    assert set(facets.materials) <= set(tags._CATEGORY_MATERIALS)
    assert set(facets.actions) <= set(tags._CATEGORY_ACTIONS)
    assert set(facets.areas) <= set(AREAS)
    assert facets.phase in ("", "truoc", "sau")
    assert len(set(facets.objects)) == len(facets.objects)  # không lặp


@pytest.mark.parametrize("value", [None, 7, b"cua keo", ["cửa kéo"]], ids=str)
def test_khong_phai_chu_thi_rong(value):
    assert text_facets(value) == TextFacets()


def test_chi_doc_phan_dau_cua_chu_dai():
    assert text_facets("x " * 1500 + "cổng inox") == TextFacets()  # quá _MAX_TEXT_CHARS
    assert text_facets("x " * 10 + "cổng inox").objects == ("cổng",)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"objects": ("Nhà anh Tuấn",)},
        {"materials": ("cổng",)},  # vật không phải vật liệu
        {"actions": ("inox",)},
        {"areas": ("Hà Nội",)},
        {"phase": "hu"},
        {"objects": ["cổng"]},  # phải là tuple
    ],
    ids=["vat-la", "vat-lieu-sai-loai", "viec-sai-loai", "khu-vuc-la", "giai-doan-la", "list"],
)
def test_text_facets_tu_kiem_gia_tri(kwargs):
    with pytest.raises(TagError):
        TextFacets(**kwargs)


@pytest.mark.parametrize(
    "name",
    ["Hư hỏng", "xệ", "kẹt", "Cửa hàng", "Phía sau"],
    ids=["hu-hong", "xe", "ket", "cua-hang", "phia-sau"],
)
def test_cach_doc_ten_thu_muc_khong_doi(name):
    # Chữ giai đoạn mới, cụm bỏ qua chỉ dùng cho chữ tự do: tên thư mục vẫn đọc như trước T-143.
    folder = tags_for_folder(name)
    assert folder.tags.phase == ""
    assert folder.unmatched == 1


def test_ten_thu_muc_sau_van_la_giai_doan_sau():
    assert tags_for_folder("CT012 - Cổng inox - Tân Phú/sau").tags.phase == "sau"
    assert tags_for_folder("truoc").tags.phase == "truoc"
