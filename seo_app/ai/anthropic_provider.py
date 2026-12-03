"""Gọi Claude qua thư viện chính thức ``anthropic``."""

from __future__ import annotations

import base64
from collections.abc import Sequence
from typing import Any

import anthropic
import pydantic

from seo_app.ai.base import (
    ANTHROPIC_URL,
    LIBRARY_ERRORS,
    AIError,
    ImageInput,
    T,
    TaskConfig,
    TokenLimitError,
    bad_request_error,
    bad_response_error,
    caused_by_decoding,
    ignoring_custom_headers,
    is_bad_response,
    library_error,
    model_label,
    prepare_images,
    status_kind,
    token_limit_error,
    unreadable_error,
)

LABEL = "Anthropic (Claude)"
VENDOR = "Anthropic"

# Khi Claude từ chối một yêu cầu (hiếm, do bộ lọc an toàn), máy chủ tự chạy lại bằng mô hình
# dự phòng phù hợp, không phải tự viết logic thử lại.
FALLBACK_BETA = "server-side-fallback-2026-07-01"
WEB_SEARCH_TOOL = {"type": "web_search_20260209", "name": "web_search", "max_uses": 6}
# Lượt tìm web dài có thể bị máy chủ tạm dừng (pause_turn); gửi lại để AI làm tiếp.
MAX_CONTINUATIONS = 4


