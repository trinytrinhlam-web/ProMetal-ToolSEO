"""Kho đếm lượt và sổ ảnh đã gửi, chỉ trên máy đang dùng (phiếu T-143).

Thiết kế T-140 mục 1.5, 2.8; T-141 mục 2.4. File ``data/image_usage.sqlite`` (``data/``,
``*.sqlite`` đã bị ``.gitignore`` chặn), ba phần, không bí mật:

- **Neuron Cloudflare theo ngày UTC** (giờ Cloudflare đặt lại hạn mức miễn phí, 7:00 giờ Việt
  Nam). Ước tính mỗi ảnh ``số ô 512 × 4,80 + steps × 9,60`` (``estimate_neurons``; trước khi gọi
  tính với ảnh 1024 × 1024). Trần app tự đặt ``NEURON_DAILY_CAP`` = 9.000 (chừa 10% cho sai số và
  máy kia). ``reserve_cloudflare_image`` ghi **trước** khi gửi lệnh, trong cùng giao dịch với lần
  kiểm trần: lệnh lỗi mạng, hết giờ vẫn đã tính (có thể đã tốn neuron). ``settle_cloudflare_image``
  sửa theo cỡ ảnh thật. Cloudflare báo hết hạn mức (3036) thì ``mark_cloudflare_day_full`` ghi đầy
  cả ngày đó.
- **Lần gọi Gemini theo ngày** do nơi gọi đưa (ngày giờ Thái Bình Dương, ``ai.limits.pacific_day``
  của T-148), theo mô hình. ``record_gemini_request`` ghi **mỗi request trước khi gửi**, kể cả lần
  thử lại (LC-T141-12); có trần thì kiểm trần trong cùng giao dịch.
- **Sổ ảnh đã gửi**: dấu vân tay (tên file chữ thường, cỡ byte, giờ sửa làm tròn giây) và
  ``ImageRef`` của ảnh thư mục đã lên website, tối đa ``MAX_SENT_IMAGES`` dòng (bỏ dòng cũ nhất).
  Đường gửi gọi ``record_sent`` **sau khi** website xác nhận bài nháp đã tạo (T-150). Tự chọn ảnh
  chỉ đọc dấu vân tay (``used_fingerprints``) để xếp ảnh chưa dùng lên trước; sổ không dùng để mở
  file. Lỗi kho sổ ảnh không làm hỏng việc khác: hai hàm của sổ không ném lỗi kho.

Bộ đếm là **lời khuyên**, không phải khóa (Lá Chắn T-140 mục 2 (5)): file trong ``data/`` sửa được,
hai máy không thấy nhau, đồng hồ máy có thể sai. Chốt cuối là lỗi hết hạn mức của máy chủ (3036,
429). Không ghi được bộ đếm thì hàm đếm ném ``ImageUsageError``: nơi gọi **không gửi** lệnh.

An toàn (F1, F3, như các kho khác, T-136):

- File qua ``sqlite_file``: kiểm cấu trúc ``sqlite_master`` khớp đúng ba bảng app tạo, **trong cùng
  giao dịch** với thao tác; ``guard`` (``trusted_schema = OFF``, giới hạn số bước, độ dài giá trị);
  đầu file đúng phiên bản. File hỏng hay lạ thì bỏ, tạo lại (chỉ mất số đếm, sổ ảnh).
- Dữ liệu đọc từ file là chưa tin cậy: ngày đúng mẫu, số hữu hạn trong khoảng, tên ≤ 255 ký tự; sai
  thì bỏ cả file (số đếm) hay bỏ dòng đó (sổ ảnh).
- ``data/`` (hay một thư mục con) là liên kết thì không tạo, không mở, không xóa gì
  (``MSG_DATA_DIR_LINK``); chính file, file nhật ký là liên kết thì chỉ gỡ liên kết.
- Mọi câu SQL dùng tham số ``?``; không ``pickle``, không ``eval``.
"""

from __future__ import annotations

import math
import re
import sqlite3
from collections.abc import Callable, Iterable, Iterator
from contextlib import closing, contextmanager, suppress
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from functools import cache
from pathlib import Path

