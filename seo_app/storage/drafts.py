"""Kho nháp cục bộ cho bài đang soạn (SQLite có sẵn của Python, không thêm thư viện).

Mỗi nháp là một ``DraftSnapshot`` lưu dạng JSON trong một dòng của bảng ``drafts``. Dữ liệu
đọc từ file được coi là chưa tin cậy: giới hạn kích thước, kiểm khuôn bằng pydantic; nháp hỏng
thì bỏ qua và báo lỗi tiếng Việt, không làm sập app.

File cũng chưa tin cậy (T-131; Lá Chắn LC-T129-1, SL-T117-1; cùng mẫu kho thẻ ảnh,
``search_cache``):

- ``data/`` là liên kết thì kho không tạo, không mở, không đổi tên gì, báo câu cố định. Tên file
  nhật ký là liên kết thì gỡ; chỗ đặt file là liên kết thì đổi tên chính liên kết sang một bên.
  Kiểm ở mỗi lần mở, trước mọi lần SQLite mở file.
- ``sqlite_master`` phải khớp đúng các bảng app tạo (đúng chữ câu tạo bảng của mọi bản trước; file
  cũ thiếu bảng sau thì được), kiểm trước khi dùng file và **trong cùng giao dịch** với mỗi thao
  tác (``_Checked``). Mọi kết nối: ``trusted_schema = OFF``, trần số bước, trần độ dài giá trị.
- File hỏng hay lạ (không phải SQLite, cấu trúc khác, ô dài quá trần) được đổi tên sang một bên để
  giữ lại (cùng file nhật ký), rồi tạo file mới; **không bao giờ xóa**: kho giữ nháp và khóa gửi
  trùng (T-086, T-089, T-092, T-130). File bận, không mở được thì báo lỗi, giữ nguyên file.

Không dùng ``pickle``; mọi câu SQL dùng tham số ``?``. Khuôn không có chỗ nào cho khóa API
hay mật khẩu, và ``extra="forbid"`` chặn mọi trường lạ.

Lựa chọn ở bước SEO (T-041) nằm trong ``DraftSnapshot.seo`` (``DraftSeo``, xem docstring lớp đó).

Kế hoạch (T-100, khuôn 3; thiết kế T-094 mục 1.6, 1.7; Lá Chắn LC-T094-30):

- Nháp mở từ một dòng kế hoạch nhớ ``DraftSnapshot.plan`` (``DraftPlanRef``: Mã bài, mã băm Sheet,
  trạng thái và Mã bài WordPress lúc mở). Sai khuôn thì bỏ phần này, bài vẫn mở.
- ``SendState`` thêm hình thức gửi (nháp, hẹn giờ, đăng ngay), giờ hẹn, đã chuyển trạng thái hay
  chưa, không rõ kết quả lệnh chuyển; dòng trạng thái cũ (chưa có các trường này) vẫn đọc được.
- Việc ghi Google Sheet còn nợ sau khi gửi (mất mạng) nằm ở bảng ``plan_writes``
  (``PlanStatusWrite``, một việc cho mỗi nháp), không ở cache kế hoạch (cache xóa được). Xóa nháp
  không xóa việc còn nợ của nó (bài đã lên website, dòng kế hoạch vẫn phải cập nhật). Thử lại chỉ
  ghi Sheet.

Ảnh đã chọn cho chỗ cần ảnh (T-055, khuôn 2; thiết kế T-046 mục 7 G3-9):

- Mỗi phần của bài nhớ một ``DraftImage``: ảnh trong thư mục ảnh hoặc ảnh tạo bằng AI, nguồn
  ảnh (thật/AI), hạng mục, alt và cờ đã duyệt, chú thích, prompt ảnh AI.
- Ảnh trong thư mục ảnh chỉ lưu ``ImageRef`` của T-048 (số thứ tự thư mục gốc, đường dẫn tương
  đối), không bao giờ lưu đường dẫn tuyệt đối (F1): ``ImageRef(...)`` kiểm lại mỗi lần tạo, kể cả
  khi đọc nháp. Khi mở nháp, ``check_draft_images`` dựng lại ``ImageRef`` rồi hỏi
  ``ImageLibrary.stat_image`` (thư mục gốc còn khai báo không, file còn không, có đi qua liên kết
  không), không tin số thứ tự gốc ghi trong nháp. Từ đó dùng ``ImageRef`` theo tên trên ổ mà
  ``stat_image`` trả (T-076), không theo chữ hoa thường trong nháp, để thẻ đọc từ tên thư mục thật
  (SL-T055-1, LC-T055-1).
- Nháp là dữ liệu chưa tin cậy (góp ý Lá Chắn T-046 số 11, điều kiện Lá Chắn T-048 và T-052): thẻ
  dựng lại qua ``ImageTags(...)``; nguồn ảnh nghiêng về ảnh AI (nháp ghi AI **hoặc** thẻ hiện tại
  nói AI thì là ảnh AI; nháp không bao giờ kéo ảnh AI về ảnh thật); alt, chú thích, prompt là chữ
  thường có giới hạn độ dài, chỉ được lọc và hiện, không chạy gì.
- Nháp khuôn 1 (chưa có ảnh) vẫn mở được. Dữ liệu ảnh hỏng (sửa tay, sai khuôn) chỉ làm mất ảnh
  đó (``DraftSnapshot.dropped_images`` đếm), phần chữ của bài giữ nguyên.

Trạng thái «Gửi nháp» (T-086, SL-T056-8, -11): ``SendState`` lưu ở bảng riêng ``send_states``
(không nằm trong JSON của nháp), nên lần tự lưu nháp không ghi đè, giờ lưu nháp không đổi, và nháp
cũ (không có dòng nào) vẫn mở như trước. Giao diện ghi «đang gửi» **trước** khi gửi, ghi kết quả
ngay khi có, đọc lại khi vẽ nút gửi (kể cả sau khi mở lại nháp, tải lại trang).

T-089: «đang gửi» ghi kiểu so rồi đặt (``save_send_state`` có ``expected``, một giao dịch giữ khóa
ghi) để hai tab cùng bài không cùng gửi (SL-T086-1). Lần duyệt alt nhớ băm nội dung file ảnh lúc
duyệt (``DraftImage.approved_sha256``) để nháp mở lại vẫn so được ảnh với bản đã duyệt.
"""

from __future__ import annotations

import re
import sqlite3
import unicodedata
import uuid
from collections.abc import Collection, Iterable, Iterator, Sequence
from contextlib import closing, contextmanager, suppress
from dataclasses import asdict, dataclass, field
from datetime import datetime
from functools import cache
from pathlib import Path
from typing import TYPE_CHECKING, Literal
from zoneinfo import ZoneInfo

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    PrivateAttr,
    ValidationError,
    ValidationInfo,
    ValidatorFunctionWrapHandler,
    field_validator,
    model_validator,
)
from pydantic_core import PydanticSerializationError  # đi kèm pydantic, không phải thư viện mới

from seo_app.ai.base import AI_ERROR_KINDS, AIError
from seo_app.config import DEFAULT_TIMEZONE, PROJECT_ROOT
from seo_app.content.models import OutlineItem, Research, Review
from seo_app.content.workflow import clean_ai_line, clean_research, clean_review
from seo_app.images.alt import (
    AI_ALT_PREFIX,
    AI_CAPTION_PREFIX,
    AltSuggestion,
    clean_alt_text,
    clean_suggestion,
)
from seo_app.images.data_dir import MSG_DATA_DIR_LINK, dir_has_link
from seo_app.images.folders import (
    MAX_REL_PATH_CHARS,
    ImageEntry,
    ImageFolderError,
    ImageLibrary,
    ImageRef,
    SubFolder,
)
from seo_app.images.tags import SOURCE_AI, SOURCE_REAL, ImageTags, TagError, tags_for_image
from seo_app.onpage.meta import has_link
from seo_app.plan import model as plan_model
from seo_app.sanitize import (
    break_autolinks,
    clean_ai_text,
    escape_link_syntax,
    strip_tags,
    unbreak_autolinks,
    unescape_link_syntax,
)
from seo_app.storage import sqlite_file

if TYPE_CHECKING:
    from seo_app.onpage.links import InternalLink
    from seo_app.storage.image_tags import ImageTagStore

DEFAULT_DRAFTS_FILE = PROJECT_ROOT / "data" / "drafts.sqlite"
MAX_DRAFTS = 30
MAX_DRAFT_BYTES = 5 * 1024 * 1024  # một nháp (JSON, UTF-8) không quá 5 MB
STEP_COUNT = 5  # Chuẩn bị · Dàn ý · Viết & kiểm tra · SEO · Xuất bản
# 1: chữ của bài (T-016). 2: thêm ảnh đã chọn cho chỗ cần ảnh (T-055). 3: gắn với dòng kế hoạch
# (``plan``, T-100). 4: ảnh AI tạo trong app và lượt chạy tự động (``DraftImage.generated_sha256``…,
# ``auto``; T-145, thiết kế T-140 2.7, T-141 1.8).
SCHEMA_VERSION = 4
_OLD_SCHEMA_VERSIONS = frozenset({1, 2, 3})  # vẫn mở được, nâng lên SCHEMA_VERSION khi mở
_NO_IMAGE_VERSIONS = frozenset({1})  # khuôn chưa có ảnh đã chọn
_ID_PATTERN = re.compile(r"[0-9a-f]{32}")
_SHA256_PATTERN = re.compile(r"[0-9a-f]{64}")  # băm SHA-256 dạng hex thường (``hexdigest``)
_SQLITE_TIMEOUT = 5  # giây chờ khi file đang bị một lần lưu khác giữ

# Kiểm file nháp (T-131, LC-T129-1, SL-T117-1; mẫu kho thẻ ảnh và ``search_cache``). Câu tạo bảng
# giữ **đúng chữ** của mọi bản trước (đối chiếu cả 21 bản ``drafts.py`` trong lịch sử git: ba câu
# này chưa từng đổi từ khi có bảng), nên file nháp cũ khớp ``_expected_schema``. File cũ chỉ thiếu
# bảng thêm sau (``send_states`` trước T-086, ``plan_writes`` trước T-100) thì được tạo thêm bảng.
_CREATE_TABLES = {
    "drafts": (
        "CREATE TABLE IF NOT EXISTS drafts ("
        "id TEXT PRIMARY KEY, title TEXT NOT NULL, keyword TEXT NOT NULL, "
        "saved_at TEXT NOT NULL, saved_ts REAL NOT NULL, data TEXT NOT NULL)"
    ),
    # File nháp tạo trước T-086 chưa có bảng này: tạo thêm, nháp cũ giữ nguyên.
    "send_states": (
        "CREATE TABLE IF NOT EXISTS send_states (id TEXT PRIMARY KEY, data TEXT NOT NULL)"
    ),
    # T-100: việc ghi Google Sheet còn nợ; file cũ chưa có thì tạo thêm.
    "plan_writes": (
        "CREATE TABLE IF NOT EXISTS plan_writes ("
        "id TEXT PRIMARY KEY, data TEXT NOT NULL, saved_ts REAL NOT NULL)"
    ),
}
_ALL_TABLES = frozenset(name.encode() for name in _CREATE_TABLES)
_COLUMNS = {
    "drafts": ("id", "title", "keyword", "saved_at", "saved_ts", "data"),
    "send_states": ("id", "data"),
    "plan_writes": ("id", "data", "saved_ts"),
}
_MAX_SQL_BYTES = 2048  # câu CREATE dài nhất của kho nháp chưa tới 200 byte
_JOURNAL_SUFFIXES = sqlite_file.JOURNAL_SUFFIXES
# Lớp phòng sau lớp kiểm cấu trúc (như kho thẻ ảnh, ``search_cache``): số bước tối đa của máy ảo
# SQLite cho mỗi kết nối, độ dài tối đa của một giá trị. Một nháp tối đa ``MAX_DRAFT_BYTES``: trần
# độ dài gấp bốn lần; số bước của mọi thao tác trên kho đầy (đo ở báo cáo T-131 lượt 2) chưa tới
# một phần trăm trần.
_MAX_VM_STEPS = 50_000_000
_PROGRESS_EVERY = 1000
_MAX_SQLITE_LENGTH = 4 * MAX_DRAFT_BYTES
# Lỗi do môi trường, không do file lạ (LC-T122-1; như ``site_index``): quyền, bận, khóa, hết bộ nhớ,
# chỉ đọc, vào ra, đầy ổ, không mở được, giao thức khóa. Bước kiểm file gặp các mã này thì giữ file,
# báo câu; mã khác (hỏng, «không phải cơ sở dữ liệu», «unsupported file format», giá trị quá dài,
# quá số bước…) là file lạ: đổi tên sang một bên.
_KEEP_FILE_CODES = sqlite_file.KEEP_FILE_CODES  # bộ chung của 5 kho (T-136)
_MSG_BROKEN = "File nháp bị lỗi nên không đọc/ghi được. Thử tải lại trang."
# B.4 (Lá Chắn T-131): SQLite báo «chỉ đọc» (mã 8) thì nói đúng như vậy, không nói «bị lỗi».
_MSG_READONLY = (
    "File nháp đang ở chế độ chỉ đọc (file hay thư mục data bị đặt «chỉ đọc», hoặc tài khoản máy "
    "không có quyền ghi) nên không lưu được. Bỏ chế độ chỉ đọc rồi thử lại."
)
# Câu ba trang (Bài viết, Kế hoạch, Soạn bài) hiện khi ``recovered_from`` có giá trị (T-136: B.2,
# B.4 của Lá Chắn T-131): nói thêm trường hợp lối tắt, và dấu «đã gửi» nằm trong file đã cất.
MSG_RECOVERED = (
    "File nháp cũ bị hỏng nên đã được cất sang một bên (tên «{name}», cùng thư mục). Nếu chỗ đặt "
    "file nháp là một lối tắt thì chỉ lối tắt được cất đi, nơi nó trỏ tới không bị đụng. App bắt "
    "đầu file nháp mới. Dấu «đã gửi» của các bài đã gửi lên website nằm trong file cũ, nên trước "
    "khi gửi lại một bài, hãy xem trên WordPress bài đó đã có chưa để khỏi gửi trùng."
)
_MSG_NOT_A_FILE = "Chỗ đặt file nháp đang là một thư mục, app không dùng được."
# Giờ trong tên file kho cất sang một bên (``_move_aside``); ``moved_aside_names`` dò đúng khuôn
# này (T-137): ``<tên>.hong-YYYYmmdd-HHMMSS<đuôi>``, thêm ``-N`` (N từ 2 tới 9999) khi trùng giây.
_MOVED_STAMP = "%Y%m%d-%H%M%S"
_MOVED_TAIL = r"\.hong-([0-9]{8}-[0-9]{6})(?:-([2-9]|[1-9][0-9]{1,3}))?"

