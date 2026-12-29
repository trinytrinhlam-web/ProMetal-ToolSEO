# Báo cáo T-145 · Việc AI chữ ảnh cả bài, khuôn prompt ảnh, khuôn nháp 4 (phiếu D)

| Mục | Nội dung |
|---|---|
| Agent | Thợ Máy (`tho-may`) · model: Claude Opus 5.5 · dưới Chỉ Huy B |
| Phiếu | [T-145](../tickets/T-145-chu-anh-khuon-prompt-khuon-nhap-4.md) · đợt 2 chế độ tự động |
| Nhánh | `team/T-145`, từ `int/dot-1` `bcfca4d` (`main` `3d76ce7` + đợt 1: T-142, T-144, T-153, T-148) |
| Ngày nộp | 2026-12-04 (+07:00, giờ theo lệnh `date`) |
| Kết quả | Xong yêu cầu 1–8, có test. Chưa nối vào lượt chạy, giao diện (T-149, T-150) |
| Lượt 2 | 2026-12-04: sửa SL-T145-1, SL-T145-4 của Soi Lỗi (mục «Lượt 2» cuối báo cáo) |

## Tóm tắt (cho chủ dự án)

- **Một lần gọi AI viết chữ cho mọi chỗ ảnh của bài.** Với chỗ dùng ảnh AI, AI trả về mô tả ảnh tiếng Anh theo từng phần (vật chính, tình trạng, góc máy, ánh sáng…), một câu tóm tắt tiếng Việt, alt và chú thích. Với chỗ đã có ảnh thật, AI chỉ viết alt và chú thích từ chữ trong dàn ý, không xem ảnh.
- **Phần mềm tự ghép và tự kiểm câu mô tả ảnh trước khi gửi đi vẽ.** Câu nào có chữ số, link, số điện thoại, tên Pro-Metal, tên quận, hay từ dễ làm máy vẽ chữ, logo lên ảnh (text, logo, label…) thì không gửi, chỉ báo «Viết lại prompt». Câu mô tả dài tối đa 900 ký tự.
- **Các câu an toàn luôn nằm trong phần mềm,** chép đúng từng chữ Lá Chắn đã duyệt: «ảnh chụp thật, khung vuông», «bề mặt trơn, không dấu» ở đầu, đuôi «kim loại sạch, không dấu…» ở cuối. Sửa file cấu hình không bỏ được các câu này.
- **AI viết hỏng một chỗ ảnh thì chỉ chỗ đó trống,** các chỗ khác và cả bài vẫn chạy tiếp.
- **File nháp lên khuôn 4.** Nháp nhớ được ảnh AI đã tạo (và tối đa 3 ảnh trước để quay lại), nhớ lượt chạy tự động dừng ở bước nào, vì sao. Nháp cũ vẫn mở bình thường.
- **Hai tab cùng sửa một bài không còn ghi đè nhau.** Khi lưu, phần mềm so giờ lưu. Nếu bài vừa được lưu ở nơi khác thì không ghi, báo để mở lại.
- **Anh/chị chưa phải làm gì.** Phần này chưa hiện trên trang; nút «Soạn tự động» làm ở phiếu sau.

## Đã thay đổi

| File | Thay đổi |
|---|---|
| `seo_app/content/models.py` | Khuôn mới: `Gap`, `AutoDraft` (như `Draft` + `gaps` bắt buộc), `ImageDetail`, `ImagePromptSpec` (6 thành phần chọn trong danh sách cố định), `ImageText`, `ImageTexts`. Khuôn cũ không đổi |
| `seo_app/images/prompt.py` (mới) | Chữ an toàn, danh sách chọn, bộ kiểm `prompt_problem`, ghép `compose_prompt`, đường sửa tay `wrap_prompt`, kiểm trước khi gửi `check_final_prompt`, `clean_summary`, đọc `[image_prompt]` chịu lỗi, lời dặn hệ thống và lời dặn từng lần gọi của việc chữ ảnh, kiểm kết quả từng chỗ (`check_image_texts`) |
| `seo_app/content/workflow.py` | Thêm `ContentWriter.image_texts(slots)` và `clean_gaps(parts, gaps)`. Việc khác không đổi |
| `seo_app/storage/drafts.py` | Khuôn 4: trường ảnh AI của `DraftImage` (`generated_sha256`, `generator`, `steps`, `history`), `DraftSnapshot.auto` (`AutoState`, `DraftGap`), `save(..., expected_saved_at=…)` + `DraftConflictError`, `check_generated_images`, `SCHEMA_VERSION = 4`. Không đụng phần mở kho, trạng thái gửi, `DraftSeo`, kế hoạch |
| `tests/test_t145_prompt.py`, `tests/test_t145_image_texts.py`, `tests/test_t145_drafts.py` (mới) | 311 ca (mục Bằng chứng) |
| `tests/test_drafts_images.py`, `tests/test_soi_loi_t016_t020.py`, `tests/test_soi_loi_t041.py`, `tests/test_soi_loi_t055.py`, `tests/test_soi_loi_t100.py`, `tests/test_t100_drafts_plan.py` | Chỉ đổi số khuôn: khuôn hiện tại 3 → 4, khuôn lạ 4 → 5 (R5, 15 dòng, mục «Đổi test cũ») |

Không thư viện mới. Không gọi AI, Cloudflare, Google, WordPress thật. `config/**`, `app/**`, `seo_app/content/prompts.py` không đổi.

