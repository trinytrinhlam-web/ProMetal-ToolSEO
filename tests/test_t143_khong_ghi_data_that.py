"""Điều kiện B.2 của Lá Chắn T-138 (giao cho T-143): test không bao giờ ghi vào ``data/`` thật.

``tests/conftest.py`` trỏ mọi kho trong ``seo_app/storage`` và các thư mục dữ liệu ngoài đó
(``DATA_DIRS``: ảnh xem trước ``data/image_previews``; kho ảnh AI ``data/ai_images`` của T-142 khi
module đó có trên nhánh) sang thư mục tạm riêng cho từng test. Ở đây:

- mọi hằng ``DEFAULT_…_FILE`` của mọi module trong ``seo_app/storage`` và mọi thư mục trong
  ``DATA_DIRS`` có trên nhánh đang trỏ ra ngoài thư mục dự án (kho, thư mục mới thêm sau mà quên trỏ
  thì ca này hỏng). Ba kho lưu tạm của T-138 (``site_index``, ``plan_cache``, ``search_cache``) do
  fixture của T-138 trỏ: nhánh chưa gộp T-138 thì chưa đòi ba kho đó; gộp rồi thì đòi đủ;
- dựng ảnh xem trước qua đúng đường trang Soạn bài dùng (``write.preview_cache``): file cache nằm ở
  thư mục tạm, ``data/`` thật không đổi;
- các ca kiểm giá trị mặc định thật (T-049, T-142) có thật và vẫn thấy giá trị thật.
"""

from __future__ import annotations

import importlib
import io
import pkgutil
from pathlib import Path

import pytest
from conftest import DATA_DIRS
from PIL import Image

import seo_app.storage as storage_package
from seo_app.config import PROJECT_ROOT
from seo_app.images import process as image_process
from seo_app.images.folders import ImageLibrary, ImageRef

DATA = PROJECT_ROOT / "data"
TESTS = PROJECT_ROOT / "tests"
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
    "_never_touch_real_data_dirs",
)


def present_modules() -> dict[str, object]:
    """Module của ``DATA_DIRS`` có trên nhánh này."""
    found = {}
    for module_name, _constant, _tests in DATA_DIRS:
        try:
            found[module_name] = importlib.import_module(module_name)
        except ModuleNotFoundError as exc:
            if exc.name != module_name:
                raise
    return found


def default_places() -> dict[str, Path]:
    """Mọi hằng ``DEFAULT_…_FILE`` (``Path``) của mọi module trong ``seo_app/storage``, cùng các thư
    mục ``DATA_DIRS`` có trên nhánh."""
    modules = present_modules()
    found = {}
    for module_name, constant, _tests in DATA_DIRS:
        if module_name in modules:
            short = module_name.rsplit(".", 1)[-1]
            found[f"{short}.{constant}"] = Path(getattr(modules[module_name], constant))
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


def test_thu_muc_ai_images_duoc_tro_khi_co_module_t142():
    modules = present_modules()
    generated = modules.get("seo_app.images.generated")
    if generated is None:
        pytest.skip("Nhánh chưa có seo_app/images/generated.py của T-142")
    assert not Path(generated.AI_IMAGES_DIR).is_relative_to(PROJECT_ROOT)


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


def test_ca_giu_gia_tri_that_co_that():
    """Tên ca trong cột cuối của ``DATA_DIRS`` có thật (file test có trên nhánh thì phải có ca đó);
    module có trên nhánh thì file test của ca đó cũng phải có."""
    modules = present_modules()
    for module_name, _constant, real_value_tests in DATA_DIRS:
        for nodeid in real_value_tests:
            path, name = nodeid.split("::")
            file = PROJECT_ROOT / path
            if module_name in modules:
                assert file.is_file(), nodeid
            if file.is_file():
                assert f"def {name}(" in file.read_text(encoding="utf-8"), nodeid