# Ảnh đã chọn (T-055). Số thứ tự thư mục gốc lớn hơn mức này không thể do app ghi: bỏ ảnh đó.
# Số trong khoảng mà thư mục chưa khai báo thì giữ, ``check_draft_images`` báo "không có".
MAX_ROOT_INDEX = 999
# Giới hạn lưu trữ (ký tự, sau khi lọc). Rộng hơn giới hạn viết alt trong config/content.toml
# (mặc định 125 và 200) để đổi cấu hình không cắt mất alt đã duyệt; giao diện kiểm lại theo cấu
# hình trước khi dùng.
MAX_ALT_CHARS = 500
MAX_CAPTION_CHARS = 1000
MAX_PROMPT_CHARS = 4000
_RAW_TEXT_FACTOR = 4  # chữ thô dài hơn giới hạn × số này thì cắt bớt trước khi lọc (đỡ tốn công)
_MAX_CATEGORY_CHARS = 300  # như ``seo_app.images.tags``: dài hơn thì không phải một thẻ
# Khóa ``context`` khi đọc nháp từ file: ảnh hỏng thì bỏ ảnh và ghi vào danh sách này.
_DROPPED_IMAGES = "dropped_images"
# Danh sách thư mục không xác nhận được tên thư mục chứa ảnh, hay cho tên khác mà ảnh ở tên đó
# không phải ảnh vừa kiểm (SL-T055-1, LC-T055-2). Không có đường dẫn máy. Cách làm lại là đi từ
# thư mục ảnh gốc xuống, không mở thư mục theo đường dẫn ghi trong nháp (LC-T055-1).
_MSG_FOLDER_NAME = (
    "Chưa kiểm được tên thư mục chứa ảnh này (thư mục vừa đổi tên hoặc ảnh vừa thay đổi trong lúc "
    "kiểm). Hãy mở lại từ thư mục ảnh gốc rồi chọn lại ảnh."
)
# Trạng thái gửi (T-086): một dòng JSON vài chục byte; lớn hơn mức này là bị sửa tay, hỏng.
MAX_SEND_STATE_BYTES = 4096
_MSG_SEND_STATE_BROKEN = "Trạng thái gửi ghi trong nháp bị hỏng nên không đọc được."
_MSG_DRAFT_GONE = "Nháp này không còn trong kho nháp (có thể vừa bị xóa ở tab khác)."
# So giờ lưu (T-145, LC-T141-11): nháp vừa được lưu ở chỗ khác sau lần mở hay lần lưu mà ta biết.
_MSG_DRAFT_CONFLICT = (
    "Nháp này vừa được lưu ở tab khác (hay bởi lượt chạy tự động) nên app không ghi đè. Mở lại "
    "nháp để xem bản mới nhất."
)
_MSG_EXPECTED_TIME = "Giờ lưu dùng để so phải có múi giờ."
# Ảnh AI tạo trong app (khuôn 4; thiết kế T-140 2.7; LC-T140-20).
AI_IMAGE_GENERATOR = "cloudflare-flux-1-schnell"  # hằng: FLUX.1 [schnell] trên Cloudflare
MIN_IMAGE_STEPS = 1
MAX_IMAGE_STEPS = 8  # như ``seo_app.ai.registry.IMAGE_MAX_STEPS`` (test giữ hai số bằng nhau)
MAX_IMAGE_HISTORY = 3  # số ảnh trước giữ để «quay lại ảnh trước»
MAX_SENT_PROMPT_CHARS = 2048  # như ``seo_app.ai.cloudflare_images.MAX_PROMPT_CHARS``
# Lượt chạy tự động (khuôn 4; thiết kế T-141 1.8). Chỉ mã cố định, không chữ tự do: trang đổi mã
# thành câu tiếng Việt. Không lưu «đang chạy»: trạng thái chạy chỉ ở sổ việc trong bộ nhớ (T-149).
AUTO_ORIGINS = frozenset({"keyword", "plan"})
AUTO_STEPS = (
    "research",  # ① nghiên cứu
    "outline",  # ② dàn ý
    "write",  # ③ viết
    "review",  # ④ rà soát, tự sửa
    "seo",  # ⑤ SEO
    "image_pick",  # ⑥ tự chọn ảnh thư mục
    "image_texts",  # ⑥ chữ ảnh cả bài
    "image_make",  # ⑥ tạo ảnh AI
)
AUTO_STOPS = frozenset({
    *AI_ERROR_KINDS,  # loại lỗi AI, cùng tên với lỗi Cloudflare (T-142, T-148)
    "user",  # người dùng bấm Dừng
    "conflict",  # nháp vừa được lưu ở chỗ khác (save so giờ lưu)
    "app_closed",  # app tắt giữa chừng
})  # fmt: skip
AUTO_NOTES = frozenset({
    "notes_masked",  # ghi chú kế hoạch có số điện thoại, email: đã che
    "notes_price",  # ghi chú kế hoạch có giá
    "no_web_search",  # bước nghiên cứu không tìm Google (T-138)
    "no_post_list",  # chưa có danh sách bài đã đăng: chưa gợi ý liên kết nội bộ
    "review_not_rechecked",  # lần chấm lại văn phong lỗi
    "seo_incomplete",  # ô SEO hỏng, để trống
    "image_texts_failed",  # chưa viết được chữ ảnh
    "images_stopped",  # ngừng tạo ảnh AI vì lỗi Cloudflare
})  # fmt: skip
MAX_AUTO_ATTEMPTS = 20
MAX_GAPS = 10
MAX_GAP_SENTENCE_CHARS = 2000
MAX_GAP_NEED_CHARS = 200
# Trạng thái gửi của nháp đã bị xóa hay bị dọn (T-130) giữ lại thành dòng «mồ côi» (không có nháp
# đi kèm); giữ tối đa chừng này dòng mồ côi ghi gần nhất, như việc ghi Sheet còn nợ (T-100).
MAX_ORPHAN_SEND_STATES = 200
# Việc ghi Google Sheet còn nợ (T-100): một dòng JSON vài trăm byte; giữ tối đa chừng này việc.
MAX_PLAN_WRITE_BYTES = 4096
MAX_PLAN_WRITES = 200
_MSG_PLAN_WRITE_BROKEN = "Việc ghi Google Sheet còn nợ của nháp này bị hỏng nên không đọc được."
_SHEET_HASH_PATTERN = _SHA256_PATTERN
# Prompt: bỏ ký tự điều khiển (trừ xuống dòng, tab), ký tự vô hình/định dạng (kể cả ký tự đảo
# hướng chữ), surrogate lẻ (không ghi được ra UTF-8).
_PROMPT_DROP = frozenset({"Cc", "Cf", "Cs"})
_category = unicodedata.category


class DraftError(Exception):
    """Lỗi kho nháp; thông báo tiếng Việt, hiện thẳng được cho người dùng."""


class DraftGoneError(DraftError):
    """Nháp cần ghi đè không còn trong kho (``save(..., must_exist=True)``, T-092)."""


class DraftConflictError(DraftError):
    """Nháp đã được lưu ở chỗ khác sau lần mở hay lần lưu mà ta biết (``save(...,
    expected_saved_at=…)``, T-145, LC-T141-11): không ghi gì, không thử lại. Lượt chạy tự động dừng
    với mã ``conflict``."""


_UNSET = object()  # ``save_plan_write``: không so rồi đặt


def new_draft_id() -> str:
    """Mã nháp mới: 32 ký tự hex ngẫu nhiên."""
    return uuid.uuid4().hex


def _check_id(draft_id: str) -> str:
    if not isinstance(draft_id, str) or not _ID_PATTERN.fullmatch(draft_id):
        raise DraftError("Mã nháp không hợp lệ.")
    return draft_id


# ---------------------------------------------------------------------- khuôn


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


def _drop_surrogates(text: str) -> str:
    """Bỏ surrogate lẻ: không ghi được ra UTF-8 (lưu nháp báo "ký tự lạ"), giao diện lỗi khi
    hiện."""
    return "".join(ch for ch in text if _category(ch) != "Cs")


def _one_line(value: object, limit: int) -> object:
    """Alt, chú thích: lọc như chữ AI (``clean_alt_text``: bỏ thẻ HTML, link, ký tự vô hình; một
    dòng), tối đa ``limit`` ký tự. Không phải chữ thì trả nguyên để pydantic báo sai khuôn."""
    if not isinstance(value, str):
        return value
    return clean_alt_text(_drop_surrogates(value[: limit * _RAW_TEXT_FACTOR]), limit)


def _clean_prompt(value: object) -> object:
    """Prompt ảnh AI: giữ nhiều dòng, bỏ ký tự điều khiển/vô hình, tối đa ``MAX_PROMPT_CHARS``.

    Chỉ là chữ để hiện (ô sửa, ``st.code``) và gửi cho AI tạo ảnh khi người dùng bấm; không bỏ thẻ
    HTML hay escape (chữ trong ô sửa không phải Markdown, bản sao chép phải đúng chữ).
    """
    if not isinstance(value, str):
        return value
    text = value[: MAX_PROMPT_CHARS * _RAW_TEXT_FACTOR]
    text = unicodedata.normalize("NFC", text.replace("\r\n", "\n").replace("\r", "\n"))
    kept = "".join(ch for ch in text if ch in "\n\t" or _category(ch) not in _PROMPT_DROP)
    return kept.strip()[:MAX_PROMPT_CHARS].rstrip()


def _ai_tags(category: str) -> ImageTags:
    """Thẻ ảnh AI (chỉ có hạng mục), dựng qua ``ImageTags(...)``; hạng mục sai thì bỏ trống."""
    try:
        return ImageTags(source=SOURCE_AI, category=category)
    except TagError:
        return ImageTags(source=SOURCE_AI)


def _ai_prefixed(text: str, *, caption: bool = False) -> str:
    """Alt (hay chú thích) của ảnh AI bắt đầu bằng đúng một tiền tố «Minh họa» (hay «Ảnh minh họa
    (AI)»), ghép bằng chính hàm của luồng gợi ý alt (``clean_suggestion``, quy tắc C6 Lá Chắn
    T-051): bỏ tiền tố tự viết, cắt phần thân theo ranh giới từ, ghi lại tiền tố chuẩn. Bỏ tiền tố
    rồi không còn chữ nào (alt chỉ là «minh họa», «???») thì trả chuỗi rỗng."""
    try:
        fixed = clean_suggestion(
            AltSuggestion(alt=text, caption=text),
            ai_generated=True,
            max_chars=MAX_ALT_CHARS,
            caption_max_chars=MAX_CAPTION_CHARS,
        )
    except AIError:
        return ""
    return fixed.caption if caption else fixed.alt


def _sent_prompt(value: object) -> str:
    """Prompt đã gửi Cloudflare của một ảnh trước: lọc như ``prompt`` (bỏ ký tự điều khiển, vô
    hình), không rỗng, ≤ ``MAX_SENT_PROMPT_CHARS`` ký tự; dài hơn là sai khuôn (không cắt)."""
    text = _clean_prompt(value)
    if not isinstance(text, str) or not text or len(text) > MAX_SENT_PROMPT_CHARS:
        raise ValueError(f"prompt ảnh trước phải có chữ, tối đa {MAX_SENT_PROMPT_CHARS} ký tự")
    return text


class DraftImageVersion(_Strict):
    """Một ảnh AI tạo trước đó cho cùng chỗ ảnh (khuôn 4; T-140 2.7: «quay lại ảnh trước»): băm
    SHA-256 của file WebP trong kho ảnh AI (``data/ai_images``) và prompt đã gửi. Kiểm chặt: băm sai
    dạng, prompt rỗng hay dài quá là sai khuôn."""

    sha256: str
    prompt: str

    @field_validator("sha256", mode="before")
    @classmethod
    def _sha256_hex(cls, value: object) -> str:
        if isinstance(value, str) and _SHA256_PATTERN.fullmatch(value):
            return value
        raise ValueError("băm ảnh phải là 64 ký tự hex thường")

    @field_validator("prompt", mode="before")
    @classmethod
    def _prompt_sent(cls, value: object) -> str:
        return _sent_prompt(value)


class DraftImage(_Strict):
    """Ảnh đã chọn cho một chỗ cần ảnh (T-055).

    Hai loại:

    - **Ảnh trong thư mục ảnh** (ảnh thật, hoặc ảnh AI người dùng để trong thư mục): ``root_index``
      và ``rel_path`` là ``ImageRef`` của T-048, kiểm bằng chính ``ImageRef(...)`` mỗi lần tạo
      (chặn ``..``, ổ đĩa, đường dẫn tuyệt đối, UNC…). Không bao giờ lưu đường dẫn tuyệt đối (F1).
      Tạo bằng ``DraftImage.from_library`` từ kết quả quét.
    - **Ảnh tạo bằng AI** (``root_index`` là ``None``): chỉ lưu prompt, không lưu ảnh hay đường dẫn.
      Luôn là ảnh AI.

    Nguồn ảnh nghiêng về ảnh AI: chỉ đúng chữ ``"that"`` mới là ảnh thật, mọi giá trị khác đọc
    thành ``"ai"``. Hạng mục chỉ nhận giá trị ``ImageTags`` chấp nhận (sai thì bỏ trống, không giữ
    chữ lạ). Alt, chú thích: một dòng, đã lọc, tối đa ``MAX_ALT_CHARS``/``MAX_CAPTION_CHARS``; alt
    rỗng thì không thể "đã duyệt". Prompt: nhiều dòng, tối đa ``MAX_PROMPT_CHARS``.

    ``approved_sha256`` (T-089, Ghi nhận 1 của Lá Chắn T-086): băm SHA-256 nội dung file ảnh lúc
    người dùng duyệt alt, để nháp mở lại vẫn so được ảnh trên máy với bản đã duyệt. Chỉ đi cùng lần
    duyệt của ảnh trong thư mục ảnh; sai dạng thì bỏ (giao diện bắt duyệt lại, không bỏ ảnh). Trống
    thì không ghi vào JSON: nháp không có băm giữ đúng khuôn cũ.

    **Ảnh AI tạo trong app** (khuôn 4; T-140 2.7; LC-T140-20), chỉ khi ``root_index`` là ``None``:
    ``generated_sha256`` (băm SHA-256 của file WebP trong kho ảnh AI, 64 ký tự hex thường),
    ``generator`` (đúng hằng ``AI_IMAGE_GENERATOR``), ``steps`` (số nguyên 1–8, không nhận
    ``True``), ba trường đi cùng nhau; ``history``: tối đa ``MAX_IMAGE_HISTORY`` ảnh trước (băm +
    prompt đã gửi ≤ 2048 ký tự). ``prompt`` là prompt đã gửi. Kiểm chặt: sai là sai khuôn (đọc nháp
    từ file thì chỉ bỏ ảnh đó). Trường trống không ghi vào JSON: nháp cũ giữ đúng khuôn cũ. Khuôn
    không có chỗ cho mã công trình, khu vực hay giai đoạn (``extra="forbid"``): ảnh AI chỉ có hạng
    mục (LC-T140-13). File ảnh mất trên máy: ``check_generated_images``.
    """

    source: str = SOURCE_AI
    root_index: int | None = Field(default=None, strict=True, ge=0, le=MAX_ROOT_INDEX)
    rel_path: str = Field(default="", max_length=MAX_REL_PATH_CHARS)
    category: str = ""
    alt: str = ""
    alt_approved: bool = Field(default=False, strict=True)
    caption: str = ""
    prompt: str = ""
    approved_sha256: str = Field(default="", exclude_if=lambda value: not value)
    generated_sha256: str = Field(default="", exclude_if=lambda value: not value)
    generator: str = Field(default="", exclude_if=lambda value: not value)
    steps: int | None = Field(
        default=None,
        strict=True,
        ge=MIN_IMAGE_STEPS,
        le=MAX_IMAGE_STEPS,
        exclude_if=lambda value: value is None,
    )
    history: list[DraftImageVersion] = Field(
        default_factory=list, max_length=MAX_IMAGE_HISTORY, exclude_if=lambda value: not value
    )

    @field_validator("source", mode="before")
    @classmethod
    def _source_or_ai(cls, value: object) -> str:
        return SOURCE_REAL if isinstance(value, str) and value == SOURCE_REAL else SOURCE_AI

    @field_validator("category", mode="before")
    @classmethod
    def _known_category(cls, value: object) -> str:
        # Dựng lại qua ImageTags (tự kiểm theo danh sách hạng mục cố định, điều kiện Lá Chắn T-052).
        if not isinstance(value, str) or not value or len(value) > _MAX_CATEGORY_CHARS:
            return ""
        try:
            return ImageTags(category=value).category
        except TagError:
            return ""

    @field_validator("alt", mode="before")
    @classmethod
    def _clean_alt(cls, value: object) -> object:
        return _one_line(value, MAX_ALT_CHARS)

    @field_validator("caption", mode="before")
    @classmethod
    def _clean_caption(cls, value: object) -> object:
        return _one_line(value, MAX_CAPTION_CHARS)

    @field_validator("prompt", mode="before")
    @classmethod
    def _clean_prompt_text(cls, value: object) -> object:
        return _clean_prompt(value)

    @field_validator("approved_sha256", mode="before")
    @classmethod
    def _sha256_or_empty(cls, value: object) -> str:
        if isinstance(value, str) and _SHA256_PATTERN.fullmatch(value):
            return value
        return ""

    @field_validator("generated_sha256", mode="before")
    @classmethod
    def _generated_hex(cls, value: object) -> str:
        if isinstance(value, str) and (value == "" or _SHA256_PATTERN.fullmatch(value)):
            return value
        raise ValueError("băm ảnh AI phải là 64 ký tự hex thường")

    @field_validator("generator", mode="before")
    @classmethod
    def _known_generator(cls, value: object) -> str:
        if isinstance(value, str) and value in ("", AI_IMAGE_GENERATOR):
            return value
        raise ValueError("công cụ tạo ảnh không có trong danh sách")

    @model_validator(mode="after")
    def _check_place(self) -> DraftImage:
        generated = (bool(self.generated_sha256), bool(self.generator), self.steps is not None)
        if any(generated):
            if not all(generated):
                raise ValueError("ảnh AI tạo trong app phải có đủ băm, công cụ tạo và số bước")
            if self.root_index is not None:
                raise ValueError("ảnh trong thư mục ảnh không mang trường của ảnh AI tạo trong app")
        if self.history and self.root_index is not None:
            raise ValueError("ảnh trong thư mục ảnh không có ảnh AI trước")
        if self.root_index is None:
            if self.rel_path:
                raise ValueError("đường dẫn ảnh thiếu số thứ tự thư mục gốc")
            self.source = SOURCE_AI  # ảnh tạo bằng AI không bao giờ là ảnh thật
        else:
            try:
                ImageRef(self.root_index, self.rel_path)
            except ImageFolderError:
                raise ValueError("đường dẫn ảnh không hợp lệ") from None
        if not self.alt:
            self.alt_approved = False
        if not self.alt_approved or self.root_index is None:
            self.approved_sha256 = ""  # băm chỉ đi cùng lần duyệt của ảnh trong thư mục ảnh
        return self

    @classmethod
    def from_library(
        cls,
        image: ImageRef | ImageEntry,
        tags: ImageTags,
        *,
        alt: str = "",
        alt_approved: bool = False,
        caption: str = "",
        prompt: str = "",
        approved_sha256: str = "",
    ) -> DraftImage:
        """Ảnh chọn từ thư mục ảnh. ``image``: ``ImageEntry``/``ImageRef`` **của kết quả quét**
        (khóa lựa chọn, điều kiện Lá Chắn T-048); ``tags``: thẻ đang dùng cho ảnh (``resolve``)."""
        ref = image.ref if isinstance(image, ImageEntry) else image
        if not isinstance(ref, ImageRef) or not isinstance(tags, ImageTags):
            raise TypeError("from_library cần ImageRef (hoặc ImageEntry) và ImageTags.")
        return cls(
            source=tags.source,
            root_index=ref.root_index,
            rel_path=ref.rel_path,
            category=tags.category,
            alt=alt,
            alt_approved=alt_approved,
            caption=caption,
            prompt=prompt,
            approved_sha256=approved_sha256,
        )

    @property
    def is_generated(self) -> bool:
        """Ảnh tạo bằng AI (không nằm trong thư mục ảnh)."""
        return self.root_index is None

    @property
    def ref(self) -> ImageRef | None:
        """``ImageRef`` dựng lại (đã kiểm dạng chữ); ảnh tạo bằng AI: ``None``. Muốn biết ảnh còn
        dùng được trên máy này không thì dùng ``check_draft_images``."""
        if self.root_index is None:
            return None
        return ImageRef(self.root_index, self.rel_path)