## Chỗ lệch phiếu, đã chọn

1. **`blind_test.py` không sửa.** Nhãn `TASK_LABELS["image_prompt"]` đã có từ T-153 (Lá Chắn T-153 chấp nhận giữ ở đó). Thử mù không gợi ý việc này: việc chỉ có nhãn để hiện.
2. **`text_facets` chưa có** (thuộc T-143, chưa làm). `ImageSlot` nhận mặt thẻ bằng hai ô `category` (hạng mục) và `phase` (giai đoạn). Mã chỉ giữ giá trị khớp danh sách cố định của `seo_app.images.tags` (`match_category`, `match_phase`), giá trị khác bị bỏ, không gửi. Không có ô nào cho khu vực, mã công trình, tên thư mục, tên file. T-149 đổi kết quả `text_facets` sang hai ô này.
3. **«`clean_alt_text(ai_generated=…)`» của phiếu** là `clean_suggestion(..., ai_generated=…)` trong mã hiện có (hàm này gọi `clean_alt_text` và đặt tiền tố «Minh họa»). Dùng đúng hàm của luồng gợi ý alt.
4. **Hằng `generator`** là `cloudflare-flux-1-schnell` theo phiếu. Thiết kế T-140 2.7 ghi `cloudflare:flux-1-schnell`; LC-T140-20 chỉ đòi «là hằng».
5. **Đuôi an toàn theo thành phần 6** (LC-T153-2, cách a, cả hai đuôi Lá Chắn đã duyệt): cảnh «Empty scene» dùng `IMAGE_SAFETY_TAIL_EMPTY` (không có vế người). Vì vậy ví dụ tốt 2 của T-153 ghép ra 611 ký tự thay vì 645; đổi lại đuôi đầy đủ thì trùng từng ký tự bản 645 (có test).
6. **Ngân sách 600** tính trên phần chữ tự do AI viết (thành phần 2, 3, 4, 5, 7, 12), theo Lá Chắn T-153 (LC-T153-4). Với trần từng trường, phần này tối đa 430 ký tự; cả prompt tối đa 883 (≤ 900). Đường sửa tay: phần người dùng sửa ≤ 600.
7. **Bộ kiểm chặt hơn LC-T140-9 ở vài chỗ (siết, không nới):**
   - chỉ nhận chữ cái tiếng Anh không dấu, dấu cách và dấu câu thường (`, . ; : ' ( ) - / &`, nháy đơn cong, gạch dài). Chữ có dấu, chữ Kirin (giả chữ Latinh để lách từ cấm), ngoặc kép (máy vẽ dễ vẽ chữ trong ngoặc kép), ký tự lạ đều bị chặn;
   - từ cấm bắt cả số nhiều, quá khứ («logos», «labeled», «branding») nhưng không bắt «textured», «textile»;
   - tên địa danh lấy cả tỉnh, thành phố có trong danh sách (Sài Gòn, TPHCM, Bình Dương, Bà Rịa – Vũng Tàu), viết rời hay dính liền.
8. **`clean_gaps` đặt ở `workflow.py`** (cạnh `clean_flags`), để làm đủ LC-T144-5 ngay ở phiếu này. Kho nháp chỉ kiểm dạng của `gaps` (số phần, một dòng, ≤ 200 ký tự, không link, số điện thoại); kiểm «câu có thật trong phần đó» là `clean_gaps`, T-149 gọi sau bước viết và sau khi tự sửa (LC-T144-2).
9. **`workflow.py` nhập `seo_app.images.prompt` muộn** (trong hàm), như `links`, `plan`: nạp gói `seo_app.content` tự nạp `workflow.py`, nhập ở đầu file sẽ thành vòng nhập.
10. **`approved_sha256` của ảnh AI tạo trong app vẫn bị bỏ** như trước (chỉ đi cùng ảnh trong thư mục). T-145 không ghi duyệt (LC-T141-4); nếu ô duyệt chung của T-150 cần băm cho ảnh AI thì đổi chỗ này ở đó, kèm Lá Chắn.

## Điều kiện Lá Chắn đã làm