from seo_app.config import PROJECT_ROOT
from seo_app.images.autopick import ImageFingerprint
from seo_app.images.data_dir import MSG_DATA_DIR_LINK, dir_has_link
from seo_app.images.folders import MAX_NAME_CHARS, ImageEntry
from seo_app.storage import sqlite_file

DEFAULT_IMAGE_USAGE_FILE = PROJECT_ROOT / "data" / "image_usage.sqlite"

NEURON_DAILY_CAP = 9000.0  # trần app tự đặt mỗi ngày UTC (gói miễn phí: 10.000)
NEURONS_PER_TILE = 4.80  # mỗi ô 512 × 512 của ảnh ra
NEURONS_PER_STEP = 9.60
TILE_PIXELS = 512
DEFAULT_IMAGE_SIDE = 1024  # FLUX.1 [schnell] trên Cloudflare: ảnh vuông 1024 × 1024
MIN_STEPS, MAX_STEPS = 1, 8
MAX_IMAGE_SIDE = 4096
MAX_SENT_IMAGES = 10_000
MAX_MODEL_CHARS = 100
_MAX_NEURONS = 1_000_000.0  # số trong file lớn hơn mức này là bị sửa tay
_MAX_COUNT = 10_000_000
_SAFE_INT = 2**53

_SQLITE_TIMEOUT = 5
_HEALTH_TIMEOUT = 1
_MAX_VM_STEPS = 50_000_000
_PROGRESS_EVERY = 1000
_MAX_SQLITE_LENGTH = 64 * 1024
_MAX_FILE_BYTES = 32 * 1024 * 1024  # 10.000 dòng sổ ảnh chưa tới 3 MB
_MAX_SQL_BYTES = 2048
_SQLITE_CORRUPT = 11
_SQLITE_NOTADB = 26
_SQLITE_TOOBIG = 18
_SQLITE_INTERRUPT = 9

_CREATE_TABLES = (
    "CREATE TABLE IF NOT EXISTS cf_usage ("
    "day TEXT PRIMARY KEY, neurons REAL NOT NULL, images INTEGER NOT NULL)",
    "CREATE TABLE IF NOT EXISTS gemini_usage ("
    "day TEXT NOT NULL, model TEXT NOT NULL, requests INTEGER NOT NULL, PRIMARY KEY (day, model))",
    "CREATE TABLE IF NOT EXISTS sent_images ("
    "name TEXT NOT NULL, size INTEGER NOT NULL, modified INTEGER NOT NULL, "
    "root_index INTEGER NOT NULL, rel_path TEXT NOT NULL, "
    "PRIMARY KEY (name, size, modified))",
)
_DAY = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_MODEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/@-]*")

_MSG_BROKEN = "File đếm lượt ảnh bị lỗi nên đã bỏ; số đếm hôm nay bắt đầu lại từ 0."
_MSG_IO = "Không ghi được file đếm lượt ảnh ({detail})."
_MSG_BUSY = "File đếm lượt ảnh đang bận. Thử lại sau giây lát."
_MSG_OPEN = (
    "Không mở được file đếm lượt ảnh (có thể chương trình khác đang giữ file, hoặc không có quyền "
    "ghi). Chưa gửi lệnh tạo ảnh hay gọi AI."
)
MSG_CLOUDFLARE_CAP = (
    "Hôm nay máy này đã dùng gần hết lượt tạo ảnh AI miễn phí (ước tính trên máy này, đặt lại lúc "
    "7:00 sáng giờ Việt Nam). Chưa tạo thêm ảnh."
)
MSG_GEMINI_CAP = (
    "Hôm nay máy này đã gọi Gemini tới mức bạn ghi trong config/ai.toml (mục [auto]). Chưa gọi "
    "thêm; hạn mức của Google đặt lại lúc nửa đêm giờ Thái Bình Dương."
)


class ImageUsageError(Exception):
    """Lỗi kho đếm lượt; câu tiếng Việt cố định, hiện thẳng được, không chứa đường dẫn."""


class UsageLimitReached(ImageUsageError):
    """Chạm trần ngày (``NEURON_DAILY_CAP`` hay trần Gemini bạn ghi): không ghi gì, không gửi."""


