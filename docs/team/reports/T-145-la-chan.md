# Biên bản Lá Chắn T-145 (đầy đủ) · Việc AI chữ ảnh cả bài, khuôn prompt ảnh, khuôn nháp 4 (phiếu D)

| Mục | Nội dung |
|---|---|
| Agent | Lá Chắn (`la-chan`) · model: **Claude Fable 5.1** (`claude-fable-5-1`; kiểm dòng «You are powered by» của chính lượt này trước khi viết) |
| Phiếu | [T-145](../tickets/T-145-chu-anh-khuon-prompt-khuon-nhap-4.md) · Thợ Máy [T-145-tho-may.md](T-145-tho-may.md) (`062dd3c`, lượt 2 `c547c1e`, `efac531`) · Soi Lỗi [T-145-soi-loi.md](T-145-soi-loi.md) (`c94fda7` ĐẠT CÓ ĐIỀU KIỆN; lượt 2 `00b2478` ĐẠT) |
| Nhánh | `team/T-145` tại `00b2478`, gốc `int/dot-1` `bcfca4d` (`main` `52453ed` chỉ khác gốc ở tài liệu); worktree `wt-T-145` |
| Ngày | 2026-12-29, bắt đầu 17:20, kết thúc 17:44 (+07:00, theo lệnh `date`) |
| Mức kiểm | **Đầy đủ** (đụng `save` của kho nháp): đọc diff 4 module và 9 file test, hai báo cáo cả lượt 2, điều kiện cũ (LC-T140-9, -10, -13, -20; LC-T141-4, -11, -17, -18, -19; LC-T144-5; LC-T153-1 → -6; B.4 T-142); ca tấn công độc lập; test T-145 và nơi gọi kho nháp; `detect-secrets`, `bandit`, `pip-audit` |
| Kết luận | **ĐẠT CÓ ĐIỀU KIỆN** — **gộp được**, không lỗi nào phải sửa trước khi gộp. 0 Nghiêm trọng, 0 Cao, **1 Trung bình** (LC-T145-1: alt AI viết cho ảnh có số điện thoại vẫn qua), còn lại Thấp. 12 điều kiện, ghi rõ phiếu làm (mục 8) |

## Tóm tắt (cho chủ dự án)

- **Chữ mô tả ảnh gửi đi vẽ được kiểm chặt trong phần mềm.** Tôi thử 31 cách sửa câu mô tả trong file nháp (chữ số dạng lạ, chữ giả tiếng Anh, ký tự vô hình, đảo hướng, ngoặc kép, từ dễ làm máy vẽ chữ, link, tên xưởng, tên quận có dấu và không dấu, bỏ đuôi an toàn, quá dài…): cả 31 bị chặn, không câu nào được gửi. Câu an toàn phần mềm tự gắn đúng từng chữ bản tôi đã duyệt ở T-153; xóa hay sửa file cấu hình không bỏ được.
- **Dòng tóm tắt, alt, chú thích tiếng Việt không bao giờ sang Cloudflare:** Soi Lỗi đã thử tới máy chủ giả, thân lệnh chỉ có hai ô «prompt» và «steps».
- **Chữ từ bài vào AI vẫn chỉ là dữ liệu:** mỗi chỗ ảnh nằm trong khung riêng; 7 cách viết thẻ giả của tôi đều bị vô hiệu; AI không xem ảnh nào, không tìm web.
- **File nháp:** nháp cũ mở bình thường; hai tab (hay lượt chạy tự động và tab) cùng lưu một bài thì tab sau bị chặn, không ghi đè; trạng thái «đang gửi / đã gửi» không bị đụng. **Lưu ý khi quay về bản 1.0:** nháp soạn bằng bản mới sẽ báo «bị hỏng» nhưng không hỏng, đừng bấm Xóa; cài lại bản mới là mở được (Thư Ký ghi vào tài liệu, điều kiện 7).
- **Một lỗi cần sửa trước khi nối vào chế độ tự động:** AI viết alt cho ảnh thật mà có số điện thoại (ví dụ bịa «Cửa cuốn nhà chị Lan 0909 123 456») thì phần mềm hiện vẫn giữ nguyên; alt lên website công khai. Phải để trống chỗ đó, bạn tự viết. Lỗi mức Trung bình, sửa nhỏ (điều kiện 1).
- **Thư viện ảnh Pillow có một khuyến cáo mới** (chưa có bản vá): chỉ ảnh hưởng một phép tính phần mềm không dùng, không cần làm gì ngay; ghi sổ rủi ro, nâng khi có bản vá (điều kiện 11).