| Mã | Làm thế nào | Test |
|---|---|---|
| **LC-T140-9** prompt cuối qua bộ kiểm | `prompt_problem` chạy trên từng trường tự do rồi trên chuỗi ghép cuối: một dòng; không ký tự điều khiển, vô hình (Cc, Cf, Cs, Co, Cn, Zl, Zp, các ký tự «mặc định bỏ qua»), đảo hướng; không chữ số (mọi hệ chữ số); không link, email, số điện thoại (`has_link`, `personal_info`); không «Pro-Metal», tên miền website; không tên quận huyện (`AREAS` + tên gọi khác, so không dấu); không 12 từ cấm (cả từ, không phân biệt hoa thường). Sai: `PromptError`, không gửi, «Viết lại prompt», không sửa ngầm. Đuôi an toàn trong mã, luôn ghép | `test_checker_reasons` (54 ca), `test_a_blocked_field_stops_the_whole_prompt`, `test_final_check_refuses_a_tampered_prompt` |
| **LC-T140-10** việc `image_prompt` | Đầu vào chỉ tiêu đề mục, mô tả chỗ cần ảnh, mặt thẻ trong danh sách cố định (`ImageSlot`, `check_slots`); mỗi chỗ một khung `<cho_anh_N>`, dữ liệu qua `_neutralize` của lời dặn bài rồi vô hiệu thẻ `<cho_anh…>`; kết quả theo khuôn `ImageTexts`, kiểm từng chỗ; alt qua `clean_suggestion(ai_generated=…)`; không gửi ảnh nào | `test_one_call_for_the_whole_article_with_text_only`, `test_each_slot_has_its_own_frame_with_only_text_and_fixed_tags`, `test_unknown_tags_are_dropped_not_sent`, `test_data_cannot_close_its_frame`, `test_frame_neutralizes_tags_even_without_text_cleaning` |
| **LC-T140-13** ảnh AI do mã gắn nhãn (phần khuôn) | `DraftImage` không có ô nào cho mã công trình, khu vực, giai đoạn (`extra="forbid"`); hạng mục qua `ImageTags`. Chữ ảnh AI: alt «Minh họa…», chú thích «Ảnh minh họa (AI)…» do mã đặt dù AI viết gì; prompt cố gắn khu vực bị chặn | `test_bad_ai_image_fields_are_refused[ma-cong-trinh, khu-vuc, giai-doan]`, `test_ai_wording_is_forced_even_when_ai_forgets`, `test_prompt_trying_to_place_a_real_job_is_refused` |
| **LC-T140-20** khuôn nháp 4 | `generated_sha256` 64 hex thường, `generator` đúng hằng, `steps` 1–8 (không nhận `True`, `4.0`, `"4"`), ba ô đi cùng nhau, chỉ cho ảnh tạo trong app; `history` ≤ 3 (băm + prompt ≤ 2048); trường trống không ghi vào JSON; nháp khuôn 1, 2, 3 mở như cũ; ảnh hỏng khi đọc file chỉ bỏ ảnh đó. Mất ảnh trên máy: `check_generated_images` làm trống chỗ đó, kèm câu báo của kho, không tự tạo lại. Không đụng phần mở kho, trạng thái gửi, `DraftSeo`, kế hoạch | `test_bad_ai_image_fields_are_refused` (21 ca), `test_generated_image_round_trip_keeps_every_field`, `test_images_without_new_fields_keep_the_old_json`, `test_v3_draft_from_before_opens_unchanged`, `test_broken_ai_image_in_file_drops_only_that_image`, `test_missing_ai_image_becomes_empty_and_is_reported` |
| **LC-T141-4** không ghi duyệt | Không hàm nào của phiếu ghi `alt_approved=True` hay `approved_sha256`; `check_generated_images` chỉ bỏ duyệt (ảnh tạo lại là ảnh khác) | `test_image_texts_never_writes_approval`, `test_module_never_imports_streamlit_or_writes_approval`, `test_new_draft_code_never_writes_approval` |
| **LC-T141-11** `save(expected_saved_at=…)` | So giờ lưu trong cùng giao dịch `BEGIN IMMEDIATE` với `must_exist`, so theo thời điểm (khác múi giờ cùng thời điểm vẫn khớp); lệch: `DraftConflictError` (lớp con của `DraftError`), không ghi, không thử lại; nháp đã xóa: `DraftGoneError`; giờ không múi giờ: `DraftError`. `save` không tham số mới thì như cũ; `must_exist` không kèm giờ dùng đúng câu kiểm `SELECT 1 FROM drafts …` của T-092 | `test_two_tabs_second_save_is_refused_and_nothing_is_written`, `test_compare_and_write_hold_the_write_lock` (kết nối khác không ghi được đúng lúc so; so một lần), `test_deleted_draft_is_not_recreated`, `test_expected_time_must_be_an_aware_datetime`, `test_plain_save_is_unchanged`; test T-092 `test_must_exist_check_and_write_in_one_write_transaction` giữ nguyên, qua |
| **LC-T141-17** (phần khuôn) `seo_write` | `AutoState.seo_write`, mặc định `True`, kiểu bool chặt, nằm trong `auto` nên không đụng `DraftSeo`; phần `auto` hỏng khi đọc file thì bỏ cả phần, nháp mở như bài soạn tay (mặc định tắt) | `test_seo_write_is_on_by_default_for_auto_drafts`, `test_broken_auto_in_file_drops_only_the_auto_part` |
| **LC-T141-18** prompt 1.10 | `ImagePromptSpec`: thành phần 5, 6, 8, 9, 10, 11 là `Literal` theo chữ T-153; trường tự do có trần trong mã (80, 60, 80, 3 × 40, 60, 30), không trong khuôn (một trường dài chỉ làm trống một chỗ); kiểm từng trường rồi chuỗi ghép; ≤ 900 / ≤ 600 / đuôi ≤ 200; mệnh đề an toàn 54 ≤ 60 ký tự ngay sau thành phần 1; `summary_vi` ≤ 140, lọc như alt, bỏ khi có link, email, số điện thoại, không bao giờ vào prompt; sửa tay (`wrap_prompt`) kiểm lại cả chuỗi | `test_composed_prompt_order_puts_the_main_idea_first`, `test_each_free_field_has_its_own_limit`, `test_free_text_budget_of_600_and_whole_prompt_budget_of_900`, `test_hand_edited_body_*`, `test_summary_*`, `test_image_schema_has_fixed_choices_and_no_length_limits` |
| **LC-T141-19** một lần gọi cả bài | Một lần gọi cho tối đa 8 chỗ (chỗ thứ 9 trở đi: `too_many`, không gửi); mỗi chỗ một khung kèm số chỗ; số chỗ lạ bỏ, số chỗ trùng bỏ cả (chỗ đó `duplicate`), thiếu thì `missing`, không «dồn» mục sang chỗ khác; `TokenLimitError` hay sai khuôn: mọi chỗ của lần gọi trống (`token_limit`, `shape`), không dừng bài; lỗi AI khác báo lên cho lượt chạy; không tìm web, không gửi ảnh | `test_missing_duplicate_and_unknown_items`, `test_wrong_count_does_not_shift_slots`, `test_token_limit_empties_every_slot_without_stopping`, `test_wrong_shape_empties_every_slot_without_stopping`, `test_other_ai_errors_go_up_to_the_run`, `test_more_than_eight_slots_send_only_eight` |
| **LC-T153-1** chữ an toàn trong mã | `IMAGE_STYLE`, `IMAGE_SAFETY_LEAD`, `IMAGE_SAFETY_TAIL`, `IMAGE_SAFETY_TAIL_EMPTY`, 32 giá trị chọn, lời dặn hệ thống: chép đúng từng ký tự (test so với chính bảng trong báo cáo Ngòi Bút và biên bản Lá Chắn T-153); `[image_prompt]` chỉ nối sau phần cố định; bỏ hẳn mục đó thì kiểu ảnh, mệnh đề, đuôi, bộ kiểm vẫn áp; giá trị chọn ngoài danh sách → chỗ trống «Viết lại prompt» | `test_safety_constants_are_copied_exactly_from_t153`, `test_system_prompt_is_copied_exactly_from_t153`, `test_choice_lists_are_exactly_the_t153_values`, `test_protection_stays_when_the_section_is_removed`, `test_choice_outside_the_list_is_refused_not_guessed` |
| **LC-T153-2** vế người ở đuôi | Cách a: «Empty scene» → `IMAGE_SAFETY_TAIL_EMPTY`, lựa chọn khác → `IMAGE_SAFETY_TAIL`. Không viết biến thể chữ nào khác | `test_tail_follows_component_six` |
| **LC-T153-3** `summary_vi` không tới Cloudflare | `summary_vi` chỉ ở `SlotText`, không bao giờ nằm trong prompt; prompt chỉ ghép từ các trường của `ImagePromptSpec`. Thân lệnh tạo ảnh của client T-142 đúng hai khóa `prompt`, `steps` (đã có test ở T-142); ≤ 140, lọc link, số điện thoại. Hiện bằng chữ thuần là việc của giao diện (T-150) | `test_ai_slot_gets_checked_prompt_and_ai_wording`, `test_summary_with_contact_is_dropped_but_slot_kept`, `test_summary_is_filtered_like_alt` |
| **LC-T153-4** ngân sách, ba ví dụ | 600 tính trên phần chữ tự do; cả prompt ≤ 900 trần cứng; quá trần → chỗ trống, không cắt đuôi; ba ví dụ tốt ghép đúng chuỗi của Ngòi Bút (653, 645 → 611 với đuôi không vế người, 673) và qua bộ kiểm | `test_the_three_good_examples_compose_exactly`, `test_free_text_budget_of_600_and_whole_prompt_budget_of_900` |
| **LC-T153-5** lời dặn việc chữ ảnh | Lời dặn hệ thống trong mã; mỗi chỗ một khung kèm số chỗ; đầu vào chỉ mô tả, tiêu đề mục, mặt thẻ; `[image_prompt]` đọc chịu lỗi (thiếu khóa, sai kiểu, không đọc được → câu báo cố định, không chép chữ của file, không bao giờ làm sập); ví dụ `tot` phải qua bộ kiểm mới gửi; ví dụ xấu chỉ gửi khi có lý do. Test «ví dụ không có liên hệ thật» của T-153 giữ nguyên | `test_broken_section_is_tolerated_with_a_fixed_message` (7 ca), `test_unreadable_file_never_raises`, `test_problem_messages_never_copy_file_text`, `test_bad_example_without_reason_is_not_sent` |
| **LC-T144-5** khuôn `Gap` | Mô tả trường dùng cùng chữ với lời dặn viết (`_WRITE_MATERIAL_AUTO`); `clean_gaps`: câu phải có thật trong bài (sai số phần thì sửa như `clean_flags`), không trùng, «cần bổ sung gì» qua `clean_ai_text`, ≤ 200, không link, email, số điện thoại, tối đa 10; `gaps` chỉ ở `auto`, không vào bài | `test_gap_descriptions_use_the_same_words_as_the_write_prompt`, `test_bad_gaps_are_dropped` (9 ca), `test_duplicates_and_more_than_ten_are_dropped`, `test_bad_auto_fields_are_refused[gap-*]` |
| **B.4** của Lá Chắn T-142 | Bộ lọc prompt cuối có sẵn: `check_final_prompt` (khung của mã còn nguyên, qua bộ kiểm, ≤ 900; sai thì không gửi). Chỗ gọi ngay trước `CloudflareImageClient.generate` là T-149 (T-145 không gọi Cloudflare). Lớp 2 trong `check_prompt` (khuyến nghị): **chưa làm**, `cloudflare_images.py` ngoài mục «Được sửa» của phiếu | `test_final_check_keeps_the_prompt_exactly`, `test_final_check_refuses_a_tampered_prompt` (7 ca) |

