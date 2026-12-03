# Biên bản bảo mật T-148 · Loại lỗi AI, một lớp thử lại, đếm lượt, mục `[auto]` (đợt 1 · G chế độ tự động) · đầy đủ

> **Model:** **Fable 5.1** (dòng «You are powered by»: Fable 5.1, kiểm đầu lượt 03/12 trước khi đọc mã và trước khi viết biên bản). Chỉ Huy B giao 03/12 ≈ 13:10.

| Mục | Nội dung |
|---|---|
| Người kiểm định | Lá Chắn (`la-chan`) · model: **Fable 5.1** · dưới Chỉ Huy B |
| Phiếu được kiểm | T-148 (phiếu G của T-141, đợt 1): Thợ Máy lượt 1 `1926247`/`1e29c45`, Soi Lỗi `56344fd` (ĐẠT CÓ ĐIỀU KIỆN: 1 Trung bình ở đặc tả SL-T148-5, 4 Thấp SL-T148-1 → -4), Thợ Máy lượt 2 `0f9733f`/`ec54a6a` theo quyết định Chỉ Huy B 03/12 (429 Gemini xếp theo chi tiết hạn mức PerDay/PerMinute, không theo chữ «billing»; `[auto]` sai giá trị → mặc định + cảnh báo theo LC-T144-4; che đủ 3 dạng mã Cloudflare). Nhánh `team/T-148` head **`ec54a6a`** (gốc `main` `ddcd23c`), worktree `wt-T-148`, cây sạch, đã push |
| Phạm vi | **Đầy đủ**, 6 trọng tâm Chỉ Huy giao. Đọc hết diff `ddcd23c..ec54a6a` phần mã (933 dòng: `seo_app/ai/base.py` +94, `gemini_provider.py` +148, `openai_provider.py` +59, `anthropic_provider.py` +75, `limits.py` 158 dòng mới, `registry.py` +21, `tests/test_ai_openai_gemini.py` 1 kỳ vọng), file test Soi Lỗi (524 dòng), thống kê 3 file test Thợ Máy (56 hàm, `ids=` 29 chỗ); phiếu, hai báo cáo, ghi chú bàn giao, điều kiện LC-T141-9/-12/-13, LC-T140-2, **LC-T144-4** (biên bản Lá Chắn T-144 trên `team/T-144`, chưa vào `main`), quyết định Chỉ Huy 03/12. **Chỉ đọc; không sửa mã; không gọi AI thật** (socket bị chặn trong mọi thử độc lập; bộ chặn mạng của `conftest` trong pytest); test chỉ chạy trong `wt-T-148` và một worktree tạm trong thư mục nháp (cây gộp thử), không chạy trong thư mục app |
| Ngày | 2026-12-03 (giao ≈ 13:10; xong 15:50, +07, giờ máy) |
| Máy | Windows 11 Pro 10.0.26300, Python 3.12.15, uv 0.13.4; `anthropic` 1.13.0, `openai` 3.31.0, `google-genai` 2.30.1, `httpx` 0.28.1, `httpx2` 2.13.1, `tenacity` 9.1.4. Lô test mọi nơi gọi lớp AI chạy nền 3 phần, mỗi phần một log; cây gộp thử có `.venv` riêng (`uv sync --frozen`) |
| **Kết luận** | **ĐẠT CÓ ĐIỀU KIỆN**, **gộp `main` được** cùng T-142: `git merge-tree` với `main` `1e6515d`, `team/T-144` `4b8fe56`, `int/T-137-138` **không xung đột**; với `team/T-142` `a9ee007` **đúng 1 khúc** `seo_app/ai/registry.py`, tôi tự gỡ từ dấu xung đột (giữ `image_steps`, `provider_label` của T-142, dòng chữ ký `make_provider` của T-148) ra **trùng từng byte** file gỡ sẵn của Thợ Máy; cây gộp T-148 + T-142 + T-144 + `main`: **2.132 qua, 0 hỏng, 0 bỏ qua, 4 xfail có từ trước** (SL-T026-3 ×2, SL-T028-1 ×2), 1 cảnh báo Pydantic có từ trước, 6 phút 30; 2 ca Soi Lỗi T-148 chờ T-142 chạy và qua; `[auto]` thật của T-144 có mặt; cây gộp không tạo `data/`; `ruff` sạch (commit tạm trong worktree tạm: + T-142 `48c069c`, + T-144 `bd53bd4`, + `main` `62cf7b6`, không push). 0 Nghiêm trọng, 0 Cao, 0 Trung bình, **0 Thấp mới**. Cả 6 trọng tâm đạt: đúng **một** lớp thử lại (đếm ở tầng `HTTPTransport` cả 3 hãng, cả retry ngầm của `google-genai`: chế độ một lần đúng 1 lệnh, chế độ thường như cũ), `kind` đúng nghĩa (429 Gemini theo chi tiết PerDay/PerMinute với thân lỗi thật, `retry_after` trần 120), câu tiếng Việt giữ nguyên trừ câu 429 phút, không chép lời máy chủ, che đủ `cfut_`/`cfat_`/`cfk_`, `[auto]` chịu lỗi theo LC-T144-4, lớp cũ T-026/T-028/T-034 nguyên. 5 lỗi Soi Lỗi đã sửa đúng theo quyết định 03/12; R5 giữ. 4 điều kiện (B.1 → B.4) cho T-149, T-146 và buổi thử thật; 3 khuyến nghị |