## 1. Phạm vi và cách kiểm

- Đọc: diff `bcfca4d..00b2478` (`seo_app/images/prompt.py` mới 810 dòng; `seo_app/content/models.py` +106; `seo_app/content/workflow.py` +125; `seo_app/storage/drafts.py` +352; 3 file test mới của Thợ Máy, 1 của Soi Lỗi; 6 file test cũ chỉ đổi số khuôn 3 → 4, khuôn lạ 4 → 5, đúng 15 dòng, R5 Chỉ Huy B đã duyệt). `config/**`, `app/**`, `prompts.py`, `pyproject.toml`, `uv.lock` không đổi.
- Grep `T-145` trong biên bản Lá Chắn mọi nhánh `team/`, `int/`: chỉ các điều kiện đã biết (LC-T144-5; LC-T153-1 → -6; B.4 của T-142). Không điều kiện lạ.
- Ca tấn công độc lập `probe_t145.py` (thư mục ghi chú chung `T-145-la-chan-scripts/`): 31 cách sửa prompt trong nháp; 9 biến thể từ cấm; lựa chọn ngoài danh sách qua `model_construct` (bỏ qua kiểm pydantic); ca dài nhất; trường quá trần; `clean_summary`; 7 thẻ khung giả ở mô tả chỗ ảnh; kết quả AI có chỗ lạ, chỗ trùng, chỗ thật kèm prompt; kho nháp (so giờ khớp, lệch, giờ không múi giờ, cùng thời điểm khác múi giờ, nháp đã xóa, khuôn 3 mở lên 4, phần `auto` sai từ file, `DraftGap` link chưa ngắt, `need` có số điện thoại, `steps=True`, ảnh AI mang mã công trình). Kết quả: **1 lỗi** (mục 6.1), còn lại đúng.
- Test (nền, log `D:/ProMetal-ToolSEO/test-logs/T-145-la-chan-*.log`, `--basetemp` riêng): phần 1 (4 file T-145): **524 qua, 3 `xfail` đúng như khai báo** (SL-T145-2 ×1, SL-T145-3 ×2); phần 2 (nơi gọi kho nháp T-086, T-089, T-092, T-130, T-136, T-137, 6 file R5, test T-142): 1.386 qua, 0 hỏng, 9 bỏ qua (skipif có sẵn), 19 phút 39 giây (20 file: T-086, T-089, T-092, T-130, T-136, T-137, 6 file R5, 4 file T-142). Soi Lỗi 13.030 và Thợ Máy 14.036 ca trước đó: không lặp lại.
- Quét (`security.md` mục 5, `uv` 0.13.4): `detect-secrets` (`PYTHONUTF8=1`, bản sao 10 file + mồi) chỉ bắt mồi; `bandit` 4 module: 3 dòng, không dòng nào mới (mục 6.2); `pip-audit` trên `uv export` (68 gói): **1 khuyến cáo** Pillow 13.0.0 (mục 6.3), có từ trước, không do phiếu này.
- Không gọi AI, Cloudflare, Google, WordPress thật; không chạy trong thư mục app thật; không sửa mã.

## 2. Trọng tâm 1 · Dữ liệu rời máy