def _ai_wording(image: DraftImage) -> DraftImage:
    """Chữ đi kèm ảnh AI: alt bắt đầu «Minh họa», chú thích bắt đầu «Ảnh minh họa (AI)» (quy tắc C6
    Lá Chắn T-051, SL-T055-2). Code bảo đảm, không trông vào người hay AI.

    Alt duyệt khi ảnh còn là ảnh thật (hay nháp sửa tay) tả ảnh như công trình thật: thêm tiền tố
    **và** bỏ "đã duyệt", vì chữ đã đổi không còn là chữ người dùng đã duyệt, người dùng đọc lại
    rồi duyệt (hay bấm gợi ý lại với ``ai_generated=True``). Alt, chú thích đã có tiền tố thì giữ
    nguyên, kể cả "đã duyệt"; alt, chú thích trống thì để trống.
    """
    update: dict[str, object] = {}
    if image.alt and not image.alt.startswith(AI_ALT_PREFIX):
        update.update(alt=_ai_prefixed(image.alt), alt_approved=False)
    if image.caption and not image.caption.startswith(AI_CAPTION_PREFIX):
        update["caption"] = _ai_prefixed(image.caption, caption=True)
    if not update:
        return image
    return DraftImage.model_validate({**image.model_dump(), **update})


class DraftPart(_Strict):
    """Một phần của bài: tiêu đề, mọi phiên bản (để quay lại bản trước) và bản đang chọn."""

    heading: str
    versions: list[str] = Field(min_length=1)
    current: int = Field(default=0, ge=0)
    image: str = ""  # mô tả chỗ cần ảnh; trống nếu phần này không cần ảnh
    chosen_image: DraftImage | None = None  # ảnh đã chọn cho chỗ cần ảnh (T-055)

    @field_validator("versions")
    @classmethod
    def _escape_versions(cls, versions: list[str]) -> list[str]:
        # Thân bài trong session luôn ở dạng đã escape link. Chạy lại (idempotent, bản đúng
        # không đổi) để file bị sửa tay cũng không chèn được link Markdown vào bài.
        return [escape_link_syntax(text) for text in versions]

    @field_validator("chosen_image", mode="wrap")
    @classmethod
    def _drop_broken_image(
        cls, value: object, handler: ValidatorFunctionWrapHandler, info: ValidationInfo
    ) -> DraftImage | None:
        """Đọc nháp từ file (``DraftStore.load``): ảnh sai khuôn thì bỏ riêng ảnh đó và đếm, phần
        chữ của bài giữ nguyên. Tạo trong code (giao diện, ``save``): sai khuôn là lỗi, báo ngay."""
        try:
            return handler(value)
        except ValidationError:
            dropped = (info.context or {}).get(_DROPPED_IMAGES)
            if not isinstance(dropped, list):
                raise
            dropped.append(info.field_name)
            return None

    @model_validator(mode="after")
    def _current_in_range(self) -> DraftPart:
        if self.current >= len(self.versions):
            raise ValueError("phiên bản đang chọn nằm ngoài danh sách phiên bản")
        return self

    @property
    def text(self) -> str:
        return self.versions[self.current]


# ---------------------------------------------------------------------- bước SEO (T-041)

MAX_META_VERSIONS = 20  # số bản meta title/description giữ lại để quay lại bản trước
MAX_SEO_TEXT_CHARS = 500  # một bản meta, slug (ký tự, sau chuẩn hóa); Google chỉ hiện ~60/160
MAX_DRAFT_LINKS = 30  # như ``seo_app.onpage.links.MAX_CONSIDERED``


def _from_file(info: ValidationInfo) -> bool:
    """Đang đọc nháp từ file (``DraftStore.load`` truyền danh sách đếm ảnh hỏng vào context)."""
    return isinstance((info.context or {}).get(_DROPPED_IMAGES), list)


def _seo_text(value: object) -> object:
    """Meta title, description, slug: chuẩn hóa nhẹ (NFC, một dòng: mọi khoảng trắng gộp thành một
    dấu cách; bỏ surrogate lẻ, thứ không lưu, không hiện được), tối đa ``MAX_SEO_TEXT_CHARS``.

    **Không** bỏ thẻ HTML, ``%%``, ký tự điều khiển hay ký tự lạ khác: chữ chỉ được hiện trong ô
    sửa, bộ kiểm meta (``check_title``, ``check_description``, ``check_slug``) xét chữ này và báo
    Chặn kèm câu báo để người dùng thấy mà sửa, không lặng lẽ bỏ ký tự rồi chép hay ghi lên website
    (T-041 lượt 3: trước đó chuẩn hóa ở đây bỏ hết nên bộ kiểm không còn thấy). Không phải chữ thì
    trả nguyên để pydantic báo sai khuôn."""
    if not isinstance(value, str):
        return value
    text = _drop_surrogates(value[: MAX_SEO_TEXT_CHARS * _RAW_TEXT_FACTOR])
    text = " ".join(unicodedata.normalize("NFC", text).split())
    return text[:MAX_SEO_TEXT_CHARS].rstrip()


class DraftMetaVersions(_Strict):
    """Các bản của một ô meta (title hoặc description) và bản đang dùng, như ``DraftPart``: AI gợi
    ý, viết lại hay người dùng sửa thì giao diện thêm bản mới; quay lại là lùi ``current``.

    Giữ tối đa ``MAX_META_VERSIONS`` bản: bỏ các bản cũ nhất, nhưng **không bao giờ** bỏ bản đang
    dùng (SL-T041-4); ``current`` ngoài khoảng thì về bản cuối (không báo lỗi, để lần tự lưu không
    hỏng vì một chỉ số)."""

    versions: list[str] = Field(default_factory=list)
    current: int = Field(default=0, ge=0)

    @field_validator("versions", mode="before")
    @classmethod
    def _clean_versions(cls, value: object) -> object:
        return [_seo_text(text) for text in value] if isinstance(value, list) else value

    @model_validator(mode="after")
    def _keep_recent(self) -> DraftMetaVersions:
        current = min(self.current, max(len(self.versions) - 1, 0))
        extra = len(self.versions) - MAX_META_VERSIONS
        if extra > 0:
            dropped = set(range(extra + 1)) - {current}  # các bản cũ nhất, trừ bản đang dùng
            if len(dropped) > extra:
                dropped.discard(extra)
            self.versions = [text for i, text in enumerate(self.versions) if i not in dropped]
            current -= sum(1 for i in dropped if i < current)
        self.current = current
        return self

    @property
    def text(self) -> str:
        """Bản đang dùng (chưa có bản nào thì chuỗi rỗng)."""
        return self.versions[self.current] if self.versions else ""


class DraftLink(_Strict):
    """Một liên kết nội bộ đã kiểm (``seo_app.onpage.links.InternalLink``) và cột «Dùng».

    Điều kiện Lá Chắn T-039 số 2b: ghi bằng ``DraftLink.from_link`` (``asdict``); đọc thì dựng lại
    ``InternalLink(**d)`` (mỗi lần tạo ``DraftLink``), sai khuôn thì bỏ riêng liên kết đó
    (``DraftSeo``). Không có địa chỉ: chèn link luôn qua ``apply_links``/``place_links``, địa chỉ
    lấy từ danh sách bài lúc đó, kiểm lại từ đầu. ``anchor`` là chữ thuần, hiện bằng chữ thường.
    """

    section: int = Field(strict=True)
    anchor: str
    post_id: int = Field(strict=True)
    use: bool = Field(default=True, strict=True)

    @model_validator(mode="after")
    def _is_internal_link(self) -> DraftLink:
        self.to_link()  # ValueError nếu sai khuôn của InternalLink
        return self

    def to_link(self) -> InternalLink:
        """``InternalLink`` dựng lại (đã kiểm); đưa vào ``apply_links``/``place_links``."""
        # Nhập muộn: onpage.links → storage.site_index → storage/__init__ → drafts (vòng nhập).
        from seo_app.onpage.links import InternalLink

        return InternalLink(section=self.section, anchor=self.anchor, post_id=self.post_id)

    @classmethod
    def from_link(cls, link: InternalLink, *, use: bool = True) -> DraftLink:
        return cls(**asdict(link), use=use)


class DraftSeo(_Strict):
    """Lựa chọn ở bước SEO (T-041): meta title, meta description (kèm các bản trước), slug, liên
    kết nội bộ AI gợi ý (cột «Dùng»), có dùng schema FAQ không. Tự lưu cùng nháp như bước 1–3.

    Đọc từ file là dữ liệu chưa tin cậy: chữ được chuẩn hóa (``_seo_text``), liên kết dựng lại
    qua ``InternalLink`` (sai thì bỏ riêng liên kết đó). Giao diện vẫn hiện bằng chữ thuần hoặc đã
    escape, và kiểm lại bằng ``seo_app.onpage`` (``check_title``, ``check_slug``…) trước khi dùng.
    """

    title: DraftMetaVersions = Field(default_factory=DraftMetaVersions)
    description: DraftMetaVersions = Field(default_factory=DraftMetaVersions)
    slug: str = ""
    links: list[DraftLink] = Field(default_factory=list, max_length=MAX_DRAFT_LINKS)
    use_faq: bool = Field(default=False, strict=True)

    @field_validator("slug", mode="before")
    @classmethod
    def _clean_slug(cls, value: object) -> object:
        return _seo_text(value)

    @field_validator("links", mode="wrap")
    @classmethod
    def _drop_broken_links(
        cls, value: object, handler: ValidatorFunctionWrapHandler, info: ValidationInfo
    ) -> list[DraftLink]:
        """Đọc nháp từ file: liên kết sai khuôn thì bỏ riêng liên kết đó, quá nhiều thì bỏ phần
        thừa. Tạo trong code (giao diện, ``save``): sai khuôn là lỗi, báo ngay."""
        if not _from_file(info) or not isinstance(value, list):
            return handler(value)
        kept = []
        for item in value[:MAX_DRAFT_LINKS]:
            try:
                DraftLink.model_validate(item)
            except ValidationError:
                continue
            kept.append(item)
        return handler(kept)


def _plan_key(value: object) -> str:
    """Mã bài đúng dạng chuẩn (``B-001``): khác dạng chuẩn là dữ liệu sửa tay."""
    if not isinstance(value, str) or len(value) > 9:
        raise ValueError("mã bài sai")
    key = plan_model.parse_key(value)
    if not key or key != value:
        raise ValueError("mã bài sai")
    return key


def _sheet_hash(value: object) -> str:
    if not isinstance(value, str) or not _SHEET_HASH_PATTERN.fullmatch(value):
        raise ValueError("mã băm Sheet phải là 64 ký tự hex")
    return value


class DraftPlanRef(_Strict):
    """Nháp mở từ một dòng kế hoạch (thiết kế T-094 mục 1.6; T-100).

    - ``key``: Mã bài của dòng (``B-001``); ``sheet_hash``: mã băm SHA-256 của mã Google Sheet
      (không giữ mã gốc, LC-T094-29).
    - ``status``, ``wp_post_id``: trạng thái và Mã bài WordPress của dòng lúc mở bài: ghi trạng
      thái sau khi gửi chỉ khi dòng chưa bị đổi ở nơi khác (``seo_app.plan.sync.write_status``).
    - ``opened_at``: lúc mở (có múi giờ).

    Đọc từ file là dữ liệu chưa tin cậy: khuôn chặt, không có chữ nào để hiện ra giao diện."""

    key: str
    sheet_hash: str
    status: str
    wp_post_id: int | None = Field(default=None, ge=1, le=plan_model.MAX_POST_ID, strict=True)
    opened_at: AwareDatetime

    @field_validator("key", mode="before")
    @classmethod
    def _valid_key(cls, value: object) -> str:
        return _plan_key(value)

    @field_validator("sheet_hash", mode="before")
    @classmethod
    def _valid_hash(cls, value: object) -> str:
        return _sheet_hash(value)

    @field_validator("status", mode="before")
    @classmethod
    def _valid_status(cls, value: object) -> str:
        if not isinstance(value, str) or value not in plan_model.STATUSES:
            raise ValueError("trạng thái kế hoạch không thuộc danh sách")
        return value