## Đổi test cũ (R5)

Chỉ đổi số khuôn, ý của test giữ nguyên: khuôn hiện tại 3 → 4; các dòng «khuôn kế tiếp chưa biết» 4 → 5, vì khuôn 4 nay là khuôn hiện tại. Ca canh `test_schema_version_guard_for_old_test_line` của Soi Lỗi T-055 đỏ đúng như nó được viết để nhắc, và nhắc đúng dòng `test_soi_loi_t016_t020.py:744`. Tên test cũ có chữ «v3», «v4» (`test_t100_new_save_writes_v3_and_v4_is_unknown`, `test_old_draft_on_users_machine_opens_and_resaves_as_v3`) giữ nguyên để không mất dấu ca; nội dung kiểm khuôn hiện tại.

Lần sửa đầu có 7 dòng; lượt chạy test lớn (mục Bằng chứng) tìm thêm 8 dòng cùng kiểu mà lần sửa đầu bỏ sót (`== 3` trên JSON đã lưu, số `4` trong danh sách khuôn lạ). Cả 15 dòng:

| File:dòng | Trước | Sau |
|---|---|---|
| `tests/test_drafts_images.py:197` | `SCHEMA_VERSION == 3` | `== 4` |
| `tests/test_drafts_images.py:219` | JSON đã lưu khuôn `3` | `4` |
| `tests/test_drafts_images.py:472` | khuôn lạ `[0, 4, 999, …]` | `[0, 5, 999, …]` (mã ca `[4]` thành `[5]`) |
| `tests/test_drafts_images.py:485` | `DraftSnapshot(schema_version=4)` bị từ chối | `schema_version=5` |
| `tests/test_soi_loi_t016_t020.py:744` | `{"schema_version": 4}` (khuôn chưa biết) | `5` |
| `tests/test_soi_loi_t041.py:397`, `:399` | lưu mới ghi khuôn `3`; khuôn lạ `(4, 99)` | `4`; `(5, 99)` |
| `tests/test_soi_loi_t055.py:654`, `:669` | khuôn `3` | `4` |
| `tests/test_soi_loi_t055.py:688` | `SCHEMA_VERSION + 1 == 4` | `== 5` |
| `tests/test_soi_loi_t100.py:595` | lưu lại lên khuôn `3` | `4` |
| `tests/test_t100_drafts_plan.py:67` | `SCHEMA_VERSION == 3 and … == 3` | `4` |
| `tests/test_t100_drafts_plan.py:84`, `:125` | lưu lại lên khuôn `3` | `4` |
| `tests/test_t100_drafts_plan.py:178` | khuôn lạ `4` | `5` |