| Điểm | Kết quả |
|---|---|
| Cửa duy nhất tới Cloudflare | Trên nhánh **không có** chỗ nào gọi `CloudflareImageClient.generate` (grep `seo_app/`, `app/`): T-149 mới nối. `check_final_prompt` là hàm T-149 phải gọi ngay trước `generate` (LC-T145-2) |
| `check_final_prompt` | Thứ tự: khung của mã (`prompt_body`: đúng kiểu ảnh + mệnh đề đầu ở đầu, một trong hai đuôi đã duyệt ở cuối, thân không rỗng) → ≤ 900 → `prompt_problem`. Trả đúng chuỗi, không sửa ngầm. 31/31 ca sửa tay của tôi bị chặn với mã lý do đúng; Soi Lỗi 37 cách, máy chủ giả nhận 0 lệnh |
| `prompt_problem` | Danh sách **cho phép** ký tự (chữ Latinh không dấu, dấu cách, `, . ; : ' ( ) - / &`, nháy đơn cong, gạch dài): chặt hơn LC-T140-9 (chữ có dấu, Kirin, dấu tổ hợp, NBSP, ngoặc kép đều bị chặn); ký tự Cc, Cf, Cs, Co, Cn, Zl, Zp và «mặc định bỏ qua» (`IGNORABLE_NOT_CF`) → `hidden`; mọi loại chữ số Unicode (Nd, Nl, No: số toàn chiều rộng, số La Mã, số mũ) → `digit`; `has_link`, `personal_info`; «Pro-Metal», «prometal», «suachuacuasat»; tên quận, tỉnh, thành phố và tên gọi khác (`AREAS` + `_AREA_ALIASES`, so không dấu, viết rời hay dính); từ cấm so cả từ kèm số nhiều, quá khứ |
| Ngân sách | Trường tự do: 80/60/80/3×40/60/30 (trần trong mã, không trong khuôn); phần tự do ≤ 600 (cách tính của LC-T153-4); cả prompt ≤ 900; ca dài nhất đo được 867 |
| `summary_vi` | `clean_summary`: lọc như alt, ≤ 140, có link, email, số điện thoại (dò trên chữ gốc và chữ đã lọc) → rỗng; chỉ nằm trong `SlotText`, không bao giờ ghép vào prompt; LC-T153-3 có test đi hết đường tới client T-142 với máy chủ giả (Soi Lỗi): thân JSON đúng `{prompt, steps}` |
| Prompt trong nháp (`DraftImage.prompt`, `history[].prompt`) | Lọc `_clean_prompt` (bỏ điều khiển, vô hình), ≤ 2048 khi lưu; **không** là chốt gửi: chốt gửi là `check_final_prompt` ở ≤ 900 (đúng thiết kế: nháp là dữ liệu chưa tin cậy) |
| B.4 lớp 2 (`cloudflare_images.check_prompt`) | **Đồng ý để sang T-149** như Soi Lỗi: chưa có đường gọi; lớp 1 chặt hơn lớp 2; `cloudflare_images.py` ngoài phạm vi phiếu. Ba điều kiện của Soi Lỗi ghi thành LC-T145-2 |

## 3. Trọng tâm 2 · Dữ liệu vào lời dặn AI

- **Đầu vào** (`ImageSlot`, `check_slots`): chỉ tiêu đề mục (≤ 200), mô tả chỗ cần ảnh (≤ 300), hạng mục và giai đoạn **đã khớp danh sách cố định** (`match_category`, `match_phase`; giá trị lạ bị bỏ). Không có ô cho tên thư mục, tên file, khu vực, mã công trình, chữ của khách (LC-T140-10). Chữ qua `clean_alt_text` (một dòng) rồi `_neutralize` của lời dặn bài (NFKC, bỏ Cf, vô hiệu thẻ khung chung) rồi vô hiệu thêm `<cho_anh…>` mọi kiểu viết. 7 ca thẻ giả của tôi (đóng khung, toàn chiều rộng, ký tự rộng 0, chữ hoa, dấu cách, khung số khác, khung `chat_lieu_that`): đúng một cặp thẻ thật, không thẻ sống trong dữ liệu. Soi Lỗi: thêm thực thể HTML, thẻ giả số 9.
- **Lời dặn hệ thống** (`IMAGE_TEXT_SYSTEM`, `FRAME_RULE`, `ALT_PRIVATE_RULE`) nằm trong mã, đúng chữ bàn giao T-153; luật và ví dụ `[image_prompt]`, luật `[alt]` chỉ **nối sau**, có trần (4.000 / 6.000 ký tự), dài quá thì bỏ cả phần bổ sung; ví dụ tốt phải qua `prompt_problem` mới được gửi; mục sai dạng → câu báo cố định, không chép chữ file (LC-T153-1, -5).
- **A2:** `task = replace(task, web_search=False)`; kết quả ép theo khuôn `ImageTexts`; lỗi `shape`, `TokenLimitError` → mọi chỗ của lần gọi trống với mã cố định, không dừng bài; lỗi AI khác ném lên cho lượt chạy (T-148 phân loại).
- **Kết quả AI** (`check_image_texts`): số chỗ lạ bỏ, trùng → `duplicate`, thiếu → `missing`; chỗ ảnh thật không bao giờ nhận prompt hay tóm tắt dù AI viết; alt, chú thích qua `clean_suggestion` (ảnh AI luôn «Minh họa…», «Ảnh minh họa (AI)…» do mã, LC-T140-13). **Thiếu một chốt:** alt, chú thích có số điện thoại, email vẫn qua (mục 6.1).