# Trạng thái app tự ghi vào dòng kế hoạch (câu hỏi 4A): «Đang viết» khi mở bài, rồi sau khi gửi.
APP_PLAN_STATUSES = (
    plan_model.STATUS_WRITING,
    plan_model.STATUS_DRAFT_SENT,
    plan_model.STATUS_SCHEDULED,
    plan_model.STATUS_PUBLISHED,
)


class PlanStatusWrite(_Strict):
    """Một việc ghi trạng thái vào dòng kế hoạch trên Google Sheet (thiết kế T-094 mục 1.7; T-100):
    trạng thái mới, Mã bài WordPress, ngày đăng thực tế (giờ hẹn hay giờ đăng), kèm trạng thái và
    Mã bài WordPress lúc mở bài (``expect_*``) để kiểm xung đột. Lưu trong ``drafts.sqlite`` khi
    chưa ghi được (mất mạng); thử lại chỉ ghi Sheet, không bao giờ gửi lại WordPress (LC-T094-30).

    Đọc từ file là dữ liệu chưa tin cậy: khuôn chặt (đúng kiểu, giờ có múi giờ)."""

    key: str
    sheet_hash: str
    status: str
    wp_post_id: int | None = Field(default=None, ge=1, le=plan_model.MAX_POST_ID, strict=True)
    published_at: AwareDatetime | None = None
    expect_status: str
    expect_post_id: int | None = Field(default=None, ge=1, le=plan_model.MAX_POST_ID, strict=True)
    created_at: AwareDatetime

    @field_validator("key", mode="before")
    @classmethod
    def _valid_key(cls, value: object) -> str:
        return _plan_key(value)

    @field_validator("sheet_hash", mode="before")
    @classmethod
    def _valid_hash(cls, value: object) -> str:
        return _sheet_hash(value)

    @field_validator("status", mode="before")
    @classmethod
    def _valid_status(cls, value: object) -> str:
        if not isinstance(value, str) or value not in APP_PLAN_STATUSES:
            raise ValueError("app chỉ ghi trạng thái Đang viết, Đã gửi nháp, Đã hẹn giờ, Đã đăng")
        return value

    @field_validator("expect_status", mode="before")
    @classmethod
    def _valid_expect(cls, value: object) -> str:
        if not isinstance(value, str) or value not in plan_model.STATUSES:
            raise ValueError("trạng thái kế hoạch không thuộc danh sách")
        return value

    @model_validator(mode="after")
    def _post_for_sent(self) -> PlanStatusWrite:
        if self.status != plan_model.STATUS_WRITING and self.wp_post_id is None:
            raise ValueError("gửi xong thì phải có Mã bài WordPress")
        if self.status == plan_model.STATUS_WRITING and (
            self.wp_post_id is not None or self.published_at is not None
        ):
            raise ValueError("«Đang viết» không có Mã bài WordPress, ngày đăng")
        return self


MAX_AUTO_IMAGES = 8  # số ảnh AI tối đa mỗi lượt chạy (C9 của T-140)


def _plain_line(value: str) -> str:
    """Một dòng chữ thường: không xuống dòng, không ký tự điều khiển, vô hình, surrogate lẻ."""
    if any(_category(ch) in {"Cc", "Cf", "Cs", "Zl", "Zp"} for ch in value):
        raise ValueError("phải là một dòng chữ thường")
    return value


class DraftGap(_Strict):
    """Một chỗ viết chung vì thiếu chất liệu thật (``AutoState.gaps``; T-141 1.4, LC-T144-5).

    Kiểm chặt khi đọc nháp: số phần không âm; câu, «cần bổ sung gì» là một dòng chữ thường;
    «cần bổ sung gì» ≤ 200 ký tự, không link, email, số điện thoại. Chỉ hiện ở bước duyệt cuối,
    không vào bài, không lên website.

    Câu chép nguyên văn từ thân bài, mà thân bài đã qua ``clean_ai_text``: địa chỉ web, email trong
    câu mang ``AUTOLINK_BREAK`` (ký tự rộng 0) do ``break_autolinks`` chèn, cần giữ để câu còn khớp
    thân bài khi tô (SL-T145-1). Câu chỉ được có đúng ký tự đó, đúng chỗ hàm đó chèn: ký tự vô hình
    khác, ký tự rộng 0 ở chỗ khác, hay địa chỉ web chưa ngắt (có thể thành link bấm được khi hiện)
    đều bị từ chối."""

    section: int = Field(strict=True, ge=0, le=999)
    sentence: str = Field(min_length=1, max_length=MAX_GAP_SENTENCE_CHARS)
    need: str = Field(min_length=1, max_length=MAX_GAP_NEED_CHARS)

    @field_validator("sentence")
    @classmethod
    def _line_as_in_body(cls, value: str) -> str:
        plain = _plain_line(unbreak_autolinks(value))
        if break_autolinks(plain) != value:
            raise ValueError("link, email trong câu phải ngắt đúng như trong thân bài")
        return value

    @field_validator("need")
    @classmethod
    def _one_plain_line(cls, value: str) -> str:
        return _plain_line(value)

    @field_validator("need")
    @classmethod
    def _no_contact(cls, value: str) -> str:
        phones, emails = plan_model.personal_info(value)
        if phones or emails or has_link(value):
            raise ValueError("không được có link, email hay số điện thoại")
        return value


class AutoState(_Strict):
    """Lượt chạy tự động của nháp này (khuôn 4; thiết kế T-141 1.8). Bài soạn tay: ``None``.

    - ``origin``: ``"keyword"`` (soạn theo từ khóa) hay ``"plan"`` (từ dòng kế hoạch);
    - ``done``: các bước đã xong, tên trong ``AUTO_STEPS``, không trùng;
    - ``stop``: mã lý do dừng trong ``AUTO_STOPS`` (rỗng: không dừng vì lỗi). Không chữ tự do:
      trang đổi mã thành câu tiếng Việt cố định;
    - ``attempts`` (0–20): số lần thử lại; ``images_made`` (0–8): số ảnh AI đã tạo trong lượt;
    - ``notes``: mã dấu vàng trong ``AUTO_NOTES``, không trùng; ``gaps``: chỗ thiếu chất liệu thật
      (≤ 10, ``DraftGap``);
    - ``seo_write``: «Ghi SEO lên website», mặc định bật khi lượt chạy tạo nháp (LC-T141-17). Nằm ở
      đây để không đụng khối SEO (``DraftSeo``);
    - ``started_at``, ``updated_at``: có múi giờ.

    Không lưu «đang chạy»: trạng thái chạy chỉ ở sổ việc trong bộ nhớ (T-149). Mọi trường kiểm chặt;
    đọc nháp từ file mà phần này sai thì bỏ cả phần ``auto`` (nháp mở như bài soạn tay)."""

    origin: str
    done: list[str] = Field(default_factory=list, max_length=len(AUTO_STEPS))
    stop: str = ""
    attempts: int = Field(default=0, strict=True, ge=0, le=MAX_AUTO_ATTEMPTS)
    images_made: int = Field(default=0, strict=True, ge=0, le=MAX_AUTO_IMAGES)
    notes: list[str] = Field(default_factory=list, max_length=len(AUTO_NOTES))
    gaps: list[DraftGap] = Field(default_factory=list, max_length=MAX_GAPS)
    seo_write: bool = Field(default=True, strict=True)
    started_at: AwareDatetime
    updated_at: AwareDatetime

    @field_validator("origin")
    @classmethod
    def _known_origin(cls, value: str) -> str:
        if value not in AUTO_ORIGINS:
            raise ValueError("nguồn lượt chạy không có trong danh sách")
        return value

    @field_validator("done")
    @classmethod
    def _known_steps(cls, value: list[str]) -> list[str]:
        if any(step not in AUTO_STEPS for step in value) or len(set(value)) != len(value):
            raise ValueError("bước đã xong không có trong danh sách hay bị trùng")
        return value

    @field_validator("stop")
    @classmethod
    def _known_stop(cls, value: str) -> str:
        if value and value not in AUTO_STOPS:
            raise ValueError("mã dừng không có trong danh sách")
        return value

    @field_validator("notes")
    @classmethod
    def _known_notes(cls, value: list[str]) -> list[str]:
        if any(note not in AUTO_NOTES for note in value) or len(set(value)) != len(value):
            raise ValueError("mã dấu vàng không có trong danh sách hay bị trùng")
        return value


class DraftSnapshot(_Strict):
    """Đủ để dựng lại trang Soạn bài. Chữ giữ đúng như trong session (xem «Cách giao diện dùng»
    trong ``docs/team/reports/T-016-tho-may.md``)."""

    schema_version: int = SCHEMA_VERSION
    id: str = Field(default_factory=new_draft_id)
    saved_at: AwareDatetime | None = None  # do ``DraftStore.save`` đặt, kèm múi giờ
    step: int = Field(default=0, ge=0, lt=STEP_COUNT)
    keyword: str = ""
    material: dict[str, str] = Field(default_factory=dict, max_length=20)
    research: Research | None = None
    research_keyword: str = ""
    outline_title: str = ""  # như ô sửa: chưa escape (current_outline escape lại)
    outline: list[OutlineItem] = Field(default_factory=list)  # heading chưa escape, như ô sửa
    article_title: str = ""
    parts: list[DraftPart] = Field(default_factory=list)
    review: Review | None = None
    auto_fixed: int = Field(default=0, ge=0)
    ignored_flags: list[str] = Field(default_factory=list)
    seo: DraftSeo = Field(default_factory=DraftSeo)  # bước SEO (T-041); nháp cũ: trống
    plan: DraftPlanRef | None = None  # dòng kế hoạch đã mở bài này (T-100); nháp cũ: không có
    # Lượt chạy tự động (T-145, khuôn 4); bài soạn tay: không có, không ghi vào JSON.
    auto: AutoState | None = Field(default=None, exclude_if=lambda value: value is None)
    _dropped_images: int = PrivateAttr(default=0)

    @model_validator(mode="before")
    @classmethod
    def _no_images_before_v2(cls, data: object, info: ValidationInfo) -> object:
        """Khuôn cũ chưa có ảnh đã chọn: dữ liệu ảnh nằm trong nháp khuôn cũ là sửa tay, bỏ đi
        (đọc từ file thì đếm vào ``dropped_images``; ``null`` là "chưa chọn ảnh", không mất ảnh
        nào nên không đếm, SL-T055-3). Phần chữ giữ nguyên."""
        if not isinstance(data, dict):
            return data
        parts = data.get("parts")
        version = data.get("schema_version", SCHEMA_VERSION)
        # Chỉ khuôn 1 chưa có ảnh: khuôn 2 trở lên giữ ảnh (T-100 nâng lên khuôn 3). Số khuôn lạ
        # thì bỏ ảnh như trước, rồi ``_known_version`` từ chối cả nháp.
        known_with_images = type(version) is int and version not in _NO_IMAGE_VERSIONS
        if (known_with_images and version <= SCHEMA_VERSION) or not isinstance(parts, list):
            return data
        dropped = (info.context or {}).get(_DROPPED_IMAGES)
        kept = []
        for part in parts:
            if isinstance(part, dict) and "chosen_image" in part:
                if part["chosen_image"] is not None and isinstance(dropped, list):
                    dropped.append("chosen_image")
                part = {key: value for key, value in part.items() if key != "chosen_image"}
            kept.append(part)
        return {**data, "parts": kept}

    @field_validator("schema_version")
    @classmethod
    def _known_version(cls, value: int) -> int:
        if value != SCHEMA_VERSION and value not in _OLD_SCHEMA_VERSIONS:
            raise ValueError(f"phiên bản khuôn {value} không được hỗ trợ")
        return SCHEMA_VERSION  # nháp khuôn cũ được nâng lên khuôn hiện tại khi mở

    @property
    def dropped_images(self) -> int:
        """Số ảnh đã chọn bị bỏ khi mở nháp vì dữ liệu ảnh hỏng (phần chữ của bài vẫn giữ)."""
        return self._dropped_images

    @field_validator("id")
    @classmethod
    def _valid_id(cls, value: str) -> str:
        if not _ID_PATTERN.fullmatch(value):
            raise ValueError("mã nháp phải là 32 ký tự hex")
        return value

    @field_validator("ignored_flags", mode="before")
    @classmethod
    def _flags_from_set(cls, value: object) -> object:
        # session giữ ``ignored_flags`` dạng set; lưu thành danh sách có thứ tự cố định.
        if isinstance(value, set | frozenset):
            return sorted(value)
        return value

    @field_validator("seo", mode="wrap")
    @classmethod
    def _drop_broken_seo(
        cls, value: object, handler: ValidatorFunctionWrapHandler, info: ValidationInfo
    ) -> DraftSeo:
        """Đọc nháp từ file: phần SEO sai khuôn (sửa tay, hỏng) thì bỏ cả phần SEO, chữ và ảnh của
        bài giữ nguyên; người dùng chọn lại ở bước SEO. Tạo trong code: sai khuôn là lỗi, báo
        ngay."""
        try:
            return handler(value)
        except ValidationError:
            if not _from_file(info):
                raise
            return DraftSeo()

    @field_validator("plan", mode="wrap")
    @classmethod
    def _drop_broken_plan(
        cls, value: object, handler: ValidatorFunctionWrapHandler, info: ValidationInfo
    ) -> DraftPlanRef | None:
        """Đọc nháp từ file: phần kế hoạch sai khuôn (sửa tay, hỏng) thì bỏ (nháp như không gắn
        với dòng kế hoạch nào), chữ và ảnh của bài giữ nguyên. Tạo trong code: sai là lỗi."""
        try:
            return handler(value)
        except ValidationError:
            if not _from_file(info):
                raise
            return None

    @field_validator("auto", mode="wrap")
    @classmethod
    def _drop_broken_auto(
        cls, value: object, handler: ValidatorFunctionWrapHandler, info: ValidationInfo
    ) -> AutoState | None:
        """Đọc nháp từ file: phần lượt chạy tự động sai khuôn (sửa tay, hỏng) thì bỏ cả phần đó,
        nháp mở như bài soạn tay («Ghi SEO» về mặc định tắt); chữ, ảnh, SEO, kế hoạch của bài giữ
        nguyên. Tạo trong code: sai là lỗi, báo ngay."""
        try:
            return handler(value)
        except ValidationError:
            if not _from_file(info):
                raise
            return None

    @property
    def title(self) -> str:
        """Tên hiển thị trong danh sách: tiêu đề bài, rồi tiêu đề dàn ý, rồi từ khóa."""
        for candidate in (self.article_title, self.outline_title, self.keyword):
            if candidate.strip():
                return candidate.strip()
        return "Bài chưa đặt tên"


class DraftSummary(_Strict):
    """Một dòng trong danh sách nháp."""

    id: str
    title: str
    keyword: str
    saved_at: AwareDatetime


@dataclass(frozen=True)
class DraftList:
    drafts: list[DraftSummary]
    skipped: int = 0  # số dòng hỏng đã bỏ qua