**Test T-092 không đổi.** Lượt chạy lớn đỏ thêm `tests/test_t092_nhap_bi_xoa.py::test_must_exist_check_and_write_in_one_write_transaction`. Test này cho tab khác xóa nháp ngay sau câu kiểm `SELECT 1 FROM drafts …`. Bản đầu của T-145 gộp câu kiểm thành `SELECT saved_at …` nên lần xóa không chen vào được. Khóa ghi vẫn giữ đúng, chỉ là test không móc vào được câu kiểm mới. Đã sửa mã, không sửa test: `save(must_exist=True)` không kèm giờ lưu dùng lại **đúng câu kiểm cũ**; chỉ khi có `expected_saved_at` mới đọc `saved_at` (`test_compare_and_write_hold_the_write_lock` chen ở câu đó).

## Bằng chứng

Máy Windows 11 của chủ dự án, Git Bash. Worktree `D:/ProMetal-ToolSEO/wt-T-145`, gốc `bcfca4d` + thay đổi của phiếu; `uv sync --frozen` trước lượt đầu. Mọi lượt chạy bằng `uv run pytest <file> -p no:randomly -p no:cacheprovider -q`, mỗi phần ghi log từng dòng ra file. Sau mỗi lượt worktree không có thư mục `data/`, `git status` chỉ có file của phiếu.