## 4. Trọng tâm 3 · Kho nháp

- **Khuôn 1, 2, 3 → 4:** `_OLD_SCHEMA_VERSIONS = {1, 2, 3}`; test cũ đi đủ ba khuôn (nháp khuôn 1 thật từ `main`, khuôn 2 giữ băm ảnh đã duyệt, khuôn 3 có kế hoạch và ảnh); ca của tôi: khuôn 3 mở lên 4, `auto` rỗng. Trường mới của `DraftImage` không ghi vào JSON khi trống, nên nháp cũ lưu lại vẫn đúng khuôn cũ cộng số khuôn.
- **`save(expected_saved_at)`:** chỉ khi có giờ (hay `must_exist`) mới mở `BEGIN IMMEDIATE`; đọc `saved_at` và so **trong cùng giao dịch**; nháp không còn → `DraftGoneError` (kiểm trước, nên có giờ nghĩa là có `must_exist`: không tạo lại nháp đã xóa); lệch → `DraftConflictError` (lớp con `DraftError`), không ghi, không thử lại; giờ không múi giờ → `DraftError` trước khi mở kho; so theo thời điểm (khác múi giờ cùng thời điểm vẫn khớp). Câu SQL của `must_exist` không giờ giữ nguyên `SELECT 1` (T-092). Soi Lỗi: 6 luồng cùng ghi, đúng 1 thắng.
- **Không mở đường ghi đè hay gửi trùng:** `save` chỉ ghi bảng `drafts`; trạng thái gửi ở `save_send_state` (so rồi đặt, T-089) và dòng mồ côi (T-130) không đổi một dòng (`git diff` phần đó trống); `INSERT OR REPLACE` như cũ; `_trim_orphan_send_states` như cũ. Ca của tôi: lệch giờ thì bản trong kho vẫn là bản thắng.
- **`AutoState`:** mọi giá trị là mã cố định (`AUTO_STEPS`, `AUTO_STOPS` = loại lỗi AI + `user`, `conflict`, `app_closed`; `AUTO_NOTES`), `attempts` ≤ 20, `images_made` ≤ 8, `seo_write` bool chặt mặc định `True` (LC-T141-17) nằm ngoài `DraftSeo`; đọc từ file mà sai → bỏ cả phần `auto`, nháp mở như bài soạn tay (hướng an toàn: «Ghi SEO» về tắt). Ca của tôi: `origin: "evil"` → `auto = None`.
- **Ảnh AI tạo trong app:** `generated_sha256` 64 hex, `generator` đúng hằng, `steps` 1–8 strict (từ chối `True`), ba ô đi cùng, không đi cùng `root_index`; `history` ≤ 3 (băm + prompt ≤ 2048); `extra="forbid"` nên không có chỗ cho mã công trình, khu vực (ca của tôi: `project="CT012"` bị từ chối); `check_generated_images` chỉ **bỏ** duyệt và bỏ băm khi file mất, không tự tạo lại, không bao giờ đặt `alt_approved=True` (LC-T141-4; test quét mã của Thợ Máy).
- **Quay về 1.0** (Soi Lỗi thử thật ở nhãn `v1.0`): bản 1.0 liệt kê nháp khuôn 4 nhưng báo «Nháp này bị hỏng…»; file không bị cất, không mất; cài lại bản mới mở đủ. Rủi ro duy nhất: người dùng bấm «Xóa». Cách dặn hiện mới nằm trong báo cáo Soi Lỗi, **chưa đủ**: cần vào T-147 và ghi chú bản 1.1 kèm lời dặn chép dự phòng `data/drafts.sqlite` trước khi đổi bản (LC-T145-7).

## 5. Trọng tâm 4 · `gaps`