# ------------------------------------------------------------------ ước tính, ngày


def _checked_steps(steps: object) -> int:
    if type(steps) is not int or not MIN_STEPS <= steps <= MAX_STEPS:
        raise ValueError(f"Số bước tạo ảnh phải là số nguyên từ {MIN_STEPS} đến {MAX_STEPS}.")
    return steps


def _checked_side(value: object) -> int:
    if type(value) is not int or not 1 <= value <= MAX_IMAGE_SIDE:
        raise ValueError("Cỡ ảnh không hợp lệ.")
    return value


def estimate_neurons(
    steps: int, width: int = DEFAULT_IMAGE_SIDE, height: int = DEFAULT_IMAGE_SIDE
) -> float:
    """Neuron ước tính cho một ảnh: số ô 512 × 512 (làm tròn lên mỗi chiều) × 4,80 + ``steps`` ×
    9,60. Ảnh 1024 × 1024, 4 bước: 57,6."""
    tiles = math.ceil(_checked_side(width) / TILE_PIXELS) * math.ceil(
        _checked_side(height) / TILE_PIXELS
    )
    return round(tiles * NEURONS_PER_TILE + _checked_steps(steps) * NEURONS_PER_STEP, 4)


def utc_day(now: datetime) -> date:
    """Ngày UTC của ``now`` (phải kèm múi giờ): ngày tính hạn mức Cloudflare."""
    if not isinstance(now, datetime) or now.tzinfo is None:
        raise ValueError("Thời điểm phải kèm múi giờ.")
    return now.astimezone(UTC).date()


def _day_key(day: object) -> str:
    if type(day) is not date:  # không nhận ``datetime`` (lớp con của ``date``): dễ nhầm ngày
        raise ValueError("Ngày đếm lượt phải là date (không phải datetime).")
    return day.isoformat()


def _model_key(model: object) -> str:
    if not isinstance(model, str) or len(model) > MAX_MODEL_CHARS or not _MODEL.fullmatch(model):
        raise ValueError("Tên mô hình không hợp lệ.")
    return model


@dataclass(frozen=True)
class CloudflareDay:
    """Số đếm neuron một ngày UTC trên máy này."""

    day: date
    neurons: float = 0.0
    images: int = 0

    @property
    def remaining(self) -> float:
        return max(0.0, NEURON_DAILY_CAP - self.neurons)

    def images_left(self, steps: int = 4) -> int:
        """Số ảnh 1024 × 1024 còn tạo được trong trần hôm nay (ước tính)."""
        return math.floor(self.remaining / estimate_neurons(steps) + 1e-9)


@dataclass(frozen=True)
class Reservation:
    """Phần neuron đã ghi trước khi gửi một lệnh tạo ảnh (``reserve_cloudflare_image``)."""

    day: date
    steps: int
    neurons: float


# ------------------------------------------------------------------ kho