class SendState(_Strict):
    """Trạng thái «Gửi nháp» của một nháp (T-086). Ghi trước khi gửi và ngay khi có kết quả.

    - ``pending``: đang gửi, hoặc lần gửi gần nhất không rõ kết quả (bị ngắt giữa chừng, lỗi đúng
      lúc tạo nháp): bài nháp, ảnh có thể đã có trên website.
    - ``post_id``: mã bài nháp gần nhất app đã tạo trên website cho nháp này.

    Đọc từ file là dữ liệu chưa tin cậy: khuôn chặt (đúng kiểu, không đổi ``"1"``/``true`` thành
    số), giờ phải có múi giờ, không có trường chữ nào để hiện ra giao diện.
    """

    pending: bool = Field(default=False, strict=True)
    post_id: int | None = Field(default=None, ge=1, lt=2**63, strict=True)
    updated_at: AwareDatetime
    # T-100 (thiết kế T-094 mục 3.2 bước 6): hình thức gửi, giờ hẹn, đã chuyển trạng thái trên
    # website chưa, lệnh chuyển lỗi giữa chừng (có thể đã chuyển). Dòng cũ không có: gửi nháp.
    mode: Literal["draft", "future", "publish"] = "draft"
    scheduled_for: AwareDatetime | None = None
    released: bool = Field(default=False, strict=True)
    release_unknown: bool = Field(default=False, strict=True)

    @model_validator(mode="after")
    def _consistent(self) -> SendState:
        if self.mode == "draft" and (self.released or self.release_unknown):
            raise ValueError("gửi nháp thì không chuyển trạng thái")
        if (self.mode == "future") != (self.scheduled_for is not None):
            raise ValueError("chỉ hẹn giờ mới có giờ hẹn, và phải có giờ hẹn")
        if self.released and self.release_unknown:
            raise ValueError("đã chuyển và không rõ kết quả không cùng lúc")
        if (self.released or self.release_unknown) and self.post_id is None:
            raise ValueError("chuyển trạng thái thì phải có mã bài")
        return self

    @classmethod
    def now(
        cls,
        *,
        pending: bool,
        post_id: int | None,
        timezone: str = DEFAULT_TIMEZONE,
        mode: Literal["draft", "future", "publish"] = "draft",
        scheduled_for: datetime | None = None,
        released: bool = False,
        release_unknown: bool = False,
    ) -> SendState:
        return cls(
            pending=pending,
            post_id=post_id,
            updated_at=datetime.now(ZoneInfo(timezone)),
            mode=mode,
            scheduled_for=scheduled_for,
            released=released,
            release_unknown=release_unknown,
        )


def _same_instant(stored: object, expected: datetime) -> bool:
    """Giờ lưu ghi trong kho (cột ``saved_at``, chữ ISO có múi giờ) có đúng là ``expected`` không,
    so theo thời điểm (khác múi giờ cùng thời điểm vẫn là một). Chữ hỏng, thiếu múi giờ: không
    khớp."""
    if not isinstance(stored, str):
        return False
    try:
        moment = datetime.fromisoformat(stored)
    except ValueError:
        return False
    return moment.utcoffset() is not None and moment == expected


@dataclass
class DraftStore:
    """Kho nháp trong một file SQLite. Mỗi thao tác mở và đóng kết nối riêng (an toàn khi
    Streamlit chạy nhiều luồng)."""

    # Tra lúc tạo kho (không lúc import), để test trỏ được ``DEFAULT_DRAFTS_FILE`` sang thư mục
    # tạm và ``DraftStore()`` không bao giờ đụng ``data/`` thật trong test (Soi Lỗi R8-4).
    path: Path = field(default_factory=lambda: DEFAULT_DRAFTS_FILE)
    timezone: str = DEFAULT_TIMEZONE
    max_drafts: int = MAX_DRAFTS
    max_bytes: int = MAX_DRAFT_BYTES
    max_orphan_send_states: int = MAX_ORPHAN_SEND_STATES
    recovered_from: Path | None = field(default=None, init=False)
    """Nếu file cũ hỏng và đã được đổi tên sang một bên: đường dẫn bản hỏng (để báo người dùng)."""
    _ready: bool = field(default=False, init=False, repr=False)

    # ------------------------------------------------------------ thao tác

    def save(
        self,
        snapshot: DraftSnapshot,
        *,
        must_exist: bool = False,
        expected_saved_at: datetime | None = None,
    ) -> DraftSnapshot:
        """Tạo mới hoặc ghi đè nháp cùng mã. Trả về bản đã đặt ``saved_at``.

        ``must_exist`` (so rồi đặt, T-092): chỉ ghi đè nháp **còn** trong kho. Kiểm và ghi trong
        một giao dịch giữ khóa ghi từ đầu (``BEGIN IMMEDIATE``, như ``save_send_state``): nháp đã
        bị xóa (tab khác bấm «Xóa hẳn», kho đầy bỏ bớt, file nháp bị xóa) thì không ghi gì, báo
        ``DraftGoneError``. Tự lưu của tab còn mở bài đó dùng cách này: ``delete`` xóa cả trạng
        thái gửi, nên lặng lẽ tạo lại nháp là mất khóa gửi trùng.

        ``expected_saved_at`` (so giờ lưu, T-145, LC-T141-11): giờ lưu của bản ta đang có (lần mở
        hay lần lưu trước, có múi giờ). Chỉ ghi khi nháp trong kho vẫn mang đúng giờ lưu đó, so
        **trong cùng giao dịch** ``BEGIN IMMEDIATE`` với ``must_exist``. Lệch (tab khác, lượt
        chạy khác vừa lưu): không ghi gì, ``DraftConflictError``, không thử lại. Nháp không còn:
        ``DraftGoneError``. Lượt chạy tự động và tự lưu của trang dùng cách này."""
        if expected_saved_at is not None and (
            not isinstance(expected_saved_at, datetime) or expected_saved_at.utcoffset() is None
        ):
            raise DraftError(_MSG_EXPECTED_TIME)
        saved = snapshot.model_copy(update={"saved_at": datetime.now(ZoneInfo(self.timezone))})
        # Kiểm khuôn lại toàn bộ: model_copy không kiểm, và giao diện có thể đã sửa trường.
        try:
            saved = DraftSnapshot.model_validate(saved.model_dump())
        except ValidationError as exc:
            raise DraftError(f"Không lưu được nháp: dữ liệu sai khuôn ({_short(exc)}).") from None
        try:
            data = saved.model_dump_json()
            size = len(data.encode("utf-8"))
        except (PydanticSerializationError, UnicodeError):
            # Ví dụ ký tự surrogate lẻ: không ghi được ra UTF-8 (Soi Lỗi R8-5).
            raise DraftError(
                "Không lưu được nháp: trong bài có ký tự lạ không lưu được. "
                "Thử xóa ký tự vừa dán vào."
            ) from None
        if size > self.max_bytes:
            limit_mb = self.max_bytes // (1024 * 1024)
            raise DraftError(
                f"Không lưu được nháp: bài quá lớn (giới hạn {limit_mb} MB). "
                "Thử xóa bớt các phiên bản cũ."
            )
        assert saved.saved_at is not None
        with self._connect() as conn:
            if must_exist or expected_saved_at is not None:
                # Lần xóa, lần lưu ở tab khác phải đợi giao dịch này xong: so và ghi liền một khối.
                conn.execute("BEGIN IMMEDIATE")
                if expected_saved_at is None:  # chỉ «nháp còn»: đúng câu kiểm của T-092
                    found = conn.execute(
                        "SELECT 1 FROM drafts WHERE id = ?", (saved.id,)
                    ).fetchone()
                else:
                    found = conn.execute(
                        "SELECT saved_at FROM drafts WHERE id = ?", (saved.id,)
                    ).fetchone()
                if found is None:
                    raise DraftGoneError(_MSG_DRAFT_GONE)
                if expected_saved_at is not None and not _same_instant(found[0], expected_saved_at):
                    raise DraftConflictError(_MSG_DRAFT_CONFLICT)
            conn.execute(
                "INSERT OR REPLACE INTO drafts (id, title, keyword, saved_at, saved_ts, data) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (
                    saved.id,
                    saved.title,
                    saved.keyword,
                    saved.saved_at.isoformat(),
                    saved.saved_at.timestamp(),
                    data,
                ),
            )
            # Giữ nháp vừa lưu cộng (max - 1) nháp mới nhất khác. Không dựa vào giờ máy để giữ
            # nháp vừa lưu: đồng hồ bị chỉnh lùi thì nó lại là nháp "cũ nhất" (Soi Lỗi R8-6).
            # Trạng thái gửi của các nháp bị bỏ đi giữ lại thành dòng mồ côi (T-130, như delete).
            conn.execute(
                "DELETE FROM drafts WHERE id != ? AND id NOT IN "
                "(SELECT id FROM drafts WHERE id != ? "
                "ORDER BY saved_ts DESC, rowid DESC LIMIT ?)",
                (saved.id, saved.id, max(0, self.max_drafts - 1)),
            )
            _trim_orphan_send_states(conn, self.max_orphan_send_states)
        return saved

    def load(self, draft_id: str) -> DraftSnapshot:
        """Đọc một nháp. Nháp không có, quá lớn hoặc sai khuôn: ``DraftError`` dễ hiểu.

        Riêng ảnh đã chọn sai khuôn thì chỉ bỏ ảnh đó (``dropped_images`` đếm), vẫn mở được bài.
        Ảnh trong nháp chưa được kiểm trên ổ đĩa: gọi ``check_draft_images`` trước khi dùng.
        """
        _check_id(draft_id)
        with self._connect() as conn:
            row = conn.execute(
                "SELECT length(CAST(data AS BLOB)) FROM drafts WHERE id = ?", (draft_id,)
            ).fetchone()
            if row is None:
                raise DraftError("Không tìm thấy nháp này (có thể đã bị xóa).")
            if row[0] is None or row[0] > self.max_bytes:
                raise DraftError("Nháp này quá lớn hoặc bị hỏng nên không mở được.")
            (data,) = conn.execute("SELECT data FROM drafts WHERE id = ?", (draft_id,)).fetchone()
        dropped: list[str] = []
        try:
            if isinstance(data, bytes):
                data = data.decode("utf-8")
            if not isinstance(data, str):
                raise TypeError("dữ liệu không phải chữ")
            snapshot = DraftSnapshot.model_validate_json(data, context={_DROPPED_IMAGES: dropped})
        except (ValidationError, UnicodeDecodeError, TypeError) as exc:
            raise DraftError(f"Nháp này bị hỏng nên không mở được ({_short(exc)}).") from None
        if snapshot.id != draft_id:
            raise DraftError("Nháp này bị hỏng nên không mở được (mã nháp không khớp).")
        loaded = clean_loaded(snapshot)
        loaded._dropped_images = len(dropped)
        return loaded

    def list_drafts(self, limit: int = MAX_DRAFTS) -> DraftList:
        """Các nháp mới nhất trước. Dòng hỏng (kể cả ô chữ có UTF-8 hỏng: LC-T131-1 a) bị bỏ qua
        và đếm vào ``skipped``."""
        with self._connect() as conn:
            conn.keep_bad_text()
            rows = conn.execute(
                "SELECT id, title, keyword, saved_at FROM drafts "
                "ORDER BY saved_ts DESC, rowid DESC LIMIT ?",
                (max(0, int(limit)),),
            ).fetchall()
        drafts: list[DraftSummary] = []
        skipped = 0
        for row in rows:
            if any(value is _BAD_TEXT for value in row):
                skipped += 1
                continue
            draft_id, title, kw, saved_at = row
            try:
                summary = DraftSummary(id=draft_id, title=title, keyword=kw, saved_at=saved_at)
                _check_id(summary.id)
            except (ValidationError, DraftError):
                skipped += 1
                continue
            drafts.append(summary)
        return DraftList(drafts=drafts, skipped=skipped)

    def delete(self, draft_id: str) -> bool:
        """Xóa một nháp. Trả về ``False`` nếu không có nháp đó.

        Trạng thái gửi của nháp (đã gửi, đang gửi, gửi dở, dòng hỏng; nháp chưa gửi không có dòng
        nào) **giữ lại** thành dòng mồ côi (T-130): bài trên website vẫn còn, nên nháp được lưu
        lại ở bất kỳ tab nào, kể cả tab chưa từng thấy lần gửi, vẫn khóa gửi trùng (``save`` gắn
        lại đúng dòng này theo mã nháp; «Lưu lại thành nháp» so rồi đặt giữ dòng có sẵn). Dòng mồ
        côi cũ dọn theo ``max_orphan_send_states`` (``_trim_orphan_send_states``)."""
        _check_id(draft_id)
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM drafts WHERE id = ?", (draft_id,))
            _trim_orphan_send_states(conn, self.max_orphan_send_states)
            return cursor.rowcount > 0

    def load_send_state(self, draft_id: str) -> SendState | None:
        """Trạng thái gửi của nháp (T-086); ``None``: chưa gửi lần nào, kể cả nháp cũ.

        Dòng quá lớn, sai khuôn (sửa tay, hỏng): ``DraftError``. Giao diện coi như chưa rõ kết quả
        lần gửi trước (khóa nút gửi, nhắc kiểm trang quản trị), không đoán.
        """
        _check_id(draft_id)
        with self._connect() as conn:
            return _read_send_state(conn, draft_id)

    def send_state_if_exists(self, draft_id: str) -> tuple[SendState | None, bool] | None:
        """Nháp còn trong kho thì trạng thái gửi của nó, dạng ``(trạng thái, hỏng)`` như
        ``expected`` của ``save_send_state`` (``hỏng``: dòng không đọc được); ``None`` khi nháp
        không còn (T-092), kể cả khi trạng thái gửi của nó còn (dòng mồ côi, T-130). Kiểm nháp và
        đọc trạng thái trong **một** giao dịch đọc: lần xóa hay lần ghi ở tab khác không chen được
        vào giữa, nên «nháp còn» luôn đi cùng đúng trạng thái gửi của lúc đó."""
        _check_id(draft_id)
        with self._connect() as conn:
            conn.execute("BEGIN")  # giữ khóa đọc tới hết các lần đọc dưới
            if conn.execute("SELECT 1 FROM drafts WHERE id = ?", (draft_id,)).fetchone() is None:
                return None
            try:
                return _read_send_state(conn, draft_id), False
            except DraftError:
                return None, True

    def save_send_state(
        self,
        draft_id: str,
        state: SendState | None,
        *,
        expected: tuple[SendState | None, bool] | None = None,
    ) -> bool:
        """Ghi trạng thái gửi của nháp; ``None`` thì xóa (T-086). Không đụng nội dung, giờ lưu của
        nháp; lần tự lưu nháp (``save``) cũng không đụng trạng thái này. Trả ``True`` khi đã ghi.

        ``expected`` (so rồi đặt, T-089, SL-T086-1): ``(trạng thái, hỏng)`` người dùng thấy lúc bấm
        gửi, như ``load_send_state`` trả (``hỏng``: dòng không đọc được). Đọc và ghi trong **một**
        giao dịch giữ khóa ghi từ đầu (``BEGIN IMMEDIATE``): trạng thái trong nháp đã khác (tab khác
        vừa ghi «đang gửi», «đã gửi») thì không ghi gì, trả ``False``. Mọi tab trên một máy đi qua
        cùng file nên hai tab không cùng qua được bước này."""
        _check_id(draft_id)
        data = None if state is None else state.model_dump_json()
        with self._connect() as conn:
            if expected is not None:
                conn.execute("BEGIN IMMEDIATE")  # lần ghi khác phải đợi tới khi giao dịch này xong
                try:
                    current, broken = _read_send_state(conn, draft_id), False
                except DraftError:
                    current, broken = None, True
                seen, seen_broken = expected
                if broken != seen_broken or (not broken and current != seen):
                    return False
            if data is None:
                conn.execute("DELETE FROM send_states WHERE id = ?", (draft_id,))
            else:
                conn.execute(
                    "INSERT OR REPLACE INTO send_states (id, data) VALUES (?, ?)",
                    (draft_id, data),
                )
        return True

    # ------------------------------------------------------------ kế hoạch (T-100)

    def find_plan_draft(self, key: str, sheet_hash: str) -> str | None:
        """Mã nháp mới nhất gắn với dòng kế hoạch ``key`` của Sheet ``sheet_hash`` (thiết kế 1.6:
        đã có nháp cho mã bài này thì mở nháp đó, không tạo nháp thứ hai); không có: ``None``.

        Lọc nhanh theo chữ JSON (dấu ngoặc kép trong chữ của bài luôn được JSON ghi thoát, nên chỉ
        khớp khóa thật), rồi **mở lại** từng nháp tìm được để xác nhận: nháp hỏng, phần kế hoạch sai
        khuôn thì bỏ qua."""
        key, sheet_hash = _plan_key(key), _sheet_hash(sheet_hash)
        with self._connect() as conn:
            conn.keep_bad_text()  # mã nháp hỏng mã chữ: ``load`` từ chối, bỏ qua (LC-T131-1 a)
            rows = conn.execute(
                "SELECT id FROM drafts WHERE instr(data, ?) > 0 AND instr(data, ?) > 0 "
                "ORDER BY saved_ts DESC, rowid DESC LIMIT 5",
                (f'"key":"{key}"', f'"sheet_hash":"{sheet_hash}"'),
            ).fetchall()
        for (draft_id,) in rows:
            try:
                snapshot = self.load(draft_id)
            except DraftError:
                continue
            if snapshot.plan and (snapshot.plan.key, snapshot.plan.sheet_hash) == (key, sheet_hash):
                return draft_id
        return None

    def load_plan_write(self, draft_id: str) -> PlanStatusWrite | None:
        """Việc ghi Google Sheet còn nợ của nháp; ``None``: không có. Dòng hỏng: ``DraftError``."""
        _check_id(draft_id)
        with self._connect() as conn:
            return _read_plan_write(conn, draft_id)

    def save_plan_write(
        self,
        draft_id: str,
        write: PlanStatusWrite | None,
        *,
        expected: PlanStatusWrite | None | object = _UNSET,
    ) -> bool:
        """Ghi việc ghi Sheet còn nợ của nháp (thay việc cũ); ``None`` thì bỏ. Trả ``True`` khi đã
        ghi. ``expected``: so rồi đặt trong một giao dịch giữ khóa ghi (như ``save_send_state``):
        việc trong kho đã khác (tab khác vừa ghi việc mới, dòng hỏng) thì không đụng, trả
        ``False``. Giữ tối đa ``MAX_PLAN_WRITES`` việc mới nhất."""
        _check_id(draft_id)
        data = None if write is None else write.model_dump_json()
        with self._connect() as conn:
            if expected is not _UNSET:
                conn.execute("BEGIN IMMEDIATE")  # lần ghi khác phải đợi tới khi giao dịch này xong
                try:
                    current = _read_plan_write(conn, draft_id)
                except DraftError:
                    return False
                if current != expected:
                    return False
            if data is None:
                conn.execute("DELETE FROM plan_writes WHERE id = ?", (draft_id,))
                return True
            stamp = datetime.now(ZoneInfo(self.timezone)).timestamp()
            conn.execute(
                "INSERT OR REPLACE INTO plan_writes (id, data, saved_ts) VALUES (?, ?, ?)",
                (draft_id, data, stamp),
            )
            conn.execute(
                "DELETE FROM plan_writes WHERE id != ? AND id NOT IN "
                "(SELECT id FROM plan_writes WHERE id != ? ORDER BY saved_ts DESC, rowid DESC "
                "LIMIT ?)",
                (draft_id, draft_id, MAX_PLAN_WRITES - 1),
            )
        return True

    def list_plan_writes(self) -> list[tuple[str, PlanStatusWrite]]:
        """Mọi việc ghi Sheet còn nợ (cũ nhất trước). Dòng hỏng (sửa tay) bị bỏ qua."""
        with self._connect() as conn:
            conn.keep_bad_text()  # mã hỏng mã chữ: không phải chữ, bỏ qua (LC-T131-1 a)
            ids = conn.execute(
                "SELECT id FROM plan_writes ORDER BY saved_ts, rowid LIMIT ?",
                (MAX_PLAN_WRITES,),
            ).fetchall()
            found: list[tuple[str, PlanStatusWrite]] = []
            for (draft_id,) in ids:
                if not isinstance(draft_id, str) or not _ID_PATTERN.fullmatch(draft_id):
                    continue
                try:
                    write = _read_plan_write(conn, draft_id)
                except DraftError:
                    continue
                if write is not None:
                    found.append((draft_id, write))
        return found

    # ------------------------------------------------------------ nội bộ

    @contextmanager
    def _connect(self) -> Iterator[_Checked]:
        """Một thao tác: một kết nối, một giao dịch, cấu trúc file kiểm **trong** giao dịch đó trước
        câu đầu tiên của thao tác (``_Checked``; T-131, LC-T129-1). Xong thì ``COMMIT``, lỗi thì
        ``ROLLBACK``. Cấu trúc lạ, file hỏng, quá số bước, giá trị quá dài: ``DraftError``, và lần
        mở sau kiểm lại file từ đầu (``_prepare``: file lạ thì đổi tên sang một bên)."""
        self._prepare()
        try:
            with closing(
                sqlite3.connect(self.path, timeout=_SQLITE_TIMEOUT, isolation_level=None)
            ) as conn:
                _guard(conn)
                try:
                    yield _Checked(conn)
                except BaseException:
                    if conn.in_transaction:
                        conn.execute("ROLLBACK")
                    raise
                if conn.in_transaction:
                    conn.execute("COMMIT")
        except _ForeignFile:
            self._ready = False  # file bị thay khi app đang chạy: lần sau kiểm lại, đổi tên file lạ
            raise DraftError(_MSG_BROKEN) from None
        except sqlite3.DatabaseError as exc:
            if not _is_busy(exc):
                # Hỏng, quá số bước, giá trị quá dài…: lần sau kiểm lại file. Bận chỉ là tab khác.
                self._ready = False
            raise DraftError(_db_message(exc, self.path)) from None
        except OSError as exc:
            raise DraftError(f"Không đọc/ghi được file nháp ({exc.strerror or exc}).") from None

    def _prepare(self) -> None:
        """Mỗi lần mở (T-131, mẫu kho thẻ ảnh, ``search_cache``):

        - ``data/`` (hay thư mục chứa file) là liên kết thì báo ``MSG_DATA_DIR_LINK``, không tạo,
          không mở, không đổi tên gì (SL-T117-1): file ở đó nằm ngoài thư mục phần mềm.
        - Tên file nhật ký (``-journal``, ``-wal``, ``-shm``) là liên kết thì gỡ chính liên kết; chỗ
          đặt file là liên kết (symlink, junction, hard link) thì **đổi tên** chính liên kết sang
          một bên (không xóa: kho giữ nháp và khóa gửi trùng của người dùng; file nó trỏ tới không
          bị đụng). Cả hai **trước mọi lần SQLite mở file** (SL-T131-1, F1).

        Lần đầu, hoặc khi file bị xóa, bị thay khi app đang chạy: tạo thư mục; file hỏng, lạ thì
        đổi tên sang một bên (cùng file nhật ký) rồi tạo file mới; tạo bảng còn thiếu. File bận,
        không mở được (``_KEEP_FILE_CODES``) thì báo lỗi, **không** đổi tên: nháp và trạng thái gửi
        trong đó còn nguyên (trước T-131, file bận lúc kiểm bị coi là hỏng)."""
        try:
            if dir_has_link(self.path.parent, PROJECT_ROOT):
                self._ready = False
                raise DraftError(MSG_DATA_DIR_LINK)
            for journal in _journal_paths(self.path):
                if _is_link(journal):
                    _remove_link(journal)
                    self._ready = False
            if _is_link(self.path):
                self.recovered_from = self._move_aside()
                self._ready = False
            if not self.path.is_file():
                # File hoặc cả thư mục data/ bị xóa khi app đang chạy: tạo lại (Soi Lỗi R8-1).
                self._ready = False
            if self._ready:
                return
            self.path.parent.mkdir(parents=True, exist_ok=True)
            if self.path.exists():
                if not self.path.is_file():
                    raise DraftError(_MSG_NOT_A_FILE)
                if not _is_healthy(self.path):
                    self.recovered_from = self._move_aside()
            if not _create_tables(self.path):
                raise DraftError(_MSG_BROKEN)  # file bị thay ngay sau lần kiểm: lần sau kiểm lại
        except sqlite3.DatabaseError as exc:
            raise DraftError(_db_message(exc, self.path)) from None
        except OSError as exc:
            raise DraftError(f"Không tạo được file nháp ({exc.strerror or exc}).") from None
        self._ready = True

    def _move_aside(self) -> Path:
        """Đổi tên file hỏng, lạ hay chỗ đặt file là liên kết (và file nhật ký đi kèm) sang một bên
        để giữ lại. File nhật ký của file cũ mà để lại thì SQLite «khôi phục» nó vào file mới."""
        stamp = datetime.now(ZoneInfo(self.timezone)).strftime("%Y%m%d-%H%M%S")
        target = self.path.with_name(f"{self.path.stem}.hong-{stamp}{self.path.suffix}")
        n = 1
        while target.exists() or target.is_symlink():
            n += 1
            target = self.path.with_name(f"{self.path.stem}.hong-{stamp}-{n}{self.path.suffix}")
        self.path.replace(target)  # đổi tên chính liên kết, không đi theo nó
        for journal, moved in zip(_journal_paths(self.path), _journal_paths(target), strict=True):
            with suppress(FileNotFoundError):
                journal.replace(moved)
        return target