- `Gap` (khuôn AI) mô tả trường cùng chữ với lời dặn viết (LC-T144-5); `clean_gaps`: câu có thật trong phần (sai số phần thì tìm phần khác), một dòng, ≤ 2.000, không trùng; «cần gì» qua `clean_ai_text`, bỏ Cf **trước** khi dò số điện thoại, link, ≤ 200; chốt cuối dựng thử `DraftGap`; ≤ 10 mục giữ được.
- `DraftGap` khi đọc nháp: `need` không ký tự vô hình, không link, email, số điện thoại; `sentence` chỉ được mang ký tự rộng 0 đúng chỗ `break_autolinks` chèn (`break_autolinks(unbreak_autolinks(câu)) == câu`), nên địa chỉ web trong câu luôn ở dạng đã ngắt, **không thành link bấm được** khi hiện bằng chữ thuần; câu có link chưa ngắt bị từ chối (ca của tôi).
- `gaps` chỉ nằm trong `AutoState`; `seo_app/publish/` và `app/` không đọc `auto` hay `gaps` (grep: 0 chỗ); bộ dựng chỉ đọc `parts`. Không có đường nào lên website. Phần hiện ở bước duyệt là việc của T-150 (LC-T145-5).

## 6. Lỗi mới, kết quả quét

### 6.1. LC-T145-1 (Trung bình) · alt, chú thích AI viết có số điện thoại, email vẫn qua

- Ca: chỗ ảnh thật, AI trả `alt_vi = "Cửa cuốn nhà chị Lan 0909 123 456"` → `check_image_texts` trả `alt_vi` nguyên văn, `problem = ""`. `clean_suggestion` chỉ lọc HTML, link Markdown, độ dài, tiền tố «Minh họa»; không dò số điện thoại, email. Đường soạn tay có cảnh báo `PHONE_LIKE` ngay ô alt (write.py) và tick từng ảnh; đường tự động thì alt đi thẳng tới bước cuối, lên website công khai nếu người dùng tick ô chung mà không đọc kỹ.
- Lời dặn hệ thống đã cấm (`ALT_PRIVATE_RULE`) nhưng mã không kiểm; đầu vào của việc chữ ảnh không có số điện thoại (mô tả dàn ý, tiêu đề mục, thẻ), nên số như vậy chỉ do AI bịa hay chép từ dàn ý có số: hiếm, nhưng là đúng loại dữ liệu A3 cấm lên website.
- Sửa: trong `_slot_text`, sau `clean_suggestion`, nếu `personal_info(alt)` hay `personal_info(caption)` (dò trên chữ đã bỏ Cf) có số điện thoại hay email → `SlotText(problem="alt")` (chỗ trống, dấu vàng «chưa viết được alt», người dùng tự viết). Không sửa ngầm. Test ca trên và ca email. Không chặn gộp: chưa có đường gọi `image_texts` (T-149); phải xong trước khi T-149 nối.

### 6.2. `bandit` (4 module, 3.244 dòng): 3 dòng, không dòng nào mới

| Mã | Chỗ | Kết luận |
|---|---|---|
| B105 Thấp | `prompt.py:632` `SLOT_PROBLEMS["token_limit"]` | Giả: câu báo tiếng Việt có chữ «token» trong tên khóa, không phải mật khẩu |
| B101 Thấp | `drafts.py:1269` `assert saved.saved_at is not None` | Có từ trước (bản gốc dòng 984), chỉ dời dòng |
| B608 Trung bình | `drafts.py:2238` `_oversized_sql` ghép tên bảng, cột từ hằng `_COLUMNS` | Có từ trước (bản gốc dòng 1906, T-136); tên từ hằng trong mã, giá trị qua `?1` |

### 6.3. `pip-audit` · Pillow 13.0.0, CVE-2026-137940 (GHSA-rr9w-vmjp-9cg9), chưa có bản vá