## Tóm tắt (cho chủ dự án)

Phiếu này là phần nền cho chế độ tự động: phần mềm nay biết **loại lỗi** khi AI báo lỗi (máy chủ bận, gọi dày quá, hết lượt trong ngày, rớt mạng, khóa sai…), có chế độ **chỉ gửi một lệnh, không tự gọi lại** để lượt chạy tự động tự quyết và đếm đủ, tính **ngày đặt lại hạn mức của Google theo giờ Mỹ**, và đọc mục `[auto]` trong `config/ai.toml`. Chưa có nút mới; các trang đang dùng chạy như cũ. **Gộp được.**

- **Chỉ còn một lớp thử lại.** Tôi dựng máy chủ AI giả và đếm từng lệnh ở tầng thấp nhất của thư viện, cả ba hãng: ở chế độ dành cho lượt chạy tự động, mỗi lần gọi **đúng một lệnh**, không chờ giây nào, kể cả khi máy chủ bảo «thử lại sau 1 giờ». Các trang đang dùng vẫn tự thử lại như trước (Gemini 3 lệnh, hai hãng kia 4).
- **Lỗi «gọi dày quá» của Gemini miễn phí nay hiểu đúng:** trước đây câu báo của Google có chữ «billing» nên app tưởng hết lượt cả ngày; nay app đọc phần chi tiết của lỗi: Google ghi rõ «theo ngày» mới là hết lượt ngày, còn lại chỉ cần đợi vài giây (Google có gửi số giây, app chặn trần 120 giây). Tôi thử với đúng khuôn lỗi người dùng dán trên diễn đàn Google.
- **Không lộ gì:** câu báo không chép lời máy chủ; mã truy cập ba dạng của Cloudflare (`cfut_`, `cfat_`, `cfk_`) nếu lỡ lọt vào câu báo đều bị che; khóa API không lọt vào câu báo ở mọi tình huống lỗi tôi thử.
- **Ghi sai `[auto]`** (chữ thay số, số âm, số dài hàng trăm chữ số, file hỏng) không làm app dừng: dùng mặc định (6 giây, không giới hạn số lần) kèm câu nhắc cố định, không chép chữ trong file.
- **Việc của anh/chị:** không có ngay. Buổi thử AI thật (đã có trong thiết kế T-141) sẽ chép lại một lỗi 429 thật của Google để đối chiếu khuôn (điều kiện B.2).

## Kết quả theo trọng tâm Chỉ Huy giao

### 1. Một lớp thử lại thật — **đạt**

- **Cách đếm (độc lập với Thợ Máy và Soi Lỗi):** thay `httpx.HTTPTransport.handle_request` (Gemini) và `httpx2.HTTPTransport.handle_request` (OpenAI, Anthropic) trên lớp, không truyền `http_client`; thư viện tự dựng client với đúng tham số app truyền; `time.sleep` ghi lại số giây định chờ; socket bị chặn. Mọi lần gọi lại ở tầng trên (tenacity của `google-genai`, vòng thử lại của SDK, header `retry-after`) đều bị đếm.
- **Kết quả** (7 tình huống × 3 hãng × 2 chế độ, bảng ở «Thử độc lập»): chế độ một lần **đúng 1 lệnh, 0 giây ngủ** ở 503, 429 kèm `retry-after: 3600`, 408, 529, quá giờ đọc, không nối được; thành công 1 lệnh. Chế độ thường như cũ: Gemini 3 lệnh (tenacity, `HttpRetryOptions(attempts=3)`), OpenAI và Anthropic 4 (riêng OpenAI với `retry-after: 3600` thôi thử lại: 1 lệnh; Anthropic ngủ 3 × 3600 giây, có từ trước, G-1 của Soi Lỗi).
- Mã: `GeminiProvider(single_attempt=True)` → `HttpRetryOptions(attempts=1)`; OpenAI, Anthropic → `max_retries=0`; `make_provider(..., single_attempt=True)` và `AIRouter(single_attempt=True)` nối đúng (router chế độ thường gọi `make_provider(hãng, settings)` y như cũ nên test cũ thay hàm 2 tham số vẫn chạy). Router trong thử độc lập: 1 lệnh, `single_attempt=True`.
- **Lệnh phụ do chính app gửi** (bỏ `thinking_config`/`reasoning` khi 400, tìm web hai lượt ở Gemini đời cũ, `pause_turn` đọc tiếp tới 4 lượt) vẫn gửi ở chế độ một lần: không phải thư viện thử lại, nhưng sổ đếm theo lần gọi `generate` sẽ thiếu 1 tới 4 lệnh (Soi Lỗi đã ghim số bằng test). **Điều kiện B.1** cho T-149.

### 2. `kind` đúng nghĩa; 429 PerDay vs PerMinute với thân lỗi thật; `retry_after` có trần — **đạt**