@dataclass
class ImageUsageStore:
    """Kho đếm lượt và sổ ảnh trong một file SQLite. Mỗi thao tác mở và đóng kết nối riêng (an
    toàn khi Streamlit, lượt chạy nền dùng nhiều luồng); ghi trong ``BEGIN IMMEDIATE`` nên hai tab,
    hai luồng không đếm chồng."""

    # Tra lúc tạo (không lúc import) để test trỏ được sang thư mục tạm.
    path: Path = field(default_factory=lambda: DEFAULT_IMAGE_USAGE_FILE)
    clock: Callable[[], datetime] = field(default=lambda: datetime.now(UTC), repr=False)
    reset_count: int = field(default=0, init=False)
    """Số lần file hỏng hay lạ bị bỏ đi (để test và báo nếu cần)."""

    # ------------------------------------------------------------ neuron Cloudflare

    def cloudflare_today(self, now: datetime | None = None) -> CloudflareDay:
        """Số đếm của ngày UTC hiện tại (hay của ``now``). Lỗi kho: ``ImageUsageError``."""
        day = utc_day(now or self.clock())
        return self._run(lambda conn: _cf_row(conn, day))

    def reserve_cloudflare_image(self, steps: int, *, now: datetime | None = None) -> Reservation:
        """Ghi phần ước tính của **một** ảnh 1024 × 1024 trước khi gửi lệnh (LC-T140-7). Kiểm trần
        và ghi trong một giao dịch. Chạm trần thì ``UsageLimitReached``, không ghi gì: không gửi.
        Không ghi được: ``ImageUsageError``, không gửi."""
        cost = estimate_neurons(steps)
        day = utc_day(now or self.clock())

        def reserve(conn: sqlite3.Connection) -> Reservation:
            current = _cf_row(conn, day)
            if current.neurons + cost > NEURON_DAILY_CAP + 1e-9:
                raise UsageLimitReached(MSG_CLOUDFLARE_CAP)
            _cf_write(conn, day, current.neurons + cost, current.images + 1)
            return Reservation(day=day, steps=steps, neurons=cost)

        return self._run(reserve, write=True)

    def settle_cloudflare_image(self, reservation: Reservation, width: int, height: int) -> None:
        """Sửa số đếm theo cỡ ảnh thật nhận về (cùng ngày với lần ghi trước khi gửi). Không bớt
        dưới 0. Lỗi kho: ``ImageUsageError`` (ảnh vẫn dùng được)."""
        if not isinstance(reservation, Reservation):
            raise TypeError("Cần Reservation của lần ghi trước khi gửi.")
        delta = round(estimate_neurons(reservation.steps, width, height) - reservation.neurons, 4)
        if delta == 0:
            return

        def settle(conn: sqlite3.Connection) -> None:
            current = _cf_row(conn, reservation.day)
            neurons = min(_MAX_NEURONS, max(0.0, current.neurons + delta))
            _cf_write(conn, reservation.day, neurons, current.images)

        self._run(settle, write=True)

    def mark_cloudflare_day_full(self, now: datetime | None = None) -> None:
        """Cloudflare báo hết hạn mức ngày (3036): ghi đầy ngày UTC đó, không gọi nữa tới khi đặt
        lại. Lỗi kho: ``ImageUsageError``."""
        day = utc_day(now or self.clock())

        def fill(conn: sqlite3.Connection) -> None:
            current = _cf_row(conn, day)
            _cf_write(conn, day, max(current.neurons, NEURON_DAILY_CAP), current.images)

        self._run(fill, write=True)

    # ------------------------------------------------------------ lần gọi Gemini

    def gemini_requests(self, day: date, model: str | None = None) -> int:
        """Số request đã ghi của ``day`` (ngày giờ Thái Bình Dương do nơi gọi tính), của một mô
        hình hay mọi mô hình. Lỗi kho: ``ImageUsageError``."""
        key = _day_key(day)
        name = None if model is None else _model_key(model)
        return self._run(lambda conn: _gemini_count(conn, key, name))

    def record_gemini_request(self, day: date, model: str, *, cap: int = 0) -> int:
        """Ghi **một** request Gemini trước khi gửi (LC-T141-12), trả số đã ghi của mô hình đó
        trong ngày. ``cap`` > 0 (trần bạn ghi ở ``[auto]``): đã tới trần thì ``UsageLimitReached``,
        không ghi. Không ghi được: ``ImageUsageError``, không gửi."""
        key = _day_key(day)
        name = _model_key(model)
        if type(cap) is not int or not 0 <= cap <= _MAX_COUNT:
            raise ValueError("Trần lần gọi mỗi ngày không hợp lệ.")

        def record(conn: sqlite3.Connection) -> int:
            count = _gemini_count(conn, key, name)
            if cap and count >= cap:
                raise UsageLimitReached(MSG_GEMINI_CAP)
            conn.execute(
                "INSERT INTO gemini_usage (day, model, requests) VALUES (?, ?, ?) "
                "ON CONFLICT (day, model) DO UPDATE SET requests = excluded.requests",
                (key, name, count + 1),
            )
            return count + 1

        return self._run(record, write=True)

    # ------------------------------------------------------------ sổ ảnh đã gửi

    def record_sent(self, entries: Iterable[ImageEntry]) -> bool:
        """Ghi các ảnh thư mục đã lên website (gọi **sau khi** website xác nhận nháp đã tạo).
        Ảnh trùng dấu vân tay thì cập nhật, lên đầu sổ; sổ giữ ``MAX_SENT_IMAGES`` dòng mới nhất.
        Không ném lỗi kho (lỗi kho không làm hỏng lần gửi): ``False`` khi chưa ghi được."""
        rows = []
        for entry in entries:
            if not isinstance(entry, ImageEntry):
                raise TypeError("Sổ ảnh chỉ ghi ImageEntry của ảnh thư mục.")
            mark = ImageFingerprint.of(entry)
            rows.append(
                (mark.name, mark.size, mark.modified, entry.ref.root_index, entry.ref.rel_path)
            )
        if not rows:
            return True

        def record(conn: sqlite3.Connection) -> None:
            for row in rows:
                conn.execute(
                    "DELETE FROM sent_images WHERE name = ? AND size = ? AND modified = ?", row[:3]
                )
                conn.execute(
                    "INSERT INTO sent_images (name, size, modified, root_index, rel_path) "
                    "VALUES (?, ?, ?, ?, ?)",
                    row,
                )
            conn.execute(
                "DELETE FROM sent_images WHERE rowid NOT IN "
                "(SELECT rowid FROM sent_images ORDER BY rowid DESC LIMIT ?)",
                (MAX_SENT_IMAGES,),
            )

        try:
            self._run(record, write=True)
        except ImageUsageError:
            return False
        return True

    def used_fingerprints(self) -> frozenset[ImageFingerprint]:
        """Dấu vân tay mọi ảnh trong sổ. Dòng sai khuôn bị bỏ; lỗi kho: rỗng (không ném lỗi)."""

        def read(conn: sqlite3.Connection) -> frozenset[ImageFingerprint]:
            rows = conn.execute(
                "SELECT name, size, modified FROM sent_images ORDER BY rowid DESC LIMIT ?",
                (MAX_SENT_IMAGES,),
            ).fetchall()
            marks = set()
            for name, size, modified in rows:
                if (
                    isinstance(name, str)
                    and 0 < len(name) <= MAX_NAME_CHARS
                    and type(size) is int
                    and 0 <= size <= _SAFE_INT
                    and type(modified) is int
                    and -_SAFE_INT <= modified <= _SAFE_INT
                ):
                    marks.add(ImageFingerprint(name=name, size=size, modified=modified))
            return frozenset(marks)

        try:
            return self._run(read)
        except ImageUsageError:
            return frozenset()

    def sent_count(self) -> int:
        """Số dòng trong sổ ảnh (để Cài đặt hiện, test). Lỗi kho: 0."""
        try:
            return self._run(
                lambda conn: conn.execute("SELECT COUNT(*) FROM sent_images").fetchone()[0]
            )
        except ImageUsageError:
            return 0

    # ------------------------------------------------------------ nội bộ

    def _run(self, action: Callable[[sqlite3.Connection], object], *, write: bool = False):
        """Chạy ``action`` trong một giao dịch đã kiểm cấu trúc. File hỏng, lạ (cấu trúc, dữ liệu
        sai khuôn): bỏ file, chạy lại **một** lần trên file mới. Lỗi khác: ``ImageUsageError``."""
        for attempt in (1, 2):
            try:
                with self._connect(write=write) as conn:
                    return action(conn)
            except _Corrupt:
                self._reset_quietly()
                if attempt == 2:
                    raise ImageUsageError(_MSG_BROKEN) from None
            except sqlite3.DatabaseError as exc:
                if _is_corrupt(exc) and attempt == 1:
                    self._reset_quietly()
                    continue
                raise ImageUsageError(_db_message(exc)) from None
            except OSError as exc:
                raise ImageUsageError(
                    _MSG_IO.format(detail=exc.strerror or "lỗi đọc/ghi")
                ) from None
        raise ImageUsageError(_MSG_BROKEN)  # không tới được

    @contextmanager
    def _connect(self, *, write: bool) -> Iterator[sqlite3.Connection]:
        """Mở file, mở giao dịch, kiểm cấu trúc **trước** mọi truy vấn khác, trong cùng giao dịch
        với thao tác. Cấu trúc lạ: ``_Corrupt``."""
        self._prepare()
        try:
            with closing(
                sqlite3.connect(self.path, timeout=_SQLITE_TIMEOUT, isolation_level=None)
            ) as conn:
                _guard(conn)
                conn.text_factory = _decode_text
                conn.execute("BEGIN IMMEDIATE" if write else "BEGIN")
                try:
                    if _app_tables(conn) != _expected_schema():
                        raise _Corrupt
                    yield conn
                except BaseException:
                    conn.execute("ROLLBACK")
                    raise
                conn.execute("COMMIT")
        except sqlite3.DatabaseError as exc:
            if _is_too_big(exc) or _is_interrupted(exc):
                raise _Corrupt from None
            raise

    def _prepare(self) -> None:
        """``data/`` là liên kết thì báo lỗi, không tạo, không mở (SL-T117-1); tạo thư mục; chính
        file là liên kết thì chỉ gỡ liên kết (F1), file nhật ký là liên kết thì gỡ, cả hai **trước**
        mọi lần SQLite mở file; file hỏng, lạ thì bỏ; tạo bảng nếu chưa có (một giao dịch)."""
        if dir_has_link(self.path.parent, PROJECT_ROOT):
            raise ImageUsageError(MSG_DATA_DIR_LINK)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if _is_link(self.path):
            self._reset()
        for path in _journal_paths(self.path):
            if _is_link(path):
                path.unlink()  # chỉ gỡ chính liên kết, không đụng file nó trỏ tới
        if self.path.exists() and not _is_healthy(self.path):
            self._reset()
        _create_tables(self.path)

    def _reset(self) -> None:
        self.path.unlink(missing_ok=True)
        for path in _journal_paths(self.path):
            path.unlink(missing_ok=True)
        self.reset_count += 1

    def _reset_quietly(self) -> None:
        with suppress(OSError):  # không xóa được: lần sau sẽ báo lỗi rõ ràng
            self._reset()