class AnthropicProvider:
    def __init__(
        self,
        api_key: str,
        client: anthropic.Anthropic | None = None,
        *,
        single_attempt: bool = False,
    ) -> None:
        """``single_attempt``: thư viện không tự thử lại (``max_retries=0``), mỗi lần gọi một
        request (lượt chạy tự động, T-148). Mặc định giữ như cũ (thử lại tối đa 3 lần)."""
        if client is None:
            # base_url cố định: biến môi trường ANTHROPIC_BASE_URL không có tác dụng (W4).
            # ANTHROPIC_CUSTOM_HEADERS bị bỏ qua (T-028).
            with ignoring_custom_headers():
                client = anthropic.Anthropic(
                    api_key=api_key,
                    base_url=ANTHROPIC_URL,
                    max_retries=0 if single_attempt else 3,
                )
        self._client = client

    def generate(
        self,
        task: TaskConfig,
        *,
        system: str,
        prompt: str,
        schema: type[T],
        images: Sequence[ImageInput] = (),
    ) -> T:
        # Kiểm ảnh trước mọi lời gọi mạng (giới hạn, định dạng, không còn metadata).
        prepared = prepare_images(images)
        try:
            return self._generate(
                task, system=system, prompt=prompt, schema=schema, images=prepared
            )
        except AIError:
            raise
        except Exception as exc:
            # Mã 200 nhưng nội dung hỏng (trang HTML, JSON thường thay vì luồng SSE, luồng hỏng
            # hay đứt giữa chừng): thư viện để lọt AssertionError, JSONDecodeError, lỗi httpx…
            # Câu cố định, không chép thông điệp thô (T-028).
            if isinstance(exc, pydantic.ValidationError) and is_bad_response(exc):
                # Thư viện đối chiếu bài với khuôn ngay khi đọc xong khối chữ, trước khi biết lý
                # do dừng: bài bị cắt vì max_tokens cũng rơi vào đây.
                raise _schema_error(task, AIError) from exc
            error = unreadable_error(exc, VENDOR)
            if error is not None:
                raise error from exc
            if isinstance(exc, LIBRARY_ERRORS):
                # Thư viện lệch phiên bản (đổi tên tham số, hàm, thuộc tính): báo tiếng Việt.
                raise library_error(LABEL) from exc
            raise

    def _generate(
        self,
        task: TaskConfig,
        *,
        system: str,
        prompt: str,
        schema: type[T],
        images: tuple[ImageInput, ...] = (),
    ) -> T:
        messages: list[dict[str, Any]] = [{"role": "user", "content": user_content(prompt, images)}]
        extra: dict[str, Any] = {"tools": [WEB_SEARCH_TOOL]} if task.web_search else {}
        try:
            for _ in range(MAX_CONTINUATIONS + 1):
                # Dùng stream để bài dài không bị ngắt vì quá thời gian chờ.
                with self._client.beta.messages.stream(
                    model=task.model,
                    max_tokens=task.max_tokens,
                    system=system,
                    messages=messages,
                    output_format=schema,
                    output_config={"effort": task.effort},
                    betas=[FALLBACK_BETA],
                    fallbacks="default",
                    **extra,
                ) as stream:
                    try:
                        message = stream.get_final_message()
                    except pydantic.ValidationError as exc:
                        if _cut_by_token_limit(stream):
                            # Đã biết chắc là bị cắt: lớp lỗi riêng để thử mù gợi ý đúng cách
                            # sửa (Soi Lỗi SL-T019-4). Câu chữ giữ như cũ.
                            raise _schema_error(task, TokenLimitError) from exc
                        raise
                if message.stop_reason != "pause_turn":
                    break
                messages = [*messages, {"role": "assistant", "content": message.content}]
        except anthropic.AuthenticationError as exc:
            raise AIError(
                "Khóa ANTHROPIC_API_KEY trong file .env không đúng.", kind="auth"
            ) from exc
        except anthropic.PermissionDeniedError as exc:
            raise AIError(
                f"Tài khoản Anthropic không được dùng mô hình «{model_label(task.model)}».",
                kind="model",
            ) from exc
        except anthropic.NotFoundError as exc:
            raise AIError(
                f"Không có mô hình «{model_label(task.model)}». "
                "Kiểm tra lại tên trong config/ai.toml.",
                kind="model",
            ) from exc
        except anthropic.RateLimitError as exc:
            raise AIError(
                "Anthropic đang giới hạn số lần gọi. Đợi một phút rồi thử lại.", kind="rate"
            ) from exc
        except anthropic.APIConnectionError as exc:
            if caused_by_decoding(exc):
                # Nội dung nén gzip/br hỏng: đã có trả lời, chỉ là đọc không được (LC-T028-3).
                raise bad_response_error(VENDOR) from exc
            # Quá giờ là một loại APIConnectionError của thư viện: câu giữ như cũ, loại riêng.
            kind = "timeout" if isinstance(exc, anthropic.APITimeoutError) else "network"
            raise AIError(
                "Không kết nối được tới Anthropic. Kiểm tra mạng Internet.", kind=kind
            ) from exc
        except anthropic.APIStatusError as exc:
            if "credit" in str(exc.message).lower():
                raise AIError(
                    "Tài khoản Anthropic đã hết tiền (credit).", kind="quota_day"
                ) from exc
            if exc.status_code == 400:
                # Câu cố định, không chép thông điệp của máy chủ (S2).
                raise bad_request_error("Anthropic", task, _error_type(exc)) from exc
            raise AIError(
                f"Anthropic báo lỗi {exc.status_code}. Thử lại sau ít phút.",
                kind=_status_error_kind(exc),
            ) from exc
        except anthropic.APIError as exc:
            # Các lỗi còn lại của thư viện (dữ liệu trả về sai dạng…): chỉ nêu tên lỗi, không
            # chép thông điệp thô (có thể chứa header/URL).
            raise AIError(f"Lỗi khi gọi Anthropic ({type(exc).__name__}). Bấm thử lại.") from exc

        if message.stop_reason == "refusal":
            raise AIError(
                "AI từ chối yêu cầu này. Thử diễn đạt lại từ khóa hoặc ghi chú.", kind="refusal"
            )
        if message.stop_reason == "max_tokens":
            raise token_limit_error(task)
        if message.stop_reason == "pause_turn":
            raise AIError("AI tìm kiếm quá lâu chưa xong. Bấm thử lại.", kind="timeout")
        parsed = message.parsed_output
        if parsed is None:
            raise AIError("AI trả về dữ liệu không đúng khuôn. Bấm thử lại.", kind="shape")
        return parsed