- `status_kind` chỉ đọc số (`bool` loại); 500/502/503/504/529 → `busy`, 429 → `rate`, 408 → `timeout`, 401 → `auth`, 403/404 → `model`, 400 → `bad_request`, khác → `other`; Gemini thêm trạng thái chuỗi cố định `INTERNAL`/`UNAVAILABLE`/`DEADLINE_EXCEEDED` → `busy`; Anthropic lỗi giữa luồng SSE (mã 200) đọc `error.type` cố định: `overloaded_error`, `api_error` → `busy`, `rate_limit_error` → `rate`, loại lạ → `other` (thử độc lập 6 loại). Quá giờ → `timeout` (kể cả `APITimeoutError` của Anthropic, câu giữ như cũ), mất mạng → `network`, dữ liệu lạ → `shape`, bị chặn → `refusal`, `TokenLimitError.kind = "token_limit"`, tên loại lạ → `ValueError` lúc dựng.
- **429 Gemini theo khuôn thật** (thử độc lập 13 ca, máy chủ giả trả JSON đúng khuôn `google.rpc`): «PerMinute» + câu «billing» + `retryDelay "7s"` → `rate`, `retry_after=7`; «PerDay» → `quota_day`; không chi tiết + «billing» → `rate` (quyết định 03/12); không chi tiết + `credit`/`prepayment` → `quota_day` (chữ có từ trước, Thợ Máy để ngỏ: **tôi chấp nhận**, vì câu chung của Google không có hai chữ này và hết tiền trả trước thì thử lại vô ích; chi tiết có mặt thì luôn thắng chữ: thử «PerMinute + credit» → `rate`); «PerDay» ở `quotaMetric` → `quota_day`; `retryDelay "500s"` → 120 (trần); `retryDelay` lạ → `None`; chi tiết không phải list, `violations` không phải dict, phần tử thứ 21 → bỏ qua (về `rate`, hướng an toàn). Đọc có trần 20 phần tử, regex giây ≤ 9 chữ số: không chỗ nào để máy chủ làm app treo hay chép chữ.
- `clamp_retry_after`: 0–120, `10**400` → 120 (so trần trước khi đổi `float`, SL-T148-4), âm/`nan`/`inf`/`bool`/chuỗi → `None`.

### 3. Câu tiếng Việt giữ nguyên trừ câu 429 phút; không chép lời máy chủ; redact đủ — **đạt**

- Diff 933 dòng: mọi dòng `AIError(...)` chỉ **thêm** `kind=`; chữ câu báo không đổi, trừ nhánh 429 của Gemini: câu «Tài khoản Gemini đã hết tiền hoặc hết hạn mức (quota) trong ngày.» giữ cho ca ngày/hết tiền; câu gọi dày đổi «Đợi một phút» → **«đợi ít giây rồi thử lại»** (đúng nghĩa với `retryDelay` vài giây của Google; quyết định 03/12). Soi Lỗi đã so từng byte 109 cặp tình huống–hãng giữa mã cũ và lượt 1; lượt 2 chỉ đổi đúng câu này (R5 bên dưới).
- Thử độc lập: 42 lượt gọi lỗi, 13 ca 429, 6 ca SSE: **0 câu báo** chứa chuỗi đánh dấu của máy chủ hay khóa giả (`str(exc)`); chuỗi máy chủ chỉ còn trong `__cause__` (lỗi gốc của thư viện, như trước T-148; trang chỉ hiện loại lỗi theo T-118). Câu cảnh báo `[auto]` là hằng, không chép chữ file (thử với dấu nhận trong file: 0 lọt).
- Hàm che bí mật (`redact_secrets`) thêm mẫu `cf(?:ut|at|k)_[A-Za-z0-9_\-]{20,}`, không phân biệt hoa thường, che ở đầu câu, dính chữ, trong JSON, đường dẫn, sau `=`; dưới 20 ký tự không che (đúng ý: tài liệu Cloudflare ghi 40 ký tự + mã kiểm). Các mẫu cũ (tiền tố khóa OpenAI và Google, Bearer, tên trường khóa trong JSON, tham số khóa trong địa chỉ) nguyên.

### 4. `[auto]` mặc định + cảnh báo, số dài bất thường — **đạt** (LC-T144-4)

- `load_auto_limits` **không bao giờ ném lỗi**: thiếu file, không UTF-8, sai cú pháp, trùng khóa, lồng 3.000 tầng (`RecursionError` bắt), `[[auto]]`, `auto = 5` → `(6, 0)` + một câu cảnh báo cố định; thiếu mục/thiếu khóa → mặc định không cảnh báo; từng khóa sai (chuỗi, `true`, âm, 601, `nan`, `inf`, `1e400`, số nguyên 401 chữ số, `5.0` cho số lần) → mặc định của khóa đó + cảnh báo riêng (hai khóa sai → 2 cảnh báo); khoảng 0–600 giây (0, 0.5, 600 nhận), 0–100.000 lần; khóa lạ bỏ qua; BOM nhận. Chỉ đọc 2 khóa. `AutoLimits.warnings` không tính khi so (`compare=False`).
- Cảnh báo chỉ có ích khi được hiện: **điều kiện B.4** cho T-146/T-149.
- `pacific_day`, `reset_at_vn`: đòi giờ có múi giờ (`ValueError` nếu không); quanh hai ngày đổi giờ 08/03 và 01/11/2026 đúng 15:00 ↔ 14:00 giờ Việt Nam (thử độc lập 3 mốc; Soi Lỗi quét cả năm bước 15 phút). `seconds_to_wait` thuần, giờ chạy ngược chờ đúng một nhịp.