# ------------------------------------------------------------------ đọc, ghi từng phần


class _Corrupt(Exception):
    """Nội dung hay cấu trúc file sai khuôn (nội bộ)."""


def _cf_row(conn: sqlite3.Connection, day: date) -> CloudflareDay:
    rows = conn.execute(
        "SELECT neurons, images FROM cf_usage WHERE day = ? LIMIT 2", (day.isoformat(),)
    ).fetchall()
    if not rows:
        return CloudflareDay(day=day)
    if len(rows) > 1:
        raise _Corrupt
    neurons, images = rows[0]  # cột REAL: số nguyên ghi vào cũng đọc ra ``float``
    if (
        not isinstance(neurons, float)
        or not math.isfinite(neurons)
        or not 0 <= neurons <= _MAX_NEURONS
        or type(images) is not int
        or not 0 <= images <= _MAX_COUNT
    ):
        raise _Corrupt
    return CloudflareDay(day=day, neurons=neurons, images=images)


def _cf_write(conn: sqlite3.Connection, day: date, neurons: float, images: int) -> None:
    conn.execute(
        "INSERT INTO cf_usage (day, neurons, images) VALUES (?, ?, ?) "
        "ON CONFLICT (day) DO UPDATE SET neurons = excluded.neurons, images = excluded.images",
        (day.isoformat(), round(min(neurons, _MAX_NEURONS), 4), min(images, _MAX_COUNT)),
    )