- Nội dung (theo khuyến cáo): `ImageMath` chia và chia lấy dư không chặn `INT32_MIN / -1`, tràn số làm tiến trình sập; ảnh mode `I` mang `INT32_MIN` dựng được từ TIFF cố ý. Hậu quả: chỉ **làm sập** (từ chối dịch vụ), chỉ khi app chạy `ImageMath` chia/chia lấy dư với toán hạng `-1`.
- App **không dùng `ImageMath`** (grep `seo_app/`, `app/`, `scripts/`: 0 chỗ); ảnh thật qua `_open`, `make_web_image`, ảnh AI qua `prepare`/`_check_webp` của T-142: không đường nào tới mã lỗi. Không do T-145 (`uv.lock` không đổi). Kết luận: không ảnh hưởng app, ghi sổ rủi ro, nâng Pillow khi có bản vá (LC-T145-11).

### 6.4. Ghi nhận của Soi Lỗi và Thợ Máy: quyết định

| Ghi nhận | Quyết định |
|---|---|
| GN-1 từ gợi chữ ngoài danh sách cấm (`sign`, `poster`, `sticker`, `plate`, số đọc bằng chữ…); ca của tôi thêm `telephone`, `smartphone`, `logotype`, `logomark`, `textual`, `brandname`, `lettered` lọt vì so cả từ | Đúng LC-T140-9, không phải lỗi T-145. Chất lượng ảnh, không phải rò dữ liệu; chú thích «Ảnh minh họa (AI)» và duyệt ở bước cuối vẫn đỡ. Mở rộng bộ kiểm trước khi bật ảnh AI cho bài thật: LC-T145-8 (Thấp) |
| GN-2 «Empty scene» mà trường tự do tả người, mặt | Đuôi không vế người là đúng cách a của LC-T153-2, nhưng ca này làm mất vế «người nhỏ, quay lưng». Sửa nhỏ trong mã: LC-T145-9 (Thấp) |
| GN-3 tổng đài 8 số (`1900 1234`) lọt `personal_info` | Có từ trước (SL-T056); `gaps` chỉ hiện ở bước duyệt, không lên website. Ghi nhận, không điều kiện |
| GN-4 một giá trị chọn ngoài danh sách làm cả lần gọi `shape` | Đúng phiếu; lượt chạy thử lại bước đó 1 lần theo thiết kế 2.4 (T-148/T-149). Ghi nhận |
| GN-L2-1 mục `gaps` mất lặng lẽ ở chốt cuối | T-149 đếm mục bị bỏ (LC-T144-2) kể cả mục chốt cuối bỏ: LC-T145-5 |
| GN-L2-2 `DraftGap` gắn với luật ngắt của `break_autolinks` | Đổi luật ngắt thì phải nâng khuôn nháp hay chuyển dữ liệu: LC-T145-10 |
| GN-L2-3 mọi đường tạo `DraftGap` qua `clean_gaps` | T-150 (sửa câu ở bước duyệt): LC-T145-5 |
| SL-T145-2 hai lần lưu cùng nhịp đồng hồ | Thấp, chỉ có hại khi có hai nơi cùng ghi (T-149): LC-T145-3, không chặn gộp |
| SL-T145-3 nháp khuôn mới hơn báo «bị hỏng» | Có từ trước; phiếu dọn + T-147: LC-T145-7, không chặn gộp |
| Lệch phiếu 1–10 của Thợ Máy | Chấp nhận cả 10 (đúng điều kiện Lá Chắn; lệch 7 siết thêm, lệch 10 giữ cách bỏ `approved_sha256` của ảnh AI tạo trong app cho T-150 quyết) |

## 7. Trả lời các câu Chỉ Huy B hỏi

1. **Lớp 2 của B.4 sang T-149 kèm 3 điều kiện của Soi Lỗi:** đồng ý (LC-T145-2).
2. **SL-T145-2 giao T-149:** đồng ý, làm trước khi có hai nơi cùng ghi (LC-T145-3). **SL-T145-3 phiếu dọn và T-147:** đồng ý; không phải sửa trước khi gộp; nhưng T-147 và ghi chú bản 1.1 phải có lời dặn ở LC-T145-7 trước khi phát hành 1.1.
3. **GN-1 → GN-4, 3 ghi nhận lượt 2:** bảng 6.4; thành điều kiện: LC-T145-5, -8, -9, -10.
4. **Quay về bản 1.0 khi đã có nháp khuôn 4:** cách dặn **chưa đủ** vì chỉ nằm trong báo cáo Soi Lỗi; cần vào README/T-147 và ghi chú bản 1.1, kèm chép dự phòng `data/drafts.sqlite` (LC-T145-7).