### 5. Không nới lớp cũ (T-026, T-028, T-034) — **đạt**

- `make_provider(..., single_attempt=True)` vẫn nằm trong `try … except SETUP_ERRORS` (thư viện lệch phiên bản → câu tiếng Việt, T-026); `with ignoring_custom_headers():` vẫn bọc `openai.OpenAI(...)` và `anthropic.Anthropic(...)` ở **cả hai** nhánh `max_retries` (T-028, T-034); Gemini vẫn `debug_config=no_debug_config()`, `base_url` cố định.
- Thử độc lập ở chế độ một lần với `ANTHROPIC_BASE_URL`, `OPENAI_BASE_URL`, `GOOGLE_GEMINI_BASE_URL` trỏ máy lạ, `*_CUSTOM_HEADERS`, `GOOGLE_GENAI_USE_VERTEXAI=true`, `GOOGLE_GENAI_CLIENT_MODE=replay`: lệnh chỉ tới 3 địa chỉ chính thức, 0 header lạ. Test câu lỗi T-026/T-028/T-034 và Soi Lỗi T-019/T-026/T-028/T-034 nằm trong lô nền (**11.760 qua, 0 hỏng** (114 file, 3 phần: 2.710 + 5.763 + 3.287; 1 giờ 26 phút), 8 bỏ qua (6 ca symlink/quyền POSIX/`os.environb` trên Windows có từ trước; 2 ca Soi Lỗi T-148 chờ gộp T-142, đã chạy và qua trên cây gộp), 7 xfail có từ trước (R4-3 ×2, SL-T026-3 ×2, SL-T028-1 ×2, SL-T036-10), 1 cảnh báo Pydantic có từ trước (ca T-028 cố ý đưa luồng hỏng); phần 3 chạy lại trọn sau khi máy khởi động lại (cùng `ec54a6a`, cây sạch); `data/site_index.sqlite` giữ nguyên giờ sửa 19/11 13:45).

### 6. `registry.py` chồng với T-142 (`a9ee007`): gộp thử — **đạt, 1 khúc gỡ tay đã kiểm**

- Phiếu ghi `registry.py` «không được sửa»; Thợ Máy sửa theo lời giao thêm của Chỉ Huy B 19/11 (nối `single_attempt` vào `make_provider`/`AIRouter`), chỉ đổi dòng chữ ký, dòng `return` và lớp `AIRouter` (Soi Lỗi G-5). **Chấp nhận**: phần nối là cần cho T-149, nhỏ, có test ghim (đột biến M16, M17, 3 con ở `registry.py` của Soi Lỗi đều bị bắt).
- `git merge-tree origin/team/T-142 HEAD`: **1 xung đột**, một khúc: T-142 thêm `image_steps`, `provider_label` ngay trên `def make_provider(...)`, T-148 đổi dòng đó. Tôi gỡ bằng script riêng từ dấu xung đột (giữ toàn bộ khúc T-142, thay đúng dòng chữ ký bằng bản T-148) → **trùng từng byte** `T-148-registry-gop-T-142.py` ở thư mục ghi chú chung (Soi Lỗi cũng ra đúng file này). Sau gộp, chặn `cloudflare` của T-142 đứng trước `return cls(..., single_attempt=True)`: `make_provider("cloudflare", …, single_attempt=True)` vẫn báo «chỉ dùng để tạo ảnh» (ca Soi Lỗi chạy trên cây gộp).
- Cây gộp thử trong worktree tạm (T-148 `ec54a6a` + T-142 `a9ee007` + T-144 `4b8fe56` + `main` `1e6515d`, `.venv` riêng): **2.132 qua, 0 hỏng, 0 bỏ qua, 4 xfail có từ trước** (SL-T026-3 ×2, SL-T028-1 ×2), 1 cảnh báo Pydantic có từ trước, 6 phút 30; 2 ca Soi Lỗi T-148 chờ T-142 chạy và qua; `[auto]` thật của T-144 có mặt; cây gộp không tạo `data/`; `ruff` sạch (commit tạm trong worktree tạm: + T-142 `48c069c`, + T-144 `bd53bd4`, + `main` `62cf7b6`, không push).
- **Cách gộp cho Chỉ Huy (B.3):** gộp T-148 và T-142 theo thứ tự nào cũng được; khúc `registry.py` giữ hai hàm T-142 + dòng chữ ký T-148 (so với file gỡ sẵn); sau gộp chạy lại 4 file test T-148, 4 file T-142 và test lõi lớp AI; đồng thời sửa một dòng G-4 (`CloudflareImageError`: `super().__init__(message, kind=kind)`) để tên loại của T-142 cũng qua kiểm của `AIError` (K.1, có thể làm ngay lúc gộp hay ở T-149).

## Lỗi phát hiện

Không lỗi mới (0 Nghiêm trọng, 0 Cao, 0 Trung bình, 0 Thấp). Hai điểm tôi cân nhắc rồi **không xếp lỗi**:

- Nhánh Anthropic «`credit` trong `message` → `quota_day`» đứng trước xét mã lỗi (có từ trước): một lỗi 5xx mà lời máy chủ tình cờ có chữ «credit» sẽ thành `quota_day` (lượt chạy dừng thay vì chờ). Hướng an toàn (dừng), chữ có từ trước, hôm nay app dùng Gemini → ghi nhận.
- `PersonalInfoError(AIError)` là `@dataclass(frozen=True)`: không nhận `kind`, luôn `other` (đúng: chờ người dùng, không thử lại); phiếu sau muốn đặt `kind` cho lỗi tầng nội dung thì không dùng được `self.kind = …` trên lớp này → ghi nhận cho T-149.

## Đánh giá lỗi, ghi nhận của Soi Lỗi; quyết định Chỉ Huy 03/12; R5

| Mục | Mức SL | Đánh giá Lá Chắn |
|---|---|---|
| SL-T148-5: 429 thật của Gemini có «billing» cả khi chỉ vượt hạn mức theo phút; phiếu bảo «billing → `quota_day`» | Trung bình (đặc tả) | **Đồng ý mức và đồng ý cách sửa** theo quyết định 03/12: xét chi tiết `QuotaFailure`/`RetryInfo` **trước** mọi chữ; «PerDay» → `quota_day`; còn lại `rate` kèm `retry_after`; bỏ hằng `READ_QUOTA_DETAILS`. Đây là đổi LC-T141-13 («tới khi thấy khuôn thật, 429 là `rate`» → đọc chi tiết ngay theo khuôn người dùng dán): **tôi chấp nhận**, vì khuôn `google.rpc.QuotaFailure`/`RetryInfo` là khuôn chuẩn của Google API, hai bài trên diễn đàn khớp, và hướng sai (nếu khuôn thật khác) chỉ làm 429 ngày thành `rate` (lượt chạy thử lại tới trần rồi dừng), không mở lối nào. Buổi thử thật vẫn chép khuôn (B.2) |
| SL-T148-1: Anthropic lỗi giữa luồng SSE (mã 200) ra `other` | Thấp | Đồng ý; đã sửa đúng (`_STREAM_ERROR_KINDS`, chuỗi cố định; thử độc lập 6 loại) |
| SL-T148-2: chỉ che `cfut_` | Thấp | Đồng ý; đã sửa (`cfut_`/`cfat_`/`cfk_`). **LC-T140-2 cập nhật** theo: mẫu che là `cf(?:ut\|at\|k)_[A-Za-z0-9_\-]{20,}` |
| SL-T148-3: lệch LC-T144-4 (`[auto]` sai giá trị ném lỗi; khoảng 1–120; lời `tomllib`) | Thấp (cần chốt) | Chỉ Huy chốt theo LC-T144-4; đã sửa đúng cả ba ý (mặc định + cảnh báo cố định, khoảng 0–600, không chép lời `tomllib`), thử độc lập 20 ca |
| SL-T148-4: số nguyên rất lớn → `OverflowError` | Thấp | Đồng ý; đã sửa ở cả `clamp_retry_after` lẫn `_seconds`/`_requests_per_day` (so khoảng trước khi đổi `float`) |
| G-1: SDK `anthropic` chờ `retry-after` không trần ở chế độ thường (3 × 3600 giây) | ghi nhận | Có từ trước, chỉ các trang đang có, hôm nay dùng Gemini. Thử độc lập xác nhận (ngủ `[3600, 3600, 3600]`). **K.2**: khi quay lại Claude, phiếu chặn trần (hoặc trang cũng dùng chế độ một lần + thử lại trong app) |
| G-2: lệnh phụ của app làm sổ đếm theo `generate` thiếu 1–4 | ghi nhận | **Thành điều kiện B.1** (T-149) |
| G-3: `retry_after` chỉ có ở Gemini; OpenAI/Anthropic `rate` chờ mặc định; `pause_turn` là `timeout` → tới 10 lệnh Claude | ghi nhận | Ghi nhận cho T-149: trần thử lại theo bảng 2.4 là của lượt chạy; hôm nay không dùng Claude |
| G-4: `CloudflareImageError` đặt `self.kind` thẳng, không qua kiểm tên | ghi nhận | **K.1**: một dòng `super().__init__(message, kind=kind)` lúc gộp hay ở T-149 |
| G-5: `registry.py` ngoài danh sách được sửa | ghi nhận | Chấp nhận (trọng tâm 6) |

**R5:** Soi Lỗi `56344fd` chỉ thêm test và báo cáo. Lượt 2: `test_soi_loi_t148.py` **chỉ gỡ 6 dấu `xfail(strict=True)`** (16 ca SL-T148-1 → -5), thân ca không đổi; `test_ai_openai_gemini.py` đổi **một** kỳ vọng (429 câu «billing» không chi tiết: «hết tiền» → «giới hạn số lần gọi») đúng quyết định 03/12, điều bảo vệ (câu tiếng Việt cố định, không chép lời máy chủ) giữ; `test_t148_loai_loi.py`, `test_t148_gioi_han.py` (test của chính phiếu, lượt 1) đổi kỳ vọng từ «ném `AIError`» sang «mặc định + cảnh báo» theo LC-T144-4, bỏ ca ghim hằng `READ_QUOTA_DETAILS` (hằng đã bỏ), thêm 6 ca thân 429 thật — bảng R5 của Thợ Máy đủ và đúng. Đạt R5.