def user_content(prompt: str, images: tuple[ImageInput, ...]) -> str | list[dict[str, Any]]:
    """Nội dung lượt của người dùng. Không có ảnh: giữ nguyên chuỗi như trước.

    Có ảnh: mỗi ảnh là một khối ``image`` base64 gửi thẳng trong yêu cầu (không Files API, không
    URL), đặt trước lời dặn như tài liệu Vision khuyên. Không kèm tên file hay đường dẫn.
    """
    if not images:
        return prompt
    blocks: list[dict[str, Any]] = [
        {
            "type": "image",
            "source": {
                "type": "base64",
                "media_type": image.mime,
                "data": base64.b64encode(image.data).decode("ascii"),
            },
        }
        for image in images
    ]
    blocks.append({"type": "text", "text": prompt})
    return blocks


def _error_type(exc: anthropic.APIStatusError) -> object:
    """Loại lỗi máy chủ ghi trong ``{"error": {"type": …}}`` (chưa lọc; lọc ở ``safe_code``)."""
    body = getattr(exc, "body", None)
    error = body.get("error") if isinstance(body, dict) else None
    return error.get("type") if isinstance(error, dict) else None


# Lỗi đến giữa luồng trả lời (sự kiện «error» của SSE sau mã 200): thư viện dựng APIStatusError mang
# mã 200, nên đọc loại lỗi cố định trong ``{"error": {"type": …}}`` (chuỗi cố định, như trạng thái
# UNAVAILABLE của Gemini; SL-T148-1). Câu báo giữ như cũ.
_STREAM_ERROR_KINDS = {"overloaded_error": "busy", "api_error": "busy", "rate_limit_error": "rate"}


def _status_error_kind(exc: anthropic.APIStatusError) -> str:
    kind = status_kind(exc.status_code)
    if kind == "other":
        kind = _STREAM_ERROR_KINDS.get(str(_error_type(exc)), "other")
    return kind


def _schema_error(task: TaskConfig, cls: type[AIError]) -> AIError:
    """Bài không khớp khuôn (thường vì bị cắt giữa chừng). Câu cố định, không chép dữ liệu.

    ``TokenLimitError`` mang sẵn loại ``token_limit``; ``AIError`` thì loại ``shape``.
    """
    message = (
        "AI trả về dữ liệu không đúng khuôn (có thể bài bị cắt vì quá giới hạn "
        f"{task.max_tokens} token). Bấm thử lại; nếu vẫn lỗi, tăng max_tokens của "
        f"việc «{task.name}» trong config/ai.toml."
    )
    return cls(message) if issubclass(cls, TokenLimitError) else cls(message, kind="shape")


# Đọc tiếp tối đa chừng này sự kiện sau chỗ lỗi để tìm lý do dừng (thường chỉ còn 2).
_MAX_TAIL_EVENTS = 50


def _cut_by_token_limit(stream: object) -> bool:
    """Luồng trả lời dừng vì chạm ``max_tokens`` không (đọc tiếp phần còn lại của luồng).

    Thư viện đối chiếu khuôn ngay khi khối chữ kết thúc, tức là **trước** sự kiện
    ``message_delta`` mang lý do dừng. Đọc tiếp các sự kiện thô còn lại (đã có sẵn trong trả
    lời, không gọi thêm lần nào) để lấy ``stop_reason``. Mọi trục trặc (thư viện đổi tên thuộc
    tính, mạng đứt, dữ liệu lạ) đều trả ``False``: giữ cách báo cũ.
    """
    try:
        raw = getattr(stream, "_raw_stream", None)
        if raw is None:
            return False
        for count, event in enumerate(raw):
            if count >= _MAX_TAIL_EVENTS:
                return False
            if getattr(event, "type", None) == "message_delta":
                return getattr(getattr(event, "delta", None), "stop_reason", None) == "max_tokens"
    except Exception:  # noqa: BLE001 - chỉ là đoán thêm; lỗi thì giữ câu cũ
        return False
    return False