## 8. Điều kiện

| Mã | Mức | Điều kiện | Phiếu |
|---|---|---|---|
| **LC-T145-1** | Trung bình | **Alt, chú thích AI viết có số điện thoại, email → chỗ trống:** trong `_slot_text`, sau `clean_suggestion`, dò `personal_info` trên alt và chú thích (chữ đã bỏ ký tự Cf); có → `SlotText(problem="alt")`, không dùng, không sửa ngầm; áp cả ảnh thật lẫn ảnh AI. Test: ca «Cửa cuốn nhà chị Lan 0909 123 456», ca email, ca số chen ký tự rộng 0. Xong **trước khi T-149 gọi `image_texts`** | T-145 lượt 3 (hay T-149, trước khi nối) |
| **LC-T145-2** | — | **B.4:** mọi `CloudflareImageClient.generate` đi qua `check_final_prompt` ngay trước khi gọi (prompt AI ghép, sửa tay, đọc lại từ nháp, nút «Tạo lại»); test Cloudflare giả: prompt trong nháp bị sửa → 0 lệnh; thêm lớp 2 vào `cloudflare_images.check_prompt` (một dòng, chỉ ký tự in được: chặn Cc, Cf, Cs, Zl, Zp), chạy lại 4 file test T-142; Lá Chắn T-149 đóng B.4 | T-149 |
| **LC-T145-3** | Thấp | **SL-T145-2:** giờ lưu đơn điệu tăng trong giao dịch (giờ mới ≤ giờ trong kho thì lấy giờ kho + 1 µs) hay số lần lưu tăng dần để so; giữ cả `test_compare_and_write_hold_the_write_lock` và test 6 luồng của Soi Lỗi; làm trước khi lượt chạy và tự lưu của trang cùng ghi | T-149 |
| **LC-T145-4** | — | **Lượt chạy chỉ lưu kiểu so rồi đặt:** mọi `save` của lượt chạy dùng `must_exist=True, expected_saved_at=<giờ lưu đang biết>`; `DraftConflictError`, `DraftGoneError` → dừng `conflict`, không thử lại, không `save()` trơn lên nháp đã có; trang tự lưu nháp có `auto` cũng vậy (LC-T141-11) | T-149, T-150 |
| **LC-T145-5** | — | **`gaps`:** mọi đường tạo `DraftGap` qua `clean_gaps` (kể cả sửa câu ở bước duyệt); đếm mục bị bỏ, kể cả mục chốt cuối bỏ, vào ghi chú lượt chạy (LC-T144-2); hiện bằng chữ thuần, không link bấm được (LC-T094-3); test: `build_article` và màn hình xác nhận không đọc `auto`, `gaps` không có trong gói gửi | T-149, T-150 |
| **LC-T145-6** | — | **Giao diện:** mở nháp gọi `check_generated_images`; `summary_vi`, prompt, câu báo hiện bằng chữ thuần (escape); sửa prompt chỉ qua `prompt_body` + `wrap_prompt` (không nhận chuỗi tự do thay cả prompt); lựa chọn hiện bằng `CHOICE_LABELS_VI`; mã dừng, dấu vàng đổi sang câu cố định, không in mã lạ từ file | T-150 |
| **LC-T145-7** | Thấp | **Quay về 1.0 và SL-T145-3:** khuôn lớn hơn `SCHEMA_VERSION` báo câu riêng «Nháp này được lưu bằng bản phần mềm mới hơn; mở bằng bản mới, đừng xóa» (phiếu dọn); T-147 và ghi chú bản 1.1: cách quay về 1.0 (nháp khuôn 4 báo «bị hỏng» nhưng không hỏng, đừng Xóa, cài lại bản mới là mở được), chép dự phòng `data/drafts.sqlite` trước khi đổi bản. Xong trước khi phát hành 1.1 | Phiếu dọn, T-147 |
| **LC-T145-8** | Thấp | **Mở rộng bộ kiểm từ gợi chữ** (GN-1, ca của tôi): so chuỗi con cho `logo`, `phone`, `watermark`, `letter`, `brand`; thêm `sign`/`signage`/`signboard` (trừ cụm «signs of»), `poster`, `sticker`, `plate`, `card`, `writing`, `words`, `reading`, `saying`, số đếm tiếng Anh; chạy lại test T-145, T-153 (3 ví dụ tốt phải vẫn qua); xem ở lần gọi thử (LC-T153-6). Xong trước khi bật khối Cloudflare cho bài thật | Thợ Máy (phiếu nhỏ) + Ngòi Bút |
| **LC-T145-9** | Thấp | **GN-2:** trường tự do có từ chỉ người, mặt (`person`, `man`, `woman`, `face`, `worker`, `technician`, `customer`, `hand`, `smiling`, `portrait`…) thì dùng `IMAGE_SAFETY_TAIL` (có vế người) dù thành phần 6 là «Empty scene», hay từ chối với mã `choice`; không viết đuôi mới (cả hai đuôi đã duyệt) | T-145 lượt 3 hay T-149 |
| **LC-T145-10** | — | **Luật ngắt link và `DraftGap`:** ghi chú cạnh `AUTOLINK_BREAK`/`_AUTOLINK_CUT` trong `sanitize.py` rằng đổi cách ngắt thì phải nâng khuôn nháp hay chuyển dữ liệu `DraftGap` kèm test (GN-L2-2) | Thợ Máy, phiếu nào đổi `sanitize.py` |
| **LC-T145-11** | — | **Pillow 13.0.0 CVE-2026-137940:** thêm dòng sổ rủi ro §6 (`ImageMath` không dùng, chỉ làm sập, chưa có bản vá); nâng Pillow khi có bản vá, Lá Chắn quét lại; không thuộc T-145 | Chỉ Huy |
| **LC-T145-12** | — | **Mã cố định của `AutoState`:** thêm bước, mã dừng, dấu vàng mới vào `AUTO_STEPS`, `AUTO_STOPS`, `AUTO_NOTES` chỉ qua Lá Chắn; không bao giờ ghi chữ tự do | T-149 |