## Thử độc lập (Fable)

Kịch bản `probe_lc148.py` (scratchpad, ngoài repo), chạy trong `wt-T-148`, socket bị chặn, `HTTPTransport.handle_request` của `httpx`/`httpx2` bị thay, `time.sleep` ghi lại.

| Máy chủ giả trả | Gemini thường / một lần | OpenAI | Anthropic |
|---|---|---|---|
| 503 | 3 (ngủ 2 lần) / **1** `busy` | 4 (ngủ 3) / **1** `busy` | 4 (ngủ 3) / **1** `busy` |
| 429 + `retry-after: 3600` | 3 / **1** `rate` | 1 / **1** `rate` | 4 (ngủ 3 × 3600 s) / **1** `rate` |
| 408 | 3 / **1** `timeout` | 4 / **1** `timeout` | 4 / **1** `timeout` |
| 529 | 1 / 1 `busy` | 4 / **1** `busy` | 4 / **1** `busy` |
| Quá giờ đọc (`ReadTimeout`) | 3 / **1** `timeout` | 4 / **1** `timeout` | 4 / **1** `timeout` |
| Không nối được (`ConnectError`) | 3 / **1** `network` | 4 / **1** `network` | 4 / **1** `network` |
| Trả lời đúng | 1 / 1 | 1 / 1 | 1 / 1 |

Ở chế độ một lần: 0 lần ngủ ở mọi ca; `str(exc)` không chứa chuỗi máy chủ hay khóa giả ở cả 42 lượt.

| Ca khác | Kết quả |
|---|---|
| Gemini 429, 13 khuôn (PerMinute/PerDay/không chi tiết/`credit`/`quotaMetric`/trần/lạ/thứ 21/không phải list) | Đúng như trọng tâm 2; mỗi ca 1 lệnh; 0 lọt chữ |
| Anthropic SSE `error`: `overloaded_error`, `api_error`, `rate_limit_error`, `invalid_request_error`, `authentication_error`, loại lạ | `busy`, `busy`, `rate`, `other`, `other`, `other`; câu cố định «Anthropic báo lỗi 200…»; 1 lệnh |
| Biến môi trường đổi đường gọi/header/Vertex/replay, chế độ một lần, 3 hãng | Chỉ tới `generativelanguage.googleapis.com`, `api.openai.com`, `api.anthropic.com`; 0 header lạ |
| `clamp_retry_after` 12 giá trị; `duration_seconds` 10 dạng; `quota_details` không bọc/bọc/sai kiểu | Đúng (trần 120; `"7"`, `"7 s"`, 10 chữ số, âm → `None`) |
| `redact_secrets` 12 chuỗi | Che 3 tiền tố Cloudflare (≥ 20 ký tự, cả dính chữ), giữ mẫu cũ |
| `AIError`: tên loại lạ → `ValueError`; mặc định `other`; `TokenLimitError` `token_limit`; `retry_after="5"` → `None`; pickle/copy giữ `kind` | Đúng |
| `[auto]` 20 ca (file thiếu, không UTF-8, lồng 3.000 tầng, trùng khóa, sai cú pháp, `[[auto]]`, `auto = 5`, thiếu mục, hai khóa sai, 0/0.5/600, 601, `inf`, `nan`, `1e400`, 401 chữ số, `true`, `5.0`, khóa lạ, BOM, đúng) | Không ném lỗi; mặc định + cảnh báo đúng từng khóa; 0 câu chép dấu nhận trong file |
| `pacific_day` giờ không múi giờ; `reset_at_vn` 08/03 14:30, 15:30 và 01/11 14:30 giờ VN | `ValueError`; 08/03 15:00 → 09/03 14:00 → 02/11 15:00 |
| Provider chế độ một lần trong `threading.Thread`; `AIRouter(single_attempt=True)` | 1 lệnh, `busy`, luồng xong |

## Danh sách kiểm tra (phiếu T-148 và điều kiện Lá Chắn)