def _gemini_count(conn: sqlite3.Connection, day: str, model: str | None) -> int:
    if model is None:
        rows = conn.execute(
            "SELECT model, requests FROM gemini_usage WHERE day = ? LIMIT 1001", (day,)
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT model, requests FROM gemini_usage WHERE day = ? AND model = ? LIMIT 2",
            (day, model),
        ).fetchall()
        if len(rows) > 1:
            raise _Corrupt
    total = 0
    for name, requests in rows:
        if (
            not isinstance(name, str)
            or not _MODEL.fullmatch(name)
            or type(requests) is not int
            or not 0 <= requests <= _MAX_COUNT
        ):
            raise _Corrupt
        total += requests
    return min(total, _MAX_COUNT)


def _decode_text(data: bytes) -> str:
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        raise _Corrupt from None


# ------------------------------------------------------------------ kiểm cấu trúc file


# Phần kiểm file chung của các kho nằm ở ``sqlite_file`` (T-136); hằng số của kho này chuyển vào
# lúc gọi (test hạ được giới hạn, vá được từng hàm như các kho khác).
_journal_paths = sqlite_file.journal_paths
_is_link = sqlite_file.is_link
_code = sqlite_file.code


def _guard(conn: sqlite3.Connection) -> None:
    """``sqlite_file.guard`` với giới hạn của kho này."""
    sqlite_file.guard(
        conn,
        max_length=_MAX_SQLITE_LENGTH,
        max_steps=_MAX_VM_STEPS,
        progress_every=_PROGRESS_EVERY,
    )