def moved_aside_names(path: Path | None = None) -> tuple[str, ...]:
    """Tên các file nháp app đã cất sang một bên (T-137, SL-T136-1), mới nhất trước: dấu «đã gửi»
    của các bài gửi trước lúc cất nằm trong các file đó, kho hiện tại không còn biết. Dấu hiệu theo
    **tên** trong thư mục chứa file nháp ``path`` (mặc định ``DEFAULT_DRAFTS_FILE``, tra lúc gọi)
    nên còn sau khi tắt mở lại app, hết khi người dùng dời hay xóa file đã cất.

    Chỉ nhận đúng khuôn tên ``_move_aside`` đặt: ``<tên>.hong-YYYYmmdd-HHMMSS<đuôi>``, có thể thêm
    ``-N`` (N từ 2 tới 9999), chữ số ASCII, ngày giờ có thật; file nhật ký đi kèm, tên gần giống
    không tính. Chỉ liệt kê tên: không mở, không đọc file nào (hướng B.2 của T-136). Thư mục là liên
    kết (``dir_has_link``, như mọi kho: nằm ngoài thư mục phần mềm), chưa có hay không đọc được:
    rỗng."""
    path = DEFAULT_DRAFTS_FILE if path is None else path
    pattern = re.compile(re.escape(path.stem) + _MOVED_TAIL + re.escape(path.suffix))
    found: list[tuple[datetime, int, str]] = []
    try:
        if dir_has_link(path.parent, PROJECT_ROOT):
            return ()
        names = [entry.name for entry in path.parent.iterdir()]
    except OSError:
        return ()
    for name in names:
        match = pattern.fullmatch(name)
        if match is None:
            continue
        try:
            stamp = datetime.strptime(match[1], _MOVED_STAMP)
        except ValueError:
            continue  # ngày giờ không có thật: không phải tên app đặt
        found.append((stamp, int(match[2] or 1), name))
    return tuple(name for _stamp, _n, name in sorted(found, reverse=True))


def _trim_orphan_send_states(conn: sqlite3.Connection, keep: int) -> None:
    """Dọn dòng trạng thái gửi mồ côi cũ (T-130), trong giao dịch đang mở. Chỉ xét dòng **không**
    có nháp đi kèm, nên không bao giờ đụng trạng thái gửi của nháp còn trong kho; giữ ``keep``
    dòng mồ côi ghi gần nhất (``rowid`` lớn nhất: mỗi lần ghi trạng thái gửi là một dòng mới,
    ``INSERT OR REPLACE``), bỏ phần còn lại. Bảng nháp có dòng mã ``NULL`` (sửa tay) thì
    ``NOT IN`` không bao giờ đúng: không dọn gì (hướng an toàn)."""
    conn.execute(
        "DELETE FROM send_states WHERE id NOT IN (SELECT id FROM drafts) AND rowid NOT IN "
        "(SELECT rowid FROM send_states WHERE id NOT IN (SELECT id FROM drafts) "
        "ORDER BY rowid DESC LIMIT ?)",
        (max(0, keep),),
    )


def _read_send_state(conn: sqlite3.Connection, draft_id: str) -> SendState | None:
    """Trạng thái gửi của nháp, đọc trên kết nối đang mở (``load_send_state``, và lần so rồi đặt
    của ``save_send_state``). Dòng quá lớn, sai khuôn: ``DraftError`` câu cố định."""
    row = conn.execute(
        "SELECT length(CAST(data AS BLOB)) FROM send_states WHERE id = ?", (draft_id,)
    ).fetchone()
    if row is None:
        return None
    if row[0] is None or row[0] > MAX_SEND_STATE_BYTES:
        raise DraftError(_MSG_SEND_STATE_BROKEN)
    (data,) = conn.execute("SELECT data FROM send_states WHERE id = ?", (draft_id,)).fetchone()
    try:
        if isinstance(data, bytes):
            data = data.decode("utf-8")
        if not isinstance(data, str):
            raise TypeError("dữ liệu không phải chữ")
        return SendState.model_validate_json(data)
    except (ValidationError, UnicodeDecodeError, TypeError):
        raise DraftError(_MSG_SEND_STATE_BROKEN) from None


def _read_plan_write(conn: sqlite3.Connection, draft_id: str) -> PlanStatusWrite | None:
    """Việc ghi Sheet còn nợ của nháp, đọc trên kết nối đang mở. Dòng quá lớn, sai khuôn:
    ``DraftError`` câu cố định."""
    row = conn.execute(
        "SELECT length(CAST(data AS BLOB)) FROM plan_writes WHERE id = ?", (draft_id,)
    ).fetchone()
    if row is None:
        return None
    if row[0] is None or row[0] > MAX_PLAN_WRITE_BYTES:
        raise DraftError(_MSG_PLAN_WRITE_BROKEN)
    (data,) = conn.execute("SELECT data FROM plan_writes WHERE id = ?", (draft_id,)).fetchone()
    try:
        if isinstance(data, bytes):
            data = data.decode("utf-8")
        if not isinstance(data, str):
            raise TypeError("dữ liệu không phải chữ")
        return PlanStatusWrite.model_validate_json(data)
    except (ValidationError, UnicodeDecodeError, TypeError):
        raise DraftError(_MSG_PLAN_WRITE_BROKEN) from None