| # | Mục | Mã | Test ghim |
|---|---|---|---|
| 1 | `AIError.kind` 12 tên cố định, mặc định `other`; `TokenLimitError` `token_limit`; câu và test cũ không đổi | ✓ `base.py` | ✓ (đột biến M1, bỏ kiểm tên) |
| 2 | Phân loại 3 hãng chỉ từ `code`, `status`, chuỗi cố định | ✓ | ✓ Gemini 25, OpenAI 22, Anthropic 25 ca; Soi Lỗi 36 ca tầng cuối |
| 3 | `quota_day` theo chi tiết (quyết định 03/12), `retry_after` trần 120, không chép chữ | ✓ | ✓ 6 ca thân thật, trần 11 ca |
| 4 | Một lớp thử lại: Gemini `attempts=1`, OpenAI/Anthropic `max_retries=0`, mặc định như cũ; router | ✓ | ✓ Thợ Máy (client giả), Soi Lỗi (tầng `HTTPTransport`, 36 + 24 + 15 ca) |
| 5 | `limits.py`: `[auto]` chịu lỗi (LC-T144-4), `pacific_day`, `reset_at_vn`, `seconds_to_wait`, `daily_limit_reached` | ✓ | ✓ 16 hàm Thợ Máy; Soi Lỗi quét cả năm 2026 |
| 6 | `redact_secrets` `cfut_` (+ `cfat_`, `cfk_`) | ✓ | ✓ 7 + 7 ca |
| 7 | Không `streamlit`; chạy trong `Thread` | ✓ (grep 6 file: 0 `streamlit`/`logging`/`print`) | ✓ 8 ca |
| 8 | Test đủ nhánh; `ids=` ngắn; chạy lại test câu lỗi có sẵn | ✓ (`ids=` 29 chỗ Thợ Máy, 11 Soi Lỗi) | ✓ lô 103–119 file của Thợ Máy, Soi Lỗi; lô Lá Chắn **11.760 qua, 0 hỏng** (114 file, 3 phần: 2.710 + 5.763 + 3.287; 1 giờ 26 phút), 8 bỏ qua (6 ca symlink/quyền POSIX/`os.environb` trên Windows có từ trước; 2 ca Soi Lỗi T-148 chờ gộp T-142, đã chạy và qua trên cây gộp), 7 xfail có từ trước (R4-3 ×2, SL-T026-3 ×2, SL-T028-1 ×2, SL-T036-10), 1 cảnh báo Pydantic có từ trước (ca T-028 cố ý đưa luồng hỏng); phần 3 chạy lại trọn sau khi máy khởi động lại (cùng `ec54a6a`, cây sạch); `data/site_index.sqlite` giữ nguyên giờ sửa 19/11 13:45 |
| LC-T141-9 | Không `streamlit`, luồng thường | ✓ | ✓ |
| LC-T141-12 | Một lớp thử lại | ✓ | ✓ (+ thử độc lập) |
| LC-T141-13 | `kind` từ `code`/`status`; `quota_day`; `retryDelay` trần 120; S2 | ✓ (đổi phần «tắt tới buổi thử» theo quyết định 03/12, chấp nhận) | ✓ |
| LC-T140-2 | `cfut_` (cập nhật: 3 tiền tố) | ✓ | ✓ |
| LC-T144-4 | `[auto]` chịu lỗi, 6 và 0, câu cố định, chỉ 2 khóa | ✓ | ✓ 8 ca Soi Lỗi, 25 ca Thợ Máy |
| S2, A2 | Không chép lời máy chủ, không lộ khóa; không thêm công cụ AI | ✓ | ✓ |

## Kết quả công cụ quét

| Công cụ | Kết quả |
|---|---|
| `uv run ruff check .` | sạch |
| `bandit` (PYTHONUTF8=1) 6 file mã | No issues identified (0/0/0) |
| `detect-secrets` (PYTHONUTF8=1, mồi trong cây bắt được) 6 file mã + 5 file test + 2 báo cáo + biên bản này | chỉ 2 chỗ **có từ trước** (`base.py:31` chú thích «người-dùng:mật-khẩu@»; `test_ai_openai_gemini.py:31-32` khóa giả 14/10); mồi `AWS Access Key` bị bắt |
| Ký tự ẩn (Cf), điều khiển, CR, NFC trong 10 file đổi | 0 / 0 / 0 / NFC |
| `grep` `import streamlit|logging|print(` trong 6 file phiếu | 0 |
| `git merge-tree`: `main` `1e6515d`, `team/T-144`, `int/T-137-138` | không xung đột |
| `git merge-tree` `team/T-142` `a9ee007` | 1 khúc `registry.py`, gỡ trùng byte file gỡ sẵn |
| Cây gộp thử T-148 + T-142 + T-144 + `main` (worktree tạm, `.venv` riêng): ruff + pytest T-148/T-142/T-144/lõi AI/trang | **2.132 qua, 0 hỏng, 0 bỏ qua, 4 xfail có từ trước** (SL-T026-3 ×2, SL-T028-1 ×2), 1 cảnh báo Pydantic có từ trước, 6 phút 30; 2 ca Soi Lỗi T-148 chờ T-142 chạy và qua; `[auto]` thật của T-144 có mặt; cây gộp không tạo `data/`; `ruff` sạch (commit tạm trong worktree tạm: + T-142 `48c069c`, + T-144 `bd53bd4`, + `main` `62cf7b6`, không push) |
| Lô test nền trong `wt-T-148`, 3 phần: mọi file test nhắc `seo_app.ai`, `AIError`, `make_provider`, `AIRouter`, `redact_secrets`, `TokenLimitError`, `load_ai_config`, AI giả, `AppTest` | **11.760 qua, 0 hỏng** (114 file, 3 phần: 2.710 + 5.763 + 3.287; 1 giờ 26 phút), 8 bỏ qua (6 ca symlink/quyền POSIX/`os.environb` trên Windows có từ trước; 2 ca Soi Lỗi T-148 chờ gộp T-142, đã chạy và qua trên cây gộp), 7 xfail có từ trước (R4-3 ×2, SL-T026-3 ×2, SL-T028-1 ×2, SL-T036-10), 1 cảnh báo Pydantic có từ trước (ca T-028 cố ý đưa luồng hỏng); phần 3 chạy lại trọn sau khi máy khởi động lại (cùng `ec54a6a`, cây sạch); `data/site_index.sqlite` giữ nguyên giờ sửa 19/11 13:45 |
| `data/` của worktree | chỉ `data/site_index.sqlite` (19/11 13:45, do test cũ ghi; nhánh tách trước fixture T-138, có fixture sau khi gộp `main`); không đụng thư mục app |