```text
1. Ba file test mới
   tests/test_t145_prompt.py tests/test_t145_image_texts.py tests/test_t145_drafts.py
   → 311 passed (175 + 61 + 75)

2. Test mọi nơi gọi: 132 file (nhắc tới save, DraftImage, DraftSnapshot, kho nháp, khuôn của
   content.models, workflow, seo_app.images, kể cả nhập muộn trong hàm; mọi test quét cả gói),
   4 phần, 03/12 16:37 → 18:14
   phần 0: 2 failed, 2654 passed, 25 skipped
   phần 1: 1 failed, 5502 passed,  6 skipped, 3 xfailed
   phần 2: 1 failed, 4086 passed,             1 xfailed
   phần 3: 5 failed, 1950 passed
   cộng: 14.192 qua, 9 hỏng, 31 bỏ qua, 4 xfail có sẵn (R4-3 ×2, SL-T036-10, SL-T107-3)
   9 hỏng = 8 dòng ghim số khuôn (đổi theo R5) + 1 ca T-092 móc vào câu kiểm SQL (sửa mã)

3. Chạy lại sau khi sửa: 15 file (5 file vừa hỏng, 3 file khác gọi save(must_exist=True),
   4 file khuôn nháp khác, 3 file mới), 03/12 18:17 → 18:23
   → 1291 passed, 7 skipped, 0 failed

4. Lượt thêm: 37 file (34 file có trong danh sách nơi gọi rộng mà lượt 2 chưa chạy, cộng
   test_soi_loi_t153.py, test_ai_images.py, test_soi_loi_t065.py), 2 phần
   phần 0 (20 file, 03/12 18:23 → 18:26): 1370 passed, 7 xfailed (SL-T045-2, có sẵn)
   phần 1 (17 file; máy khởi động lại giữa chừng, chạy lại 04/12 13:42 → 13:49):
          1221 passed, 2 skipped, 0 failed

5. Sau khi đổi 2 ký tự U+2028, U+2029 viết thẳng trong prompt.py sang \N{…} (cùng tập 10 ký tự):
   tests/test_t145_prompt.py tests/test_t145_image_texts.py → 236 passed

6. uv run ruff check .                        → All checks passed!
   uv run ruff format --check <7 file Python> → 7 files already formatted

7. Kiểm chữ 14 file của phiếu: không CR, không BOM, NFC, không ký tự vô hình hay điều khiển.
   Ký tự lạ ở tests/test_soi_loi_t016_t020.py (9, file này cũng có chữ chưa chuẩn NFC) và
   tests/test_soi_loi_t055.py (14) là dữ liệu test có sẵn, trùng từng vị trí với bản bcfca4d.

8. detect-secrets (PYTHONUTF8=1; chép 14 file của phiếu + file mồi tiếng Việt ra thư mục ngoài git,
   đứng ở đó chạy uvx detect-secrets scan --all-files .; quét cả bản bcfca4d của 9 file cũ để so)
   mồi: bắt đủ (AWS Access Key, Private Key)
   tests/test_soi_loi_t016_t020.py: 8 phát hiện (dòng 40, 71, 99, 102, 123, 370, 381, 747; khóa
     giả của test cũ), trùng từng dòng, từng loại với bản bcfca4d
   13 file còn lại (cả 4 file mới, báo cáo này): 0 phát hiện
```

Không chạy: các file test chỉ dùng module ảnh không đổi (`folders`, `process`, `tags`, `alt`, `data_dir`, `generated`). Không gọi AI, Cloudflare, Google, WordPress thật.

## Đối chiếu yêu cầu của phiếu

| Yêu cầu | Đáp ứng |
|---|---|
| 1. Khuôn | `Gap`, `AutoDraft`, `ImagePromptSpec`, `ImageText`, `ImageTexts` (`models.py`) |
| 2. `prompt.py` | Hằng T-153, ghép, bộ kiểm từng trường và chuỗi cuối, ngân sách, sửa tay, `summary_vi`, `[image_prompt]` chịu lỗi, lời dặn hệ thống |
| 3. `image_texts` | `ContentWriter.image_texts` (LC-T141-19) |
| 4. `DraftImage` khuôn 4 | Trường ảnh AI, `check_generated_images` (LC-T140-20) |
| 5. `DraftSnapshot.auto` | `AutoState` (LC-T141-17) |
| 6. `save(expected_saved_at)` | `DraftConflictError`, `SCHEMA_VERSION = 4` (LC-T141-11) |
| 7. Không ghi duyệt | LC-T141-4 |
| 8. Test | 3 file mới, 311 ca; test mọi nơi gọi (mục Bằng chứng) |

## Rủi ro và điểm cần chú ý

- **Khuôn của hãng AI:** `ImageTexts` có danh sách chọn (`enum`) và một trường được để trống (`prompt: … | None`). Đã dựng thử khuôn bằng chính thư viện, không mạng: OpenAI (khuôn «strict») và Gemini đều nhận (test). Gemini có thật sự theo đúng danh sách chọn hay không thì phải xem ở buổi gọi thử AI thật (T-141 7.4).
- **Giá trị chọn ngoài danh sách** làm hỏng cả lần gọi (khuôn kiểm trước khi tới mã), nên mọi chỗ của lần gọi trống với mã `shape`. Hai hãng có khuôn chặt (OpenAI «strict», Gemini `response_schema`) thường không trả giá trị ngoài danh sách.
- **Bộ kiểm chặt có thể làm trống chỗ ảnh khi AI viết chữ có dấu** (ví dụ «café») hay ngoặc kép. Câu báo nói rõ lý do; buổi gọi thử xem tỉ lệ này.
- **Mã dừng, mã dấu vàng, tên bước** của `AutoState` là danh sách cố định trong `drafts.py`. T-149 cần mã mới thì thêm vào đó (kèm Lá Chắn), không ghi chữ tự do.
- **`test_gemini_schema_accepts_the_new_models`** dùng hàm nội bộ `google.genai._transformers.t_schema` (cách duy nhất dựng khuôn Gemini không cần mạng). Nâng `google-genai` mà hàm đổi tên thì test đỏ, cần sửa test.

## Đề xuất

- **T-149 (lõi chạy):**
  - gọi `check_final_prompt(prompt)` ngay trước `CloudflareImageClient.generate` (B.4);
  - lưu nháp bằng `save(..., must_exist=True, expected_saved_at=<giờ lưu đang có>)`; `DraftConflictError` hay `DraftGoneError` → dừng `conflict`;
  - gọi `clean_gaps` sau bước viết và sau khi tự sửa (LC-T144-2);
  - đổi `text_facets` (T-143) sang `ImageSlot.category`, `phase`.