def clean_loaded(snapshot: DraftSnapshot) -> DraftSnapshot:
    """Lọc lại mọi chữ do AI tạo trong nháp đọc từ file, bằng đúng các hàm ``clean_*`` mà luồng
    AI dùng lúc nhận kết quả (Lá Chắn T-016-020 #1, Soi Lỗi R8-2).

    File nháp là dữ liệu chưa tin cậy; kiểm khuôn không chặn được link Markdown hay thẻ HTML.
    Các hàm lọc chạy lại không đổi gì trên chữ đã sạch, nên bản đúng giữ nguyên sau nhiều lần
    lưu/mở. Chất liệu thật là chữ người dùng gõ (không phải chữ AI) nên giữ nguyên; từ khóa chỉ
    được gộp về một dòng.

    Dạng lưu của từng trường (xem ``app/views/write.py``):
    - dàn ý ở dạng ô sửa (chưa escape): lọc như AI rồi bỏ escape, giống ``set_outline``;
    - thân bài ở dạng đã escape, có thể có chữ người dùng sửa tay: bỏ thẻ rồi escape, giống
      ``apply_flag``;
    - ảnh đã chọn: dựng lại ``DraftImage`` (chạy lại mọi kiểm tra và bộ lọc của nó); nháp ghi ảnh
      AI thì alt, chú thích có tiền tố ảnh AI (``_ai_wording``). Ảnh mà chỉ thẻ trên máy nói là
      ảnh AI thì ``check_draft_images`` mới biết, và cũng thêm tiền tố ở đó.
    """

    def outline_line(text: str) -> str:
        return unescape_link_syntax(clean_ai_line(text))

    def chosen(image: DraftImage) -> DraftImage:
        image = DraftImage.model_validate(image.model_dump())
        return _ai_wording(image) if image.source == SOURCE_AI else image

    return snapshot.model_copy(
        update={
            "research": None if snapshot.research is None else clean_research(snapshot.research),
            "review": None if snapshot.review is None else clean_review(snapshot.review),
            # Hiện trong st.warning (Markdown) ở bước Chuẩn bị: lọc như chữ một dòng (Lá Chắn #4).
            "research_keyword": clean_ai_line(snapshot.research_keyword),
            # Ô từ khóa chỉ nhận một dòng; dòng trống làm phụ đề «Từ khóa: …» (khối HTML trong
            # ui.py) thoát ra thành Markdown có link sống (Soi Lỗi R9-1). Gộp mọi khoảng trắng.
            "keyword": " ".join(snapshot.keyword.split()),
            "outline_title": outline_line(snapshot.outline_title),
            "outline": [
                OutlineItem(
                    heading=outline_line(item.heading),
                    points=[clean_ai_text(point) for point in item.points],
                    image=clean_ai_text(item.image),
                )
                for item in snapshot.outline
            ],
            "article_title": clean_ai_line(snapshot.article_title),
            "parts": [
                DraftPart(
                    heading=clean_ai_line(part.heading),
                    versions=[escape_link_syntax(strip_tags(text)) for text in part.versions],
                    current=part.current,
                    image=clean_ai_text(part.image),
                    chosen_image=None if part.chosen_image is None else chosen(part.chosen_image),
                )
                for part in snapshot.parts
            ],
        }
    )


# ---------------------------------------------------------------------- ảnh đã chọn


@dataclass(frozen=True)
class CheckedImage:
    """Ảnh đã chọn trong nháp sau khi kiểm lại trên máy này (``check_draft_images``).

    - ``image``: ảnh đã chọn dựng lại từ nháp. Ảnh AI (theo ``tags``) thì alt, chú thích luôn có
      tiền tố ảnh AI; alt phải thêm tiền tố thì không còn "đã duyệt" (SL-T055-2). Giao diện dùng
      ``image`` này (không dùng ảnh trong nháp vừa mở) để hiện, duyệt và lưu lại.
    - ``ref``: ảnh trong thư mục ảnh: ``ImageRef`` theo tên trên ổ (là ``entry.ref``); ảnh không
      dùng được thì ``ImageRef`` dựng lại từ nháp (hay tên trên ổ, nếu ``stat_image`` đã trả);
      ảnh tạo bằng AI: ``None``.
    - ``entry``: kết quả ``ImageLibrary.stat_image`` khi ảnh còn dùng được; ``None`` nếu không.
    - ``tags``: thẻ dùng cho ảnh, nguồn ảnh theo hướng an toàn (xem ``check_draft_images``).
    - ``message``: vì sao ảnh không dùng được (câu tiếng Việt của T-048, không chứa đường dẫn).
    - ``tag_error``: không đọc được thẻ sửa tay (đang dùng thẻ đọc từ tên thư mục).
    """

    image: DraftImage
    ref: ImageRef | None
    entry: ImageEntry | None
    tags: ImageTags
    message: str = ""
    tag_error: str = ""

    @property
    def is_generated(self) -> bool:
        """Ảnh tạo bằng AI: không có file trong thư mục ảnh, chỉ có prompt."""
        return self.ref is None

    @property
    def available(self) -> bool:
        """Ảnh trong thư mục ảnh còn dùng được trên máy này (ảnh tạo bằng AI: ``False``)."""
        return self.entry is not None

    @property
    def is_ai(self) -> bool:
        return self.tags.is_ai


def _name_key(name: str) -> str:
    """Khóa so một tên: không phân biệt hoa thường, cùng dạng Unicode (như ``ImageLibrary`` so tên
    đã gõ với tên trên ổ)."""
    return unicodedata.normalize("NFC", name).casefold()


class _FolderNames:
    """Đối chiếu tên các thư mục trên đường tới một ảnh với danh sách thư mục (SL-T055-1).

    Thẻ đọc từ tên thư mục phân biệt hoa thường ("CongAI" là thư mục ảnh AI nhờ tách chữ hoa,
    "congai" thì không), còn ổ Windows, Mac thì không: nháp ghi ``…/congai/…`` (sửa tay, hay thư mục
    được đổi hoa thường sau khi chọn ảnh) vẫn trỏ tới thư mục ``CongAI``. Từ T-076,
    ``ImageLibrary.stat_image`` đã trả ``ImageRef`` theo tên trên ổ, lấy từ chính thư mục cha (không
    từ ``resolve``, LC-T076-1); đây là lớp phòng thứ hai: danh sách cho tên khác nghĩa là thư mục
    vừa đổi tên giữa hai lần xem (xem ``_check_images``). Xem tên bằng ``library.list_folder`` từng
    tầng, từ thư mục gốc xuống: không đệ quy, chỉ đọc tên và ``stat``, không mở file ảnh (Drive "chỉ
    trực tuyến" không bị tải về); mỗi thư mục xem một lần cho cả nháp. Tên file không cần: tên file
    chỉ dùng để nhận ảnh AI và không tách chữ hoa (``tags_for_image``).
    """

    def __init__(self, library: ImageLibrary) -> None:
        self._library = library
        self._listings: dict[tuple[int, str], tuple[tuple[SubFolder, ...], bool] | str] = {}

    def real_ref(self, ref: ImageRef) -> ImageRef:
        """``ref`` (tên do ``stat_image`` trả) với tên thư mục theo danh sách thư mục. Danh sách nói
        ngược lại (thư mục vừa đổi tên, bị xóa, bị tráo): ``ImageFolderError``."""
        real_dir = ""
        for name in ref.parts[:-1]:
            real_dir = self._child(ref.root_index, real_dir, name)
        return ImageRef(ref.root_index, f"{real_dir}/{ref.name}") if real_dir else ref

    def _child(self, root_index: int, rel_dir: str, name: str) -> str:
        """Đường dẫn thật của thư mục con ``name`` trong ``rel_dir`` (đã là tên thật)."""
        key = (root_index, rel_dir)
        if key not in self._listings:
            try:
                listing = self._library.list_folder(root_index, rel_dir, page_size=1)
            except ImageFolderError as exc:
                self._listings[key] = str(exc)
            else:
                self._listings[key] = (listing.subfolders, listing.truncated)
        listed = self._listings[key]
        if isinstance(listed, str):
            raise ImageFolderError(listed)
        subfolders, truncated = listed
        # Trùng hẳn trước (ổ phân biệt hoa thường có thể có cả "CongAI" lẫn "congai": "congai" là
        # một thư mục khác).
        for sub in subfolders:
            if sub.name == name:
                return sub.rel_path
        if truncated:
            # Danh sách bị cắt (thư mục quá nhiều mục, quét quá giờ): không nhận tên chỉ trùng không
            # phân biệt hoa thường, có thể là thư mục khác (LC-T055-2); giữ tên ``stat_image`` đã
            # trả, là tên trên ổ, không báo "chưa kiểm được" chỉ vì thư mục cha lớn (LC-T055-3).
            return f"{rel_dir}/{name}" if rel_dir else name
        # Xem hết mà không có tên trùng hẳn: phải có đúng một tên trùng không phân biệt hoa thường.
        same = [sub for sub in subfolders if _name_key(sub.name) == _name_key(name)]
        if len(same) != 1:  # thư mục vừa đổi tên, bị xóa, bị tráo
            raise ImageFolderError(_MSG_FOLDER_NAME)
        return same[0].rel_path


def _safe_tags(image: DraftImage, current: ImageTags, *, ai_root: bool) -> ImageTags:
    """Thẻ dùng cho ảnh trong thư mục ảnh (điều kiện Lá Chắn T-052 số 3).

    Thẻ hiện tại (``resolve`` hay tên thư mục) là gốc; nháp chỉ được kéo về phía ảnh AI: nháp ghi
    AI, thẻ hiện tại nói AI hoặc cả thư mục gốc là thư mục ảnh AI thì là ảnh AI, không mang mã công
    trình, khu vực, trước/sau. Nháp không bao giờ làm ảnh AI thành ảnh thật, cũng không thêm thẻ nào
    cho ảnh thật.
    """
    try:
        current = ImageTags(
            source=current.source,
            project_code=current.project_code,
            category=current.category,
            area=current.area,
            phase=current.phase,
        )
    except TagError:
        return _ai_tags(image.category)
    if image.source == SOURCE_AI or current.is_ai or ai_root:
        return _ai_tags(current.category or image.category)
    return current


def check_draft_images(
    snapshot: DraftSnapshot,
    library: ImageLibrary,
    *,
    tag_store: ImageTagStore | None = None,
    scanned: Iterable[ImageRef | ImageEntry] = (),
    ai_roots: Collection[int] = (),
) -> dict[int, CheckedImage]:
    """Kiểm lại các ảnh đã chọn trong nháp trên máy này. Trả ``{số thứ tự phần: CheckedImage}``
    cho các phần có ảnh đã chọn.

    Nháp là dữ liệu chưa tin cậy (góp ý Lá Chắn T-046 số 11, điều kiện Lá Chắn T-048, T-052):

    - Mỗi ảnh được dựng lại (``DraftImage`` rồi ``ImageRef(...)``), rồi hỏi
      ``library.stat_image``: số thứ tự gốc không còn khai báo, file mất, đi qua liên kết, quá lớn…
      thì ``entry`` là ``None`` kèm ``message``. Không mở file ảnh (Drive "chỉ trực tuyến" không bị
      tải về). Đọc ảnh sau này cũng phải qua ``library.read_image_bytes(ref)``.
    - ``ref`` là ``ImageRef`` theo tên trên ổ do ``stat_image`` trả (T-076, LC-T055-1; tên lấy từ
      thư mục cha, kể cả trên ổ Google Drive for Desktop, LC-T076-1), không theo chữ hoa thường
      trong nháp, nên thẻ đọc từ tên thư mục thật (SL-T055-1).
    - Ảnh nháp ghi là ảnh thật còn được đối chiếu tên thư mục với danh sách thư mục (lớp phòng thứ
      hai, ``list_folder`` không đệ quy, mỗi thư mục một lần cho cả nháp). Danh sách xem hết mà cho
      tên khác tên ``stat_image`` vừa trả thì thư mục vừa đổi tên: ảnh không dùng được, kèm
      ``message``, kể cả khi ảnh ở tên mới cùng cỡ, cùng giờ sửa (bản sao; LC-T055-2, LC-T076-2).
      Các lần hỏi lại so cả định danh file (``ImageEntry.file_id``, LC-T076-3).
      Danh sách bị cắt (thư mục cha hơn 5.000 mục, quét quá giờ) mà chưa thấy tên trùng hẳn thì
      giữ tên ``stat_image`` trả (LC-T055-3).
    - ``scanned`` (**điều kiện**): ``ImageEntry``/``ImageRef`` lấy từ ``ImageLibrary.list_folder``,
      tức theo tên trên ổ. Chỉ dùng để bỏ bước đối chiếu ở trên, cho ảnh mà ``ImageRef`` do
      ``stat_image`` trả **trùng hẳn** (cùng gốc, cùng từng chữ) một ``ImageRef`` trong
      ``scanned``. ``scanned`` không bao giờ đổi ảnh được kiểm hay thẻ của ảnh. ``ImageRef`` dựng
      từ chữ trong nháp, chữ gõ tay hay kết quả quét cũ (trước khi đổi tên thư mục) không làm sai
      kết quả: khác tên trên ổ thì không trùng, ảnh vẫn được đối chiếu như khi không có
      ``scanned``.
    - Thẻ: ``tag_store.resolve_many`` (thẻ sửa tay hoặc tên thư mục), không có ``tag_store`` thì
      thẻ đọc từ tên thư mục. Nguồn ảnh theo hướng an toàn (``_safe_tags``); ``ai_roots``: số thứ
      tự các thư mục gốc mà mọi ảnh trong đó là ảnh AI (giao diện quyết, ví dụ theo tên gốc).
    - Ảnh AI: alt, chú thích trong ``CheckedImage.image`` luôn có tiền tố ảnh AI (SL-T055-2).
    - Ảnh tạo bằng AI: ``ref`` và ``entry`` là ``None``, thẻ ảnh AI với hạng mục ghi trong nháp.
    """
    if not isinstance(snapshot, DraftSnapshot):
        raise TypeError("check_draft_images cần DraftSnapshot.")
    chosen = {
        index: part.chosen_image
        for index, part in enumerate(snapshot.parts)
        if part.chosen_image is not None
    }
    checked = _check_images(
        list(chosen.values()), library, tag_store=tag_store, scanned=scanned, ai_roots=ai_roots
    )
    return dict(zip(chosen, checked, strict=True))


def check_chosen_image(
    image: DraftImage,
    library: ImageLibrary,
    *,
    tag_store: ImageTagStore | None = None,
    scanned: Iterable[ImageRef | ImageEntry] = (),
    ai_roots: Collection[int] = (),
) -> CheckedImage:
    """Như ``check_draft_images`` cho một ảnh."""
    (checked,) = _check_images(
        [image], library, tag_store=tag_store, scanned=scanned, ai_roots=ai_roots
    )
    return checked


def check_generated_images(
    snapshot: DraftSnapshot, store: object
) -> tuple[DraftSnapshot, dict[int, str]]:
    """Ảnh AI tạo trong app (``generated_sha256``) mà file trong kho ảnh AI của máy này mất, bị đổi
    hay không đọc được (``store``: ``seo_app.images.generated.AIImageStore``; T-142): chỗ đó về
    trống và báo, **không tự tạo lại** (LC-T140-20). «Về trống»: bỏ băm, công cụ tạo, số bước và
    dấu «đã duyệt» (ảnh tạo lại là ảnh khác, phải duyệt lại); giữ prompt, alt, chú thích, ảnh trước
    để người dùng bấm «Tạo lại» hay quay lại ảnh trước.

    Trả (nháp mới, ``{số thứ tự phần: câu báo của kho}``); nháp đầu vào không bị sửa."""
    from seo_app.images.generated import AIImageStoreError  # nhập muộn: chỉ khi kiểm ảnh AI

    if not isinstance(snapshot, DraftSnapshot):
        raise TypeError("check_generated_images cần DraftSnapshot.")
    messages: dict[int, str] = {}
    parts = []
    for index, part in enumerate(snapshot.parts):
        image = part.chosen_image
        if image is not None and image.generated_sha256:
            try:
                store.load(image.generated_sha256)  # type: ignore[attr-defined]
            except AIImageStoreError as exc:
                messages[index] = str(exc)
                cleared = {
                    **image.model_dump(),
                    "generated_sha256": "",
                    "generator": "",
                    "steps": None,
                    "alt_approved": False,
                }
                part = part.model_copy(update={"chosen_image": DraftImage.model_validate(cleared)})
        parts.append(part)
    if not messages:
        return snapshot, messages
    return snapshot.model_copy(update={"parts": parts}), messages


