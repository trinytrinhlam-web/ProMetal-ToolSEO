"""Điều kiện B.2 của Lá Chắn T-138 (giao cho T-143): test không bao giờ ghi vào ``data/`` thật.

``tests/conftest.py`` trỏ mọi kho trong ``seo_app/storage`` và thư mục ảnh xem trước
``seo_app.images.process.PREVIEW_CACHE_DIR`` (``data/image_previews``) sang thư mục tạm riêng cho
từng test. Ở đây:

- mọi hằng ``DEFAULT_…_FILE`` của mọi module trong ``seo_app/storage`` và ``PREVIEW_CACHE_DIR`` đang
  trỏ ra ngoài thư mục dự án (kho, thư mục mới thêm sau mà quên trỏ thì ca này hỏng). Ba kho lưu
  tạm của T-138 (``site_index``, ``plan_cache``, ``search_cache``) do fixture của T-138 trỏ: nhánh
  chưa gộp T-138 thì chưa đòi ba kho đó; gộp rồi thì đòi đủ;
- dựng ảnh xem trước qua đúng đường trang Soạn bài dùng (``write.preview_cache``): file cache nằm ở
  thư mục tạm, ``data/`` thật không đổi;
- ca của T-049 kiểm giá trị mặc định thật vẫn thấy giá trị thật (ngoại lệ ghi trong ``conftest``).
"""

from __future__ import annotations

import importlib
import io
import pkgutil
from pathlib import Path

import pytest
from conftest import REAL_PREVIEW_CACHE_TESTS
from PIL import Image

import seo_app.storage as storage_package
from seo_app.config import PROJECT_ROOT
from seo_app.images import process as image_process
from seo_app.images.folders import ImageLibrary, ImageRef

DATA = PROJECT_ROOT / "data"
T138_STORES = frozenset(
    {
        "site_index.DEFAULT_SITE_INDEX_FILE",
        "plan_cache.DEFAULT_PLAN_CACHE_FILE",
        "search_cache.DEFAULT_SEARCH_CACHE_FILE",
    }
)
AUTOUSE = (
    "_never_touch_real_drafts",
    "_never_touch_real_image_tags",
    "_never_touch_real_image_usage",
    "_never_touch_real_image_previews",
)


def default_places() -> dict[str, Path]:
    """Mọi hằng ``DEFAULT_…_FILE`` (``Path``) của mọi module trong ``seo_app/storage``, cùng
    thư mục ảnh xem trước."""
    found = {"process.PREVIEW_CACHE_DIR": image_process.PREVIEW_CACHE_DIR}
    for info in pkgutil.iter_modules(storage_package.__path__):
        module = importlib.import_module(f"{storage_package.__name__}.{info.name}")
        for name, value in vars(module).items():
            if name.startswith("DEFAULT_") and name.endswith("_FILE") and isinstance(value, Path):
                found[f"{info.name}.{name}"] = value
    return found


def data_snapshot() -> dict[str, tuple[int, int]]:
    if not DATA.exists():
        return {}
    return {
        str(path.relative_to(DATA)): (path.stat().st_size, path.stat().st_mtime_ns)
        for path in DATA.rglob("*")
        if path.is_file()
    }


def test_moi_kho_va_thu_muc_mac_dinh_tro_ra_ngoai_du_an(request):
    places = default_places()
    assert {
        "process.PREVIEW_CACHE_DIR",
        "drafts.DEFAULT_DRAFTS_FILE",
        "image_tags.DEFAULT_IMAGE_TAGS_FILE",
        "image_usage.DEFAULT_IMAGE_USAGE_FILE",
    } <= set(places)
    waiting = T138_STORES if "_never_touch_real_caches" not in request.fixturenames else frozenset()
    inside = {
        name: path
        for name, path in places.items()
        if path.is_relative_to(PROJECT_ROOT) and name not in waiting
    }
    assert inside == {}, "conftest chưa trỏ các kho, thư mục này sang thư mục tạm"


@pytest.mark.parametrize("fixture", AUTOUSE, ids=list(AUTOUSE))
def test_fixture_tro_tu_chay(request, fixture):
    assert fixture in request.fixturenames


def test_anh_xem_truoc_cua_trang_soan_bai_khong_ghi_vao_data_that(tmp_path):
    from app.views import write

    folder = tmp_path / "anh" / "CT012 - Cổng inox"
    folder.mkdir(parents=True)
    picture = io.BytesIO()
    Image.new("RGB", (640, 480), (120, 130, 140)).save(picture, "JPEG")
    (folder / "a.jpg").write_bytes(picture.getvalue())
    before = data_snapshot()
    cache = write.preview_cache()  # đúng đường trang dùng: đọc PREVIEW_CACHE_DIR lúc chạy
    preview = cache.get(ImageLibrary([tmp_path / "anh"]), ImageRef(0, "CT012 - Cổng inox/a.jpg"))
    assert preview[:2] == b"\xff\xd8"
    assert data_snapshot() == before
    cached = list(Path(image_process.PREVIEW_CACHE_DIR).glob("*.jpg"))
    assert len(cached) == 1
    assert not image_process.PREVIEW_CACHE_DIR.is_relative_to(PROJECT_ROOT)


def test_ngoai_le_cua_t049_dung_ten_ca_co_that():
    import test_images_process

    for nodeid in REAL_PREVIEW_CACHE_TESTS:
        path, name = nodeid.split("::")
        assert path == "tests/test_images_process.py"
        assert callable(getattr(test_images_process, name))