## Ghi nhận (không xếp lỗi)

- `seo_app/env_file.py` (nút «Kiểm tra khóa» ở Cài đặt) vẫn câu «Gemini đang giới hạn số lần gọi. Đợi một phút rồi thử lại.»: ngoài phạm vi phiếu, không sai, chỉ lệch chữ với câu mới của Soạn bài. K.3.
- Lệnh phụ của app (trọng tâm 1) và `retry_after` chỉ có ở Gemini: T-149 (B.1, G-3).
- Lỗi tầng nội dung (bài rỗng, alt sai khuôn, `ContentRulesError`, `PersonalInfoError`) là `other`: đúng hướng «dừng, báo người dùng»; `PersonalInfoError` là dataclass đông cứng (xem «Lỗi phát hiện»).
- Chuỗi máy chủ còn trong `__cause__` của `AIError` (lỗi gốc thư viện), như mọi lỗi AI trước T-148; trang chỉ hiện loại lỗi (T-118), câu báo `str(exc)` sạch. Lượt chạy T-149 khi ghi sổ việc/ghi chú phải ghi `str(exc)` (hay `redact_secrets(...)`), không ghi `repr`/traceback.
- `quota_details` bỏ phần tử sau thứ 20: 429 ngày có hơn 20 chi tiết rác sẽ thành `rate` (hướng an toàn, kém chính xác câu báo).
- Nhánh tách từ `ddcd23c`, chưa có fixture T-138 chuyển kho sang thư mục tạm, nên test cũ ghi `data/site_index.sqlite` trong worktree (không phải app); sau khi gộp `main` hết.
- Thợ Máy để lại trong ghi chú bàn giao: docstring/hằng không dùng không có; file gỡ sẵn `T-148-registry-gop-T-142.py` chỉ đúng khi T-142 không đổi `registry.py` sau `035c598` (đã đúng với `a9ee007`).

## Điều kiện (ĐẠT CÓ ĐIỀU KIỆN)

| Mã | Điều kiện | Ở đâu |
|---|---|---|
| **B.1** | **Sổ đếm theo lệnh thật** (LC-T141-12, G-2): T-149 đếm bằng móc «trước mỗi request» ở provider (hay cộng đúng số lệnh phụ đã ghim: thinking +1, reasoning +1, tìm web đời cũ +1, `pause_turn` +4), để trần `[auto]` và hạn mức ngày của Google không bị vượt ngầm; test đếm trên cây gộp. Lỗi `rate` không có `retry_after` (OpenAI, Anthropic, Gemini không chi tiết) chờ mặc định có trần; `quota_day` dừng tới `reset_at_vn`, không thử lại | T-149 |
| **B.2** | **Buổi thử AI thật** (T-141 7.4.2) chép lại **một lỗi 429 thật** của Gemini (không cố tạo hết lượt ngày): đối chiếu khuôn `QuotaFailure`/`RetryInfo` với `quota_details`; khác khuôn thì sửa trước khi bật lượt chạy tự động cho bài thật. Lá Chắn đọc kết quả | Trước khi bật chế độ tự động |
| **B.3** | **Gộp T-148 cùng T-142:** gỡ khúc `registry.py` như trọng tâm 6 (so với file gỡ sẵn); sau gộp chạy lại 4 file test T-148, 4 file T-142 (trong đó 2 ca Soi Lỗi T-148 chờ T-142 phải chạy và qua) và test lõi lớp AI; `ruff` sạch | Chỉ Huy, lúc gộp `main` |
| **B.4** | **Hiện cảnh báo `[auto]`**: `AutoLimits.warnings` phải được hiện ở trang Cài đặt (T-146) và ghi vào ghi chú lượt chạy (T-149), để giá trị sai không bị âm thầm thay bằng mặc định (LC-T144-4 đòi «câu báo cố định») | T-146, T-149 |
| K.1 (khuyến nghị) | `CloudflareImageError.__init__` → `super().__init__(message, kind=kind)` (G-4), một dòng, lúc gộp hay ở T-149; test T-142 chạy lại | Lúc gộp / T-149 |
| K.2 (khuyến nghị) | Khi quay lại Claude cho các trang: chặn trần chờ `retry-after` của SDK `anthropic` (G-1: 3 × 3600 giây ở chế độ thường), ví dụ trang cũng dùng chế độ một lần + thử lại có trần trong app | Phiếu sau, trước khi dùng Claude |
| K.3 (khuyến nghị) | Đổi câu 429 Gemini ở `env_file.py` («Đợi một phút») cho khớp câu mới; sổ rủi ro một dòng: 429 ngày có hơn 20 chi tiết sẽ hiện như gọi dày | Phiếu dọn |

Xong: 15:50 (giờ máy). Commit chỉ biên bản này trên `team/T-148`.