## 9. Bằng chứng

| Việc | Kết quả |
|---|---|
| Test phần 1: `test_t145_drafts`, `test_t145_image_texts`, `test_t145_prompt`, `test_soi_loi_t145` | 524 qua, 3 `xfail` (SL-T145-2 ×1, SL-T145-3 ×2, giữ theo chỉ đạo), 22 giây |
| Test phần 2: nơi gọi kho nháp (T-086, T-089, T-092, T-130, T-136, T-137, `test_drafts_images`, 6 file R5), test T-142 | 1.386 qua, 0 hỏng, 9 bỏ qua (skipif có sẵn), 19 phút 39 giây (20 file: T-086, T-089, T-092, T-130, T-136, T-137, 6 file R5, 4 file T-142) |
| Ca tấn công `probe_t145.py` | 31/31 prompt sửa tay bị chặn; khung chỗ ảnh 7/7 giữ; kho nháp 13/13 đúng; **1 lỗi**: alt có số điện thoại (LC-T145-1) |
| `detect-secrets` (`PYTHONUTF8=1`, 10 file bản sao + mồi) | Chỉ bắt mồi |
| `bandit` 4 module | 3 dòng, 2 có từ trước, 1 giả (mục 6.2) |
| `pip-audit` (`uv export`, 68 gói, `--no-deps --disable-pip`) | 1 khuyến cáo Pillow 13.0.0, có từ trước, không ảnh hưởng app (mục 6.3) |
| `uv.lock`, `pyproject.toml` | Không đổi; không thư viện mới |

## Đối chiếu tiêu chí xong

- [x] Trọng tâm 1–4 của Chỉ Huy B: mục 2–5. Câu hỏi: mục 7.
- [x] Mọi điều kiện cũ đụng phiếu (LC-T140-9, -10, -13, -20; LC-T141-4, -11, -17, -18, -19; LC-T144-5; LC-T153-1 → -5; B.4) có mã và test tương ứng; B.4 lớp 2 và chỗ gọi sang T-149.
- [x] Chỉ đọc, không sửa mã; test chỉ trong `wt-T-145`; không gọi AI, Cloudflare, Google, WordPress thật; `detect-secrets`, `bandit`, `pip-audit` đã chạy.
- [x] Kết luận ĐẠT CÓ ĐIỀU KIỆN, gộp được; 12 điều kiện có phiếu làm.