- **T-150 (giao diện):**
  - hiện `summary_vi`, prompt, câu báo bằng chữ thuần (escape);
  - sửa prompt bằng `prompt_body` + `wrap_prompt`;
  - mở nháp gọi `check_generated_images`;
  - dấu vàng «AI chưa nhìn ảnh» cho alt ảnh thật.
- **Chỉ Huy:**
  - lớp 2 trong `cloudflare_images.check_prompt` (một dòng, chỉ ký tự in được; khuyến nghị B.4) nên giao ở T-149, vì phiếu đó sửa đường gọi Cloudflare;
  - duyệt R5 cho 15 dòng ở 6 file test cũ (mục «Đổi test cũ»).

## Câu hỏi cho chủ dự án

Không có.

## Lượt 2 (sau Soi Lỗi `c94fda7`)

| Mục | Nội dung |
|---|---|
| Ngày | 2026-12-04 (+07:00, giờ theo lệnh `date`) |
| Chỉ Huy B giao | Sửa SL-T145-1 (Trung bình) và SL-T145-4 (Thấp), gỡ `xfail` của hai lỗi này. Không sửa: SL-T145-2 (sang T-149), SL-T145-3 (phiếu dọn sau, T-147 ghi cách quay về 1.0), GN-1 → GN-4 (Lá Chắn xét) |
| R5 lượt 1 | Chỉ Huy B đã duyệt 15 dòng ở 6 file test cũ; lớp 2 của B.4 sang T-149 |

### Tóm tắt (cho chủ dự án)

- **Danh sách «chỗ nên bổ sung chất liệu thật» luôn lưu được vào nháp.** Câu có địa chỉ web hay email vẫn được giữ, không bị bỏ oan.
- **Câu mô tả ảnh dài quá nay báo đúng «dài quá»,** không còn báo nhầm «có link».
- **Anh/chị chưa phải làm gì.**

### SL-T145-1: đã sửa theo cách 2 Chỉ Huy B chọn

- **`DraftGap.sentence`** (`drafts.py`) nhận ký tự rộng 0 `AUTOLINK_BREAK`, và chỉ ở **đúng chỗ** `break_autolinks` chèn. Cách kiểm: `break_autolinks(unbreak_autolinks(câu)) == câu`, và phần còn lại là một dòng chữ thường (`_plain_line`). Ký tự vô hình khác, hay ký tự rộng 0 ở chỗ khác: vẫn bị từ chối như trước.
- **Siết thêm (lệch nhỏ, ghi rõ): câu có địa chỉ web, email chưa ngắt cũng bị từ chối.**
  - Câu phải chép nguyên văn từ thân bài, mà thân bài đã qua `clean_ai_text` (luôn ngắt), nên câu hợp lệ luôn ở dạng đã ngắt.
  - Nháp sửa tay mà câu có địa chỉ chưa ngắt thì có thể thành link bấm được khi hiện ở bước duyệt.
  - Đọc file gặp câu như vậy: bỏ cả phần `auto`, như mọi lỗi khác của `auto`; bài vẫn mở.
- **`need` không đổi:** không nhận ký tự vô hình nào, không link, email, số điện thoại.
- **`clean_gaps`** (`workflow.py`):
  - «cần gì»: qua `clean_ai_text`, rồi bỏ mọi ký tự Cf (gạch mềm, RLM, rộng 0, nối từ, BOM), rồi gom dấu cách. Ký tự Cf được bỏ **trước** khi dò số điện thoại và link, nên chen ký tự rộng 0 vào số không lách được;
  - câu: bỏ câu nhiều dòng (`splitlines`, bắt cả U+2028, U+2029) hay dài hơn 2.000 ký tự. Trần lấy từ `drafts.MAX_GAP_SENTENCE_CHARS`, không chép số;
  - chốt cuối: dựng thử `DraftGap`, không dựng được thì bỏ mục. Mục bị bỏ **không chiếm chỗ** trong 10 mục: tôi hiểu «đếm lại» là trần 10 chỉ tính mục được giữ. `DraftGap` nhập muộn trong hàm, vì `drafts.py` nhập `workflow.py` ngay đầu file.
- Gỡ `xfail` của `test_sl_t145_1_moi_muc_clean_gaps_giu_deu_luu_duoc_vao_nhap` (6 ca): qua.
- Test mới của Thợ Máy:
  - `test_sentence_with_web_address_is_kept_and_storable` (`www`, email, `https`): mục được **giữ**, câu mang ký tự rộng 0 như thân bài, dựng được `DraftGap`. Test của Soi Lỗi vẫn qua nếu mục bị bỏ, nên ca này ghim đúng ý «đừng bỏ cả mục»;
  - `test_invisible_marks_are_removed_from_need` (5 ký tự), `test_need_with_hidden_break_in_a_phone_number_is_dropped`, `test_sentence_over_two_lines_or_too_long_is_dropped`;
  - `test_final_gate_drops_what_the_draft_cannot_store_without_taking_a_slot`: 3 câu có RLM bị bỏ, vẫn giữ đủ 10 câu đúng;
  - `test_gap_sentence_keeps_the_break_the_body_has`: nháp lưu và mở lại giữ nguyên câu có ký tự rộng 0;
  - `test_gap_sentence_with_unbroken_link_in_file_drops_the_auto_part`;
  - 6 ca mới trong `BAD_AUTO`: ký tự rộng 0 sai chỗ, link chưa ngắt, email chưa ngắt, RLM, gạch mềm trong câu; ký tự rộng 0 trong «cần gì».

