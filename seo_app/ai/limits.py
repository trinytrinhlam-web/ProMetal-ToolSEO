"""Nhịp gọi AI của lượt chạy tự động (T-148, thiết kế T-141 2.4, 6.3, 6.5).

- Đọc mục ``[auto]`` của ``config/ai.toml`` chịu lỗi (LC-T144-4): thiếu mục, thiếu khóa, file
  không đọc được hay giá trị không dùng được (không phải số, âm, quá lớn) thì dùng mặc định
  (giãn nhịp 6 giây; trần lần gọi Gemini mỗi ngày 0 = chưa biết, không chặn) kèm câu cảnh báo cố
  định, không bao giờ ném lỗi để app không sập. Câu cảnh báo chỉ nêu ``config/ai.toml``,
  ``[auto]`` và tên khóa, không chép chữ trong file.
- Ngày theo giờ Thái Bình Dương (``America/Los_Angeles``): Google đặt lại hạn mức số lần gọi mỗi
  ngày lúc nửa đêm giờ đó, tức 15:00 giờ Việt Nam mùa đông, 14:00 mùa hè của Mỹ.
- Hàm thuần tính số giây phải chờ trước lần gọi sau (không tự ``sleep``).

Không dùng ``streamlit`` (LC-T141-9): gọi được từ luồng nền của lượt chạy.
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from seo_app.ai.registry import AI_CONFIG_FILE

PACIFIC = ZoneInfo("America/Los_Angeles")
VIETNAM = ZoneInfo("Asia/Ho_Chi_Minh")

SECTION = "auto"
# Tên khóa đúng như T-144 ghi vào config/ai.toml. Không đọc khóa nào khác (LC-T144-4).
MIN_SECONDS_KEY = "min_seconds_between_calls"
REQUESTS_PER_DAY_KEY = "gemini_requests_per_day"
DEFAULT_MIN_SECONDS = 6
DEFAULT_REQUESTS_PER_DAY = 0  # 0 = chưa biết hạn mức: không chặn, chỉ đếm
# Khoảng nhận (LC-T144-4); ngoài khoảng thì dùng mặc định.
MIN_SECONDS_RANGE = (0, 600)
REQUESTS_PER_DAY_RANGE = (0, 100_000)

# Câu cảnh báo cố định (không chép chữ file).
FILE_WARNING = (
    "Không đọc được config/ai.toml (thiếu file, sai cú pháp hay không lưu dạng UTF-8): mục [auto] "
    "đang dùng mặc định (cách nhau 6 giây giữa hai lần gọi Gemini, không giới hạn số lần mỗi ngày)."
)
SECTION_WARNING = (
    "config/ai.toml: mục [auto] viết sai dạng, đang dùng mặc định (cách nhau 6 giây giữa hai lần "
    "gọi Gemini, không giới hạn số lần mỗi ngày). Ghi một dòng [auto], dưới đó mỗi thông số một "
    "dòng, ví dụ min_seconds_between_calls = 6."
)
SECONDS_WARNING = (
    f"config/ai.toml, mục [auto]: {MIN_SECONDS_KEY} phải là số giây từ {MIN_SECONDS_RANGE[0]} tới "
    f"{MIN_SECONDS_RANGE[1]} (không để trong ngoặc kép); đang dùng mặc định "
    f"{DEFAULT_MIN_SECONDS} giây."
)
REQUESTS_PER_DAY_WARNING = (
    f"config/ai.toml, mục [auto]: {REQUESTS_PER_DAY_KEY} phải là số nguyên từ "
    f"{REQUESTS_PER_DAY_RANGE[0]} tới {REQUESTS_PER_DAY_RANGE[1]} (không để trong ngoặc kép); "
    "đang dùng mặc định 0 (chưa biết hạn mức, không chặn)."
)


@dataclass(frozen=True)
class AutoLimits:
    """Giới hạn đọc từ ``[auto]``: giây tối thiểu giữa hai lần gọi Gemini, trần lần gọi mỗi ngày
    (0 = chưa biết). ``warnings``: câu cảnh báo cố định khi phải dùng mặc định thay giá trị trong
    file (để trang, lượt chạy hiện ra); không tính khi so hai giới hạn."""

    min_seconds_between_calls: float = DEFAULT_MIN_SECONDS
    gemini_requests_per_day: int = DEFAULT_REQUESTS_PER_DAY
    warnings: tuple[str, ...] = field(default=(), compare=False)


def load_auto_limits(path: Path = AI_CONFIG_FILE) -> AutoLimits:
    """Đọc mục ``[auto]``. Không bao giờ ném lỗi: chỗ nào không dùng được thì lấy mặc định của
    chỗ đó, kèm một câu cảnh báo cố định trong ``warnings`` (LC-T144-4)."""
    try:
        # "utf-8-sig": nhận cả file UTF-8 có BOM (Notepad đời cũ), như load_ai_config.
        data = tomllib.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError, RecursionError):
        # Không kèm lời của tomllib: có thể chép tên khóa hay ký tự trong file. RecursionError: file
        # lồng mảng, bảng quá sâu.
        return AutoLimits(warnings=(FILE_WARNING,))

    section = data.get(SECTION, {})
    if not isinstance(section, dict):
        return AutoLimits(warnings=(SECTION_WARNING,))
    warnings: list[str] = []
    seconds = _seconds(section.get(MIN_SECONDS_KEY, DEFAULT_MIN_SECONDS))
    if seconds is None:
        seconds = float(DEFAULT_MIN_SECONDS)
        warnings.append(SECONDS_WARNING)
    per_day = _requests_per_day(section.get(REQUESTS_PER_DAY_KEY, DEFAULT_REQUESTS_PER_DAY))
    if per_day is None:
        per_day = DEFAULT_REQUESTS_PER_DAY
        warnings.append(REQUESTS_PER_DAY_WARNING)
    return AutoLimits(seconds, per_day, tuple(warnings))


def _seconds(value: object) -> float | None:
    """Số giây trong khoảng, hay ``None``. So khoảng trước khi đổi sang số thực: số nguyên rất
    lớn không đổi được sang ``float`` (SL-T148-4); ``nan``, ``inf`` không qua phép so."""
    low, high = MIN_SECONDS_RANGE
    # bool là một loại int trong Python: true/false không phải số giây.
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not low <= value <= high:
        return None
    return float(value)


def _requests_per_day(value: object) -> int | None:
    low, high = REQUESTS_PER_DAY_RANGE
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        return None
    return value


# ------------------------------------------------------------------ ngày theo giờ Google đặt lại


def _aware(now: datetime) -> datetime:
    if now.tzinfo is None or now.utcoffset() is None:
        # Giờ không kèm múi giờ thì không biết là ngày nào ở Mỹ (CLAUDE.md: lưu giờ kèm múi giờ).
        raise ValueError("now phải là giờ có múi giờ")
    return now


def pacific_day(now: datetime) -> date:
    """Ngày theo giờ Thái Bình Dương (đúng giờ mùa hè của Mỹ): khóa ngày của sổ đếm lần gọi
    Gemini, vì Google đặt lại số lần gọi mỗi ngày lúc nửa đêm giờ này."""
    return _aware(now).astimezone(PACIFIC).date()


def reset_at_vn(now: datetime) -> datetime:
    """Giờ Việt Nam của lần đặt lại hạn mức kế tiếp (nửa đêm giờ Thái Bình Dương sau ``now``):
    15:00 khi Mỹ theo giờ mùa đông, 14:00 khi theo giờ mùa hè. Để hiện cho người dùng."""
    next_day = pacific_day(now) + timedelta(days=1)
    # Nửa đêm ở Los Angeles luôn có và chỉ có một lần (đổi giờ lúc 2 giờ sáng).
    return datetime.combine(next_day, time(0), tzinfo=PACIFIC).astimezone(VIETNAM)


# ------------------------------------------------------------------------------- giãn nhịp


def seconds_to_wait(last_call: float | None, now: float, min_seconds: float) -> float:
    """Số giây còn phải chờ trước lần gọi sau, để hai lần gọi cách nhau ít nhất ``min_seconds``.

    ``last_call``, ``now``: giờ theo ``time.monotonic()`` (không lùi khi đổi giờ máy);
    ``last_call`` ``None`` (chưa gọi lần nào): không phải chờ. Hàm thuần, không tự ``sleep``.
    """
    if last_call is None:
        return 0.0
    elapsed = now - last_call
    # Giờ chạy ngược (không nên có với monotonic): chờ đủ một nhịp, không chờ quá.
    return max(0.0, min(float(min_seconds), min_seconds - elapsed))


def daily_limit_reached(used_today: int, limits: AutoLimits) -> bool:
    """Số lần gọi Gemini hôm nay (theo sổ đếm của máy) đã chạm trần ghi ở ``[auto]`` chưa. Trần 0
    (chưa biết) thì không bao giờ chặn."""
    limit = limits.gemini_requests_per_day
    return limit > 0 and used_today >= limit