@cache
def _expected_schema() -> frozenset[tuple]:
    """Các dòng ``sqlite_master`` của ba bảng app tạo (``sqlite_file.schema_rows``)."""
    return sqlite_file.schema_rows(_CREATE_TABLES, max_sql_bytes=_MAX_SQL_BYTES)


def _app_tables(conn: sqlite3.Connection) -> frozenset[tuple] | None:
    """Các dòng ``sqlite_master`` của file (``sqlite_file.app_rows``): thừa dòng hay một dòng
    lặp lại thì ``None``; khung nhìn, trigger, bảng ảo, chỉ mục hay bảng lạ nào cũng làm tập này
    khác ``_expected_schema``."""
    return sqlite_file.app_rows(conn, _expected_schema(), max_sql_bytes=_MAX_SQL_BYTES)


def _create_tables(path: Path) -> None:
    """Cấu trúc đúng thì thôi; file còn trống thì tạo mọi bảng trong một giao dịch ghi có kiểm lại
    (``sqlite_file.create_tables``); cấu trúc khác: ``_Corrupt``."""
    if not sqlite_file.create_tables(
        path,
        timeout=_SQLITE_TIMEOUT,
        guard=_guard,
        app_tables=_app_tables,
        complete=_expected_schema(),
        create_sqls=_CREATE_TABLES,
    ):
        raise _Corrupt


def _is_healthy(path: Path) -> bool:
    """File không quá ``_MAX_FILE_BYTES``, đầu file đúng phiên bản, SQLite đọc được, cấu trúc đúng
    (hay còn trống), ``quick_check`` ổn (``sqlite_file.is_healthy``). Lỗi do môi trường ném lại để
    báo lỗi mà không xóa file."""
    return sqlite_file.is_healthy(
        path,
        timeout=_HEALTH_TIMEOUT,
        guard=_guard,
        app_tables=_app_tables,
        complete=_expected_schema(),
        max_bytes=_MAX_FILE_BYTES,
        strict_text=True,
    )


def _is_corrupt(exc: sqlite3.DatabaseError) -> bool:
    code = _code(exc)
    if code is not None:
        return code in (_SQLITE_CORRUPT, _SQLITE_NOTADB)
    text = str(exc).lower()
    return "not a database" in text or "malformed" in text


def _is_too_big(exc: sqlite3.DatabaseError) -> bool:
    return _code(exc) == _SQLITE_TOOBIG or "too big" in str(exc).lower()


def _is_interrupted(exc: sqlite3.DatabaseError) -> bool:
    return _code(exc) == _SQLITE_INTERRUPT or "interrupted" in str(exc).lower()


def _db_message(exc: sqlite3.DatabaseError) -> str:
    if sqlite_file.is_busy(exc):
        return _MSG_BUSY
    if _is_corrupt(exc):
        return _MSG_BROKEN
    return _MSG_OPEN


__all__ = [
    "DEFAULT_IMAGE_USAGE_FILE",
    "MAX_SENT_IMAGES",
    "MSG_CLOUDFLARE_CAP",
    "MSG_GEMINI_CAP",
    "NEURON_DAILY_CAP",
    "CloudflareDay",
    "ImageUsageError",
    "ImageUsageStore",
    "Reservation",
    "UsageLimitReached",
    "estimate_neurons",
    "utc_day",
]