def _check_images(
    images: list[DraftImage],
    library: ImageLibrary,
    *,
    tag_store: ImageTagStore | None,
    scanned: Iterable[ImageRef | ImageEntry],
    ai_roots: Collection[int],
) -> list[CheckedImage]:
    if not isinstance(library, ImageLibrary):
        raise TypeError("Cần ImageLibrary để kiểm ảnh trong nháp.")
    scanned_refs: set[ImageRef] = set()  # chỉ so trùng hẳn (xem docstring ``check_draft_images``)
    for item in scanned:
        found = item.ref if isinstance(item, ImageEntry) else item
        if isinstance(found, ImageRef):
            scanned_refs.add(found)
    ai_root_set = frozenset(index for index in ai_roots if type(index) is int)

    rebuilt: list[DraftImage] = []
    for image in images:
        if not isinstance(image, DraftImage):
            raise TypeError("Ảnh đã chọn phải là DraftImage.")
        # Dựng lại để chạy lại mọi kiểm tra (đối tượng có thể đã bị sửa sau khi tạo).
        rebuilt.append(DraftImage.model_validate(image.model_dump()))

    folder_names = _FolderNames(library)
    located: list[tuple[DraftImage, ImageRef | None, ImageEntry | None, str]] = []
    for image in rebuilt:
        ref = image.ref
        if ref is None:
            located.append((image, None, None, ""))
            continue
        try:
            # ``entry.ref`` theo tên trên ổ (T-076): từ đây không dùng chữ hoa thường trong nháp.
            entry = library.stat_image(ref)
            ref, message = entry.ref, ""
            # Lớp phòng thứ hai (SL-T055-1). Chỉ cần khi ảnh có thể ra ảnh thật (nháp ghi AI hay gốc
            # AI thì đã là ảnh AI) và chưa có trong kết quả quét.
            if (
                image.source == SOURCE_REAL
                and ref.root_index not in ai_root_set
                and ref not in scanned_refs
            ):
                real = folder_names.real_ref(ref)
                if real != ref:
                    # Danh sách thư mục cho tên khác tên ``stat_image`` vừa trả. ``ImageLibrary``
                    # lấy tên từ chính thư mục cha (LC-T076-1) nên đây là thư mục vừa đổi tên giữa
                    # hai lần xem: hỏi lại tên cũ thì ổ trả tên khác, ảnh không dùng được, không
                    # nhận ảnh ở tên mới dù cùng cỡ, cùng giờ sửa (bản sao, LC-T076-2 = SL-T076-1).
                    # Chỉ dùng tên của danh sách khi hỏi lại tên cũ vẫn ra đúng kết quả cũ (thư
                    # viện không cho biết tên trên ổ) và ảnh ở tên mới là **cùng một file**: cùng
                    # cỡ, cùng giờ sửa, cùng định danh trên ổ (``file_id``) với lần hỏi đầu; dùng
                    # số liệu mới (LC-T055-2). So định danh giữa các lần hỏi: thư mục đổi tên đi
                    # rồi đổi lại, hay danh sách nhớ từ ảnh trước của nháp, không làm bản sao ở
                    # tên khác thành ảnh đã chọn (LC-T076-3 = SL-T076-2). Ổ không cho biết định
                    # danh (``file_id`` là ``None`` cả hai lần) thì chỉ so được cỡ, giờ sửa.
                    first = library.stat_image(ref)
                    if first != entry or first.file_id != entry.file_id:
                        raise ImageFolderError(_MSG_FOLDER_NAME)
                    again = library.stat_image(real)
                    same = (again.size, again.modified, again.file_id) == (
                        entry.size,
                        entry.modified,
                        entry.file_id,
                    )
                    if again.ref != real or not same:
                        raise ImageFolderError(_MSG_FOLDER_NAME)
                    ref, entry = again.ref, again
        except ImageFolderError as exc:
            entry, message = None, str(exc)
        located.append((image, ref, entry, message))

    refs = [ref for _image, ref, _entry, _message in located if ref is not None]
    current: dict[ImageRef, tuple[ImageTags, str]] = {}
    if tag_store is not None and refs:
        for ref, resolved in tag_store.resolve_many(refs).items():
            current[ref] = (resolved.tags, resolved.error)
    for ref in refs:
        if ref not in current:
            current[ref] = (tags_for_image(ref).tags, "")

    results: list[CheckedImage] = []
    for image, ref, entry, message in located:
        if ref is None:
            results.append(
                CheckedImage(
                    image=_ai_wording(image), ref=None, entry=None, tags=_ai_tags(image.category)
                )
            )
            continue
        tags, tag_error = current[ref]
        tags = _safe_tags(image, tags, ai_root=ref.root_index in ai_root_set)
        results.append(
            CheckedImage(
                image=_ai_wording(image) if tags.is_ai else image,
                ref=ref,
                entry=entry,
                tags=tags,
                message=message,
                tag_error=tag_error,
            )
        )
    return results


# ------------------------------------------------------------ kiểm file nháp (T-131)


class _ForeignFile(Exception):
    """Cấu trúc file khác app tạo, phát hiện trong giao dịch của thao tác (nội bộ). Không phải
    ``DraftError``, để thao tác nào bắt ``DraftError`` cũng không nuốt mất: ``_connect`` đổi thành
    ``DraftError(_MSG_BROKEN)`` và cho lần mở sau kiểm lại file."""


class _Checked:
    """Kết nối của một thao tác trên kho nháp: mọi câu SQL chạy trong **một** giao dịch, và cấu trúc
    file (``_app_tables``) được kiểm **trong chính giao dịch đó**, trước câu đầu tiên của thao tác
    (T-131, LC-T129-1; như kho thẻ ảnh LC-T070-2). Nhờ vậy chỉ câu SQL của app chạy trên file, kể
    cả khi file bị thay ngay sau ``_prepare``.

    Thao tác chọn khóa như trước T-131:

    - câu đầu tiên là ``BEGIN`` hay ``BEGIN IMMEDIATE`` (thao tác tự mở giao dịch, như so rồi đặt
      giữ khóa ghi từ đầu: T-089, T-092): chạy câu đó, rồi kiểm;
    - câu đầu tiên là câu ghi: mở ``BEGIN IMMEDIATE`` (giữ khóa ghi trước cả câu kiểm, như lần ghi
      đầu của giao dịch trước đây), rồi kiểm;
    - câu đầu tiên là câu đọc: mở ``BEGIN``; câu kiểm giữ khóa đọc (ảnh chụp ở chế độ WAL) tới hết
      thao tác.

    Cấu trúc khác app tạo: ``_ForeignFile``, chưa đọc, chưa ghi gì của thao tác."""

    _WRITE_HEADS = ("INSERT", "DELETE", "UPDATE", "REPLACE")

    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn
        self._checked = False

    def execute(self, sql: str, parameters: Sequence[object] = ()) -> sqlite3.Cursor:
        if not self._checked:
            self._checked = True
            head = sql.lstrip().upper()
            if head in ("BEGIN", "BEGIN IMMEDIATE"):
                cursor = self._conn.execute(head)
                self._check()
                return cursor
            self._conn.execute("BEGIN IMMEDIATE" if head.startswith(self._WRITE_HEADS) else "BEGIN")
            self._check()
        return self._conn.execute(sql, parameters)

    def keep_bad_text(self) -> None:
        """Ô chữ có UTF-8 hỏng đọc ra ``_BAD_TEXT`` thay vì làm cả câu lỗi (LC-T131-1 a): thao tác
        bỏ đúng dòng đó. Ô kiểu khác (số, byte, ``NULL``) đọc như cũ; ``_app_tables`` vẫn đọc
        ``sqlite_master`` thành byte."""
        self._conn.text_factory = _text_or_bad

    def _check(self) -> None:
        if _app_tables(self._conn) != _ALL_TABLES:
            raise _ForeignFile


_BAD_TEXT = object()  # ô chữ có UTF-8 hỏng (``_Checked.keep_bad_text``)


def _text_or_bad(data: bytes) -> object:
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return _BAD_TEXT


# Phần kiểm file chung của 5 kho nằm ở ``sqlite_file`` (T-136); các hàm dưới giữ tên cũ, chuyển
# hằng số của kho này vào lúc gọi (test hạ được giới hạn, vá được từng hàm như trước).
_journal_paths = sqlite_file.journal_paths
_is_link = sqlite_file.is_link
_remove_link = sqlite_file.remove_link
_code = sqlite_file.code
_is_busy = sqlite_file.is_busy


def _guard(conn: sqlite3.Connection) -> None:
    """``sqlite_file.guard`` với giới hạn của kho nháp (đọc lúc mở: test hạ được giới hạn)."""
    sqlite_file.guard(
        conn,
        max_length=_MAX_SQLITE_LENGTH,
        max_steps=_MAX_VM_STEPS,
        progress_every=_PROGRESS_EVERY,
    )


@cache
def _expected_schema() -> dict[bytes, frozenset[tuple]]:
    """Các dòng ``sqlite_master`` của ba bảng app tạo, theo tên bảng (``sqlite_file``)."""
    return sqlite_file.schema_by_table(_CREATE_TABLES.values(), max_sql_bytes=_MAX_SQL_BYTES)


def _app_tables(conn: sqlite3.Connection) -> frozenset[bytes] | None:
    """Tên các bảng của app có trong file nếu mọi đối tượng khớp đúng ``_expected_schema`` (bảng
    thiếu thì được: file cũ); có gì khác thì ``None`` (``sqlite_file.app_table_names``: đọc thành
    byte, danh sách có ``LIMIT``)."""
    return sqlite_file.app_table_names(conn, _expected_schema(), max_sql_bytes=_MAX_SQL_BYTES)


def _create_tables(path: Path) -> bool:
    """Đủ ba bảng, đúng cấu trúc: chỉ đọc, không xin quyền ghi. Còn thiếu bảng (file mới, file nháp
    cũ): tạo trong một giao dịch ghi, kiểm lại cấu trúc trong giao dịch đó trước khi tạo. ``False``:
    cấu trúc lạ (file bị thay ngay sau lần kiểm), chưa ghi gì."""
    with closing(sqlite3.connect(path, timeout=_SQLITE_TIMEOUT, isolation_level=None)) as conn:
        _guard(conn)
        conn.execute("BEGIN")
        try:
            tables = _app_tables(conn)
        finally:
            if conn.in_transaction:
                conn.execute("ROLLBACK")
        if tables == _ALL_TABLES:
            return True
        if tables is None:
            return False
        conn.execute("BEGIN IMMEDIATE")
        try:
            tables = _app_tables(conn)
            if tables is not None:
                for name, sql in _CREATE_TABLES.items():
                    if name.encode() not in tables:
                        conn.execute(sql)
        except BaseException:
            if conn.in_transaction:
                conn.execute("ROLLBACK")
            raise
        conn.execute("COMMIT" if tables is not None else "ROLLBACK")
        return tables is not None


def _oversized_sql(table: str) -> str:
    checks = " OR ".join(f"length(CAST({column} AS BLOB)) > ?1" for column in _COLUMNS[table])
    return f"SELECT 1 FROM {table} WHERE {checks} LIMIT 1"


# Ô dài hơn ``_MAX_SQLITE_LENGTH`` (app không bao giờ ghi): đọc ô đó báo ``SQLITE_TOOBIG`` ở mọi lần
# đọc, nên danh sách nháp hay việc tìm nháp theo kế hoạch kẹt mãi ở câu báo lỗi. ``_is_healthy`` đọc
# thử mọi ô (``CAST`` nạp cả ô) để file như vậy bị đổi tên sang một bên (như kho thẻ ảnh, T-074).
# Chỉ ghép tên bảng, tên cột hằng.
_OVERSIZED_SQL = {name.encode(): _oversized_sql(name) for name in _CREATE_TABLES}


def _is_healthy(path: Path) -> bool:
    """File là SQLite đọc được, đầu file đúng phiên bản (byte 18–19 không quá 2: LC-T131-1 b),
    chỉ chứa đúng các bảng app tạo (bảng thiếu thì được: file cũ), ``quick_check`` ổn, không có ô
    dài quá ``_MAX_SQLITE_LENGTH`` (``sqlite_file.is_healthy``).

    ``False`` chỉ khi **chắc chắn** hỏng hay lạ: cấu trúc khác, UTF-8 hỏng trong ``sqlite_master``,
    SQLite báo hỏng / không phải cơ sở dữ liệu / «unsupported file format», giá trị quá dài, quá số
    bước, đầu file ghi phiên bản lạ. Lỗi do môi trường (bận, khóa, không mở được, chỉ đọc, đầy
    ổ…: ``_KEEP_FILE_CODES``) được ném lại để báo ``DraftError`` mà **không** đổi tên file: nháp
    và trạng thái gửi còn nguyên. Mọi bước kiểm nằm trong một giao dịch đọc, cấu trúc kiểm trước
    mọi truy vấn khác."""
    return sqlite_file.is_healthy(
        path,
        timeout=_SQLITE_TIMEOUT,
        guard=_guard,
        app_tables=_app_tables,
        extra=_no_oversized_cells,
    )


def _no_oversized_cells(conn: sqlite3.Connection, tables: frozenset[bytes]) -> bool:
    return not any(
        conn.execute(_OVERSIZED_SQL[name], (_MAX_SQLITE_LENGTH,)).fetchone()
        for name in sorted(tables)
    )


def _db_message(exc: sqlite3.DatabaseError, path: Path | None = None) -> str:
    """Câu báo cho lỗi SQLite của kho nháp. «Chỉ đọc» (mã 8) mà đầu file ``path`` đúng là phiên bản
    lạ (byte 18, 19 lớn hơn 2: chương trình khác sửa đầu file, SQLite mở file chỉ đọc) thì đó là
    file lạ, không phải chế độ chỉ đọc (G4, T-137): báo ``_MSG_BROKEN``; lần mở sau kho kiểm lại
    file, cất sang một bên và các trang báo ``MSG_RECOVERED``."""
    if isinstance(exc, sqlite3.OperationalError) and "locked" in str(exc).lower():
        return "File nháp đang bận (có thể app mở ở tab khác đang lưu). Thử lại sau giây lát."
    if _code(exc) == sqlite_file.SQLITE_READONLY:
        if path is not None and sqlite_file.newer_file_format(path):
            return _MSG_BROKEN
        return _MSG_READONLY
    return _MSG_BROKEN


def _short(exc: Exception) -> str:
    """Tóm tắt lỗi kiểm khuôn: chỉ nêu tên trường cấp một **do code định nghĩa**.

    Không chép gì từ file ra (kể cả tên trường hay khóa của ``material``, vốn là chữ trong
    file và được hiện bằng ``st.error``, tức Markdown — Soi Lỗi R8-3).
    """
    if isinstance(exc, ValidationError):
        names: list[str] = []
        for error in exc.errors(include_input=False, include_url=False):
            loc = error["loc"]
            first = loc[0] if loc else None
            name = first if first in DraftSnapshot.model_fields else "trường lạ"
            if not loc:
                name = "toàn bộ"
            if name not in names:
                names.append(name)
        where = ", ".join(names[:3])
        more = f" và {len(names) - 3} chỗ khác" if len(names) > 3 else ""
        return f"sai ở: {where}{more}"
    if isinstance(exc, UnicodeDecodeError):
        return "chữ không đúng mã UTF-8"
    return "dữ liệu không đọc được"


__all__ = [
    "DEFAULT_DRAFTS_FILE",
    "MAX_ALT_CHARS",
    "MAX_CAPTION_CHARS",
    "MAX_DRAFTS",
    "MAX_DRAFT_BYTES",
    "MAX_PROMPT_CHARS",
    "MAX_ROOT_INDEX",
    "MAX_ORPHAN_SEND_STATES",
    "MAX_PLAN_WRITES",
    "MAX_PLAN_WRITE_BYTES",
    "MAX_SEND_STATE_BYTES",
    "MSG_RECOVERED",
    "SCHEMA_VERSION",
    "APP_PLAN_STATUSES",
    "CheckedImage",
    "DraftError",
    "DraftImage",
    "DraftLink",
    "DraftList",
    "DraftMetaVersions",
    "DraftPart",
    "DraftPlanRef",
    "DraftSeo",
    "DraftSnapshot",
    "DraftStore",
    "DraftSummary",
    "PlanStatusWrite",
    "SendState",
    "check_chosen_image",
    "check_draft_images",
    "clean_loaded",
    "moved_aside_names",
    "new_draft_id",
]