### SL-T145-4: đã sửa

- `_checked_field`, `wrap_prompt`, `check_final_prompt` kiểm độ dài theo trần của từng đường **trước** `prompt_problem`. `_assemble` đổi theo cho đồng bộ.
- Chọn cách này, không đổi `prompt_problem`: mỗi đường biết trần của mình, còn `prompt_problem` vẫn chỉ kiểm nội dung.
- Hệ quả: chữ quá trần mà còn lỗi khác (chữ số, link…) nay báo «dài quá»; trước đây báo lỗi nội dung. Lý do nào thì cũng bị chặn như nhau. `check_final_prompt` vẫn kiểm khung (`frame`) trước tiên.
- Gỡ `xfail` của `test_sl_t145_4_chu_dai_hon_1000_ky_tu_bao_dung_ly_do` (3 ca): qua.
- Test mới: `test_too_long_is_reported_before_other_problems_on_every_path`, 2 ca (700 và 1.260 ký tự có chữ số); cả ba đường báo `long`.

### Giữ nguyên

- `xfail` của SL-T145-2 (1 ca) và SL-T145-3 (2 ca).
- Khi T-149 sửa SL-T145-2: giữ cả `test_compare_and_write_hold_the_write_lock` lẫn test 6 luồng của Soi Lỗi (ghi chú D06).
- Không đổi test cũ của phiếu khác. Trong `tests/test_soi_loi_t145.py` chỉ gỡ 2 dấu `xfail` theo chỉ đạo, không sửa gì khác.

### Bằng chứng (lượt 2)

Máy Windows 11 của chủ dự án, Git Bash, worktree `wt-T-145`. Mọi lượt chạy bằng `uv run pytest <file> -p no:randomly -p no:cacheprovider -q`. Log bền ở `D:/ProMetal-ToolSEO/test-logs/` (ngoài repo). Sau mỗi lượt worktree không có thư mục `data/`.

```text
1. Test mới có bắt được lỗi không: chạy trên mã cũ (bản sao tạm = git archive c94fda7
   + 3 file test T-145 đã thêm ca; đã kiểm seo_app nạp từ bản sao)
   → 16 ca ghim hành vi mới đều hỏng trên mã cũ; 29 ca chặn có từ trước vẫn qua

2. 3 file T-145 + tests/test_soi_loi_t145.py (04/12)
   → 484 passed, 3 xfailed (SL-T145-2 ×1, SL-T145-3 ×2)

3. Test mọi nơi gọi DraftGap, clean_gaps, prompt_problem, has_link, wrap_prompt, kho nháp:
   132 file = 119 file lượt Soi Lỗi dùng (nhập drafts, workflow, content.models,
   images.prompt, kể cả nhập muộn; test_app_pages, test_t092; 6 test quét cả gói)
   + test của nơi gọi has_link (onpage.meta, onpage.links) + test T-153
   (danh sách: T-145-tho-may-luot2-files.txt; log: T-145-tho-may-luot2-p00 … p03b.log)
   p00  34 file, 04/12 16:10 → 16:23: 1995 passed, 15 skipped
   p01  34 file, 04/12 16:23 → 16:43: 5073 passed,  6 skipped, 10 xfailed
   p02  34 file, 04/12 16:43 → 17:12: 3608 passed,              4 xfailed
   p03  30 file: app tắt lúc 17:35 ngày 04/12, chạy dở; chạy lại 29/12, chia 2 nửa song song
        p03a 15 file, 29/12 16:34 → 16:55: 2185 passed
        p03b 15 file, 29/12 16:34 → 16:41: 1175 passed
   Mã không đổi giữa các phần: file mã và test sửa lần cuối 04/12 16:08, trước p00;
   commit WIP c547c1e (29/12) đúng bản đó
   cộng: 14.036 passed, 0 failed, 21 skipped (skipif có sẵn), 14 xfailed
   (11 có từ trước như lượt Soi Lỗi: R4-3 ×2, SL-T036-10, SL-T070-4 ×7, SL-T107-3;
   3 của SL-T145-2, SL-T145-3, giữ theo chỉ đạo)

4. uv run ruff check .                          → All checks passed!
   ruff format --check 13 file Python của phiếu → already formatted
   (tests/test_soi_loi_t016_t020.py chưa định dạng từ trước: bản bcfca4d cũng báo;
   lượt 1 chỉ đổi 1 con số trong file này theo R5)

5. Kiểm chữ 8 file lượt 2: không CR, BOM, Zl, Zp, Cf, ký tự điều khiển; đúng NFC

6. detect-secrets (PYTHONUTF8=1; chép 16 file T-145 đụng tới, kể cả báo cáo và test của Soi
   Lỗi, cùng file mồi tiếng Việt ra thư mục ngoài git; uvx detect-secrets scan --all-files .;
   quét cả bản bcfca4d của 9 file cũ để so)
   mồi: bắt đủ (AWS Access Key, Private Key)
   tests/test_soi_loi_t016_t020.py: 8 phát hiện (khóa giả của test cũ), trùng từng dòng,
     từng loại với bản bcfca4d
   15 file còn lại: 0 phát hiện
```
