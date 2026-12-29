# Báo cáo T-145 · Việc AI chữ ảnh cả bài, khuôn prompt ảnh, khuôn nháp 4 · Soi Lỗi

| Mục | Nội dung |
|---|---|
| Agent | Soi Lỗi (`soi-loi`) · model: Claude Opus 5.5 · dưới Chỉ Huy B |
| Phiếu | [T-145](../tickets/T-145-chu-anh-khuon-prompt-khuon-nhap-4.md) · đợt 2 · D · mức kiểm **đầy đủ**, Windows. Không gọi AI, Cloudflare thật; chỉ chạy test trong `wt-T-145` và bản sao tạm |
| Ngày nộp | 2026-12-04 (+07:00, giờ theo lệnh `date`) |
| Mã nguồn | `team/T-145` tại `062dd3c` (gốc `int/dot-1` `bcfca4d`). `main` `52453ed` chỉ khác gốc ở tài liệu |
| Lượt 2 | 2026-12-29 (`efac531`): **ĐẠT** · SL-T145-1, SL-T145-4 đã sửa đúng, 0 lỗi mới (mục «Lượt 2» cuối báo cáo) |
| Kết quả lượt 1 | **ĐẠT CÓ ĐIỀU KIỆN** · 0 Nghiêm trọng, 0 Cao, **1 Trung bình** (SL-T145-1), **3 Thấp** (SL-T145-2, SL-T145-4 mới; SL-T145-3 có từ trước). Mọi điều kiện Lá Chắn của phiếu có test chứng minh. **Đồng ý** để lớp 2 của B.4 sang T-149, kèm 3 điều kiện. 119 file test liên quan trên nhánh (4 phần): **13.030 qua, 0 hỏng**, 11 `xfail` có từ trước. Thử đột biến 43 chỗ bảo vệ chính: test Thợ Máy bắt 37, test Soi Lỗi bắt thêm 6 (2 sau khi làm chặt test), 0 sống. Gộp thử với `team/T-143`: 1.190 qua, 0 hỏng. |

## Tóm tắt (cho chủ dự án)

- **Phần chữ cho ảnh AI chạy đúng và an toàn.**
  - Câu mô tả ảnh do phần mềm tự ghép, tự kiểm. Câu có chữ số, link, số điện thoại, tên Pro-Metal, tên quận hay từ dễ làm máy vẽ chữ lên ảnh thì không gửi.
  - Câu mô tả bị sửa trong file nháp (37 cách sửa khác nhau) đều bị chặn trước khi tới Cloudflare.
  - Câu tóm tắt, alt, chú thích tiếng Việt không bao giờ được gửi sang Cloudflare (đã thử với máy chủ giả).
- **AI trả chữ hỏng không làm hỏng trang.** Đã thử 16 kiểu: rỗng, sai khuôn, thiếu, thừa, trùng, chữ dài 51.000 ký tự, ký tự lạ. Chỗ hỏng chỉ để trống chỗ đó, chỗ khác vẫn dùng được, không chép lời máy chủ.
- **Nháp cũ mở bình thường; nháp mới lên khuôn 4.** Hai tab cùng lưu một bài: tab sau bị chặn, không ghi đè.
- **Lưu ý khi quay về bản 1.0:** bản 1.0 không mở được nháp soạn bằng bản mới. Phần mềm báo «Nháp này bị hỏng…» nhưng nháp **không hỏng**: đừng bấm «Xóa». Cài lại bản mới là mở được, đủ nội dung (đã thử).
- **Lỗi:**
  - 1 lỗi Trung bình chưa ảnh hưởng gì hôm nay, nhưng phải sửa trước phiếu nối chế độ tự động (T-149). Danh sách «chỗ cần bổ sung chất liệu thật» có thể không lưu được vào nháp.
  - 3 lỗi Thấp: câu báo sai lý do (2 chỗ); hai lần lưu quá sát nhau thì một lần ghi đè có thể lọt.
- **Anh/chị chưa phải làm gì.**

## Việc 1 · Điều kiện Lá Chắn — **đạt**, kèm SL-T145-1, SL-T145-4

| Điều kiện | Kết luận | Bằng chứng |
|---|---|---|
| **LC-T144-5** khuôn `gaps` | **Đạt phần kiểm, lệch khuôn lưu (SL-T145-1).** Câu phải có thật trong phần (sai số phần thì tìm phần khác), ≤ 10 mục, «cần gì» qua `clean_ai_text` ≤ 200, không link, email, số điện thoại. Bảy kiểu liên lạc trong «cần gì» đều bị bỏ: di động có cách, `+84`, có chấm, viết liền, email, `www.`, `https://`. Link Markdown chỉ còn chữ. `gaps` không vào bài: `clean_draft(AutoDraft)` trả `Draft` thuần; `build_article` chỉ nhận phần bài; ngoài `drafts.py` không mã nào đọc `.auto` hay `.gaps` | `test_lc_t144_5_can_bo_sung_co_lien_lac_bi_bo` (7 ca), `test_lc_t144_5_link_markdown_trong_can_bo_sung_chi_con_chu`, `test_lc_t144_5_gaps_khong_vao_bai`; test của Thợ Máy |
| **LC-T153-1** chữ an toàn trong mã | **Đạt.** Test của Thợ Máy so hằng với chính bảng trong báo cáo Ngòi Bút và biên bản Lá Chắn T-153 (không chép tay vào test). Bỏ hay sửa `[image_prompt]` thì phần cố định vẫn áp. Đột biến các bộ kiểm đều bị bắt (Việc 4) | `test_safety_constants_are_copied_exactly_from_t153`, `test_system_prompt_is_copied_exactly_from_t153`, `test_choice_lists_are_exactly_the_t153_values`, `test_protection_stays_when_the_section_is_removed` |
| **LC-T153-2** vế người ở đuôi | **Đạt** (cách a). Đột biến «luôn đuôi không vế người» bị bắt. Lỗ hổng thiết kế: GN-2 | `test_tail_follows_component_six` |
| **LC-T153-3** `summary_vi` không tới Cloudflare | **Đạt, test mới.** Đi hết đường: AI giả → `image_texts` → `check_final_prompt` → client Cloudflare thật của T-142 với máy chủ giả. Thân JSON đúng hai khóa `prompt`, `steps`; `prompt` đúng từng ký tự. Không chữ nào của tóm tắt, alt, chú thích (kể cả dạng `\uXXXX`) nằm trong thân lệnh. Chỗ ảnh thật không có prompt, kể cả khi AI vẫn viết | `test_lc_t153_3_than_lenh_cloudflare_chi_co_prompt_va_steps`, `test_lc_t153_3_cho_anh_that_khong_co_gi_de_gui` |
| **LC-T153-4** ngân sách 600/900 | **Đạt.** Phần chữ tự do ≤ 600; cả prompt ≤ 900. Ba ví dụ tốt ghép đúng (653; 611 với đuôi không vế người, như lệch 5 của Thợ Máy; 673) | test của Thợ Máy; đột biến P18, P19 |
| **LC-T153-5** lời dặn việc chữ ảnh | **Đạt.** Lời dặn trong mã; mỗi chỗ một khung `<cho_anh_N>`. Thẻ khung viết kiểu khác không phá được khung: toàn góc, chen ký tự rộng 0, cách và viết hoa, thực thể HTML, thẻ giả số 9 | `test_khung_cho_anh_khong_bi_chu_la_pha`; test của Thợ Máy |
| **B.4** của Lá Chắn T-142 (LC-T141-18, LC-T140-9) | **Đạt phần của T-145; SL-T145-4.** `check_final_prompt` chặn đúng mã lý do cả 37 cách sửa prompt trong nháp mà vẫn giữ khung. Gọi theo thứ tự «kiểm rồi gửi» thì máy chủ giả nhận 0 lệnh. Các cách sửa gồm: thêm chữ sau đuôi, đổi kiểu ảnh, bỏ mệnh đề đầu, xuống dòng, U+2028, U+2029, NUL, ESC, ký tự đảo hướng, rộng 0, gạch mềm, BOM, ký tự thẻ, chữ số Ả Rập, toàn góc, La Mã, số mũ, tên miền, `www.`, email, Pro-Metal, tên quận có và không dấu hay viết dính, từ cấm số nhiều hay viết hoa, ngoặc kép, dài quá. Quét U+0000 → U+2FFF và 8 ký tự khác (6 ký tự ngoài BMP) chen vào phần giữa: không ký tự nào ngoài danh sách cho phép lọt | `test_b4_prompt_bi_sua_trong_nhap_khong_toi_cloudflare` (37 ca), `test_b4_prompt_dung_cua_ma_gui_nguyen_van`, `test_b4_moi_ky_tu_ngoai_danh_sach_cho_phep_deu_bi_chan` |

### Lớp 2 của B.4 (`cloudflare_images.check_prompt`): **đồng ý để sang T-149**

Lý do:

- hiện không có đường nào gọi `CloudflareImageClient.generate` trong `app/` hay `seo_app/` (grep: chỉ `registry.py` nhắc tên, không gọi);
- lớp 1 (`check_final_prompt`) là danh sách cho phép chữ ASCII, chặt hơn lớp 2 sẽ thêm;
- sửa `cloudflare_images.py` nằm ngoài mục «Được sửa» của phiếu.

Điều kiện (ghi vào phiếu T-149):

1. Mọi lệnh `generate` đi qua `check_final_prompt` ngay trước khi gọi. Áp cho prompt AI ghép, prompt sửa tay, prompt đọc lại từ nháp và nút «Tạo lại». Test bằng Cloudflare giả: prompt trong nháp bị sửa thì 0 lệnh.
2. Thêm lớp 2 vào `check_prompt`: một dòng, chỉ ký tự in được (chặn Cc, Cf, Cs, Zl, Zp). Chạy lại 4 file test T-142.
3. Lá Chắn T-149 đóng B.4.

## Việc 2 · Khuôn nháp 4 — **đạt**, kèm SL-T145-2, SL-T145-3

- **Khuôn 1, 2, 3 mở và lưu thành 4, không mất trường.** Các test cũ (đã đổi số theo R5) đi đủ ba khuôn và qua trong lượt chạy 4 phần:
  - `test_real_v1_draft_from_main_opens_and_resaves_as_v2` (nháp khuôn 1 thật từ `main`);
  - `test_old_draft_on_users_machine_opens_and_resaves_as_v3[1, 2]` (so mọi trường cũ còn nguyên, giữ trạng thái gửi);
  - `test_v2_draft_keeps_approved_image_hash_after_upgrade`, `test_schema_3_round_trip_with_plan_and_images`, `test_v3_draft_from_before_opens_unchanged`.
- **Khuôn 5 trở lên** bị từ chối (`DraftError`). Dòng trong kho giữ nguyên từng byte, vẫn hiện trong danh sách (test mới `test_nhap_khuon_moi_hon_bi_tu_choi_nhung_khong_mat`, 3 ca). Câu báo: «Nháp này bị hỏng nên không mở được (sai ở: schema_version).» Nháp không hỏng: SL-T145-3.
- **Quay về `v1.0`** (thử thật: worktree tạm ở nhãn `v1.0` `3d76ce7`, cùng `.venv`; script `sl145_rollback.py`). Cho Lá Chắn và Thư Ký (T-147):
  - mã T-145 tạo 2 nháp khuôn 4 (một nháp thường, một nháp có phần `auto` kèm `gaps`);
  - bản 1.0 **vẫn liệt kê** cả hai. Bấm mở thì báo «Nháp này bị hỏng nên không mở được (sai ở: schema_version).» (nháp thường) và «… (sai ở: schema_version, trường lạ).» (nháp có `auto`);
  - file nháp không bị cất sang một bên; bản 1.0 lưu thêm được nháp mới (khuôn 3);
  - mở lại bằng mã T-145: cả 3 nháp mở được, phần `auto` còn nguyên;
  - **rủi ro duy nhất:** câu «bị hỏng» làm chủ dự án bấm «Xóa» (bản 1.0 có nút xóa nháp), khi đó mất thật. T-147 nên ghi: «Quay về 1.0: nháp soạn bằng bản mới báo "bị hỏng" nhưng không hỏng; đừng xóa; cài lại bản mới là mở được».
- **`save(must_exist)` giữ đúng câu SQL cũ** `SELECT 1 FROM drafts WHERE id = ?` khi không kèm giờ.
  - `tests/test_t092_nhap_bi_xoa.py` không đổi (`git diff bcfca4d 062dd3c` trống) và qua; đột biến D13 cho `must_exist` dùng câu mới bị test T-092 bắt.
  - Nhánh mới `SELECT saved_at` chỉ chạy khi có giờ, trong cùng `BEGIN IMMEDIATE`.
- **So giờ lưu.**
  - Thợ Máy đã thử: hai tab, nháp bị xóa ở tab khác, khóa ghi lúc so.
  - Thêm (test mới): 6 luồng (6 kho trên cùng file) cùng ghi với cùng giờ đã biết: đúng 1 luồng ghi được, 5 luồng `DraftConflictError`, kho giữ bản của luồng thắng.
  - Giờ sai kiểu (chuỗi ISO, số, `True`, `0`, giờ không múi giờ): `DraftError` trước khi mở kho, không ghi.
  - Lỗ hổng: SL-T145-2.
- **R5: đạt.** Đúng 15 dòng ở 6 file test cũ, chỉ đổi số khuôn 3 → 4 và khuôn lạ 4 → 5:
  - `test_drafts_images.py` 4 dòng; `test_soi_loi_t016_t020.py` 1; `test_soi_loi_t041.py` 2;
  - `test_soi_loi_t055.py` 3; `test_soi_loi_t100.py` 1; `test_t100_drafts_plan.py` 4.

  `git diff --name-status bcfca4d 062dd3c -- tests/` chỉ có 6 file sửa và 3 file mới. Không ca nào bị bỏ, tắt, gỡ `xfail` hay nới phép so. Số 4 bỏ khỏi danh sách «khuôn lạ» là bắt buộc, vì 4 nay là khuôn hiện tại.
- **Khác:**
  - ảnh AI tạo trong app ghi `source: "that"` (AI hay file bị sửa) vẫn đọc thành ảnh AI (`test_anh_ai_tao_trong_app_luon_mang_nhan_ai`);
  - phần `auto` trong file có mục chỗ thiếu sai thì bỏ cả phần `auto`, bài vẫn mở. Đã thử 8 kiểu sai: «cần gì» có link, số điện thoại hay dài hơn 200 ký tự; câu có ký tự đảo hướng, xuống dòng hay dài hơn 2.000 ký tự; số phần âm hay `true` (`test_draftgap_va_autostate_tu_choi_du_lieu_la_tu_file`).

## Việc 3 · Chữ AI trả về — **đạt**

- **16 kiểu kết quả lạ** của việc chữ ảnh:
  - kiểu dữ liệu sai: `None`, `dict`, `list`, chuỗi lời máy chủ `<html>500</html>`, `items` rỗng hay `None`, phần tử không phải `ImageText`;
  - số chỗ sai: `slot` là `True` hay `"1"`, số chỗ lạ, âm hay 0, trùng, thiếu, thừa, đảo thứ tự;
  - chữ lạ: alt, chú thích, tóm tắt dài 51.000 ký tự; chữ có ký tự đảo hướng, rộng 0, xuống dòng, U+2028, `<script>`, link Markdown, ảnh Markdown.

  Không lần nào ném lỗi. Kết quả luôn đủ 2 chỗ, đúng thứ tự, đúng loại ảnh. Mọi chữ là một dòng sạch (không Cc, Cf, Cs, Zl, Zp), trong trần (alt ≤ 125, chú thích ≤ 200, tóm tắt ≤ 140). Không chép lời máy chủ. Chỗ ảnh AI dùng được luôn mở đầu «Minh họa» / «Ảnh minh họa (AI)», và prompt qua kiểm cuối. Chỗ hỏng thì mọi chữ trống, đúng mã lý do từng ca: sai kiểu dữ liệu → `shape`; không có mục hợp lệ cho chỗ đó → `missing`; hai mục cho một chỗ → `duplicate`; mục thừa, đảo thứ tự, chữ dài, ký tự lạ → vẫn dùng được (`test_chu_ai_tra_ve_la_khong_lam_hong_trang`). Phần tử dựng tay mang `slot=True` không bị coi là chỗ 1 (`test_so_cho_kieu_bool_khong_duoc_coi_la_cho_1`; JSON `true` thì pydantic đã đổi thành 1).
- `AIError` sai khuôn kèm lời máy chủ: hai chỗ `shape`, không chép lời (`test_loi_sai_khuon_khong_chep_loi_may_chu`).
- 13 kiểu chữ lạ ở từng trường tự do (65 ca): trống, 5.000 ký tự, NUL, đảo hướng, xuống dòng, thẻ khung, JSON, tiếng Việt, emoji, tên quận, chữ số, dấu câu thừa. `compose_prompt` chỉ có hai kết cục: `PromptError`, hay prompt qua kiểm cuối (`test_truong_tu_do_la_chi_ra_prompterror_hoac_prompt_sach`).
- Lời báo của mọi chỗ trống là câu cố định (`SLOT_PROBLEMS`, `PROMPT_PROBLEMS`); `detail` chỉ là mã. Lỗ nhỏ: SL-T145-4 (mã lý do sai khi chữ dài hơn 1.000 ký tự).

## Việc 4 · Thử đột biến — **43 đột biến, 0 sống**

Bản sao tạm (`git archive HEAD` + file test Soi Lỗi + `docs/team/reports`), mỗi lần một đột biến, trả file gốc giữa các lần. Chạy test Thợ Máy trước (3 file T-145 + test T-092, `-x`); sống thì chạy test Soi Lỗi. Chỉ «failed» (hay `XPASS(strict)`) mới tính là bắt, «error» là lỗi dựng. Bản gốc chạy trước: Thợ Máy 340 qua, Soi Lỗi 142 qua, 12 `xfail`; `seo_app` nạp từ bản sao.

| Kết quả | Số | Đột biến |
|---|---|---|
| Test Thợ Máy bắt | 37 | **Bộ kiểm prompt:** P01 bỏ «một dòng»; P02 bỏ Cf khỏi «vô hình»; P03 chỉ chặn chữ số `Nd`; P04 cho ngoặc kép; P05 bỏ dò link; P06 bỏ tên doanh nghiệp; P07 bỏ tên quận; P08 từ cấm bỏ hậu tố; P09 luôn đuôi không vế người; P10 kiểm cuối bỏ khung; P11 bỏ trần 900; P12 bỏ bộ kiểm; P18 trường vượt trần; P19 tổng chữ tự do vượt 600. **Kết quả AI:** P13 tóm tắt giữ link; P14 trùng thì lấy mục đầu; P16 chỗ ảnh thật có prompt; P17 khung không vô hiệu thẻ. **`image_texts`:** W01 không tắt tìm web; W02 nuốt mọi lỗi AI; W03 bỏ kiểm kiểu kết quả; W04 gửi quá 8 chỗ. **`clean_gaps`:** W05 bỏ kiểm số điện thoại; W06 bỏ kiểm link; W07 giữ câu không có thật; W08 bỏ trần 10; W09 «cần gì» quá 200. **Khuôn nháp:** D01 `DraftGap` bỏ kiểm liên lạc; D03 mã dừng lạ; D04 `save` bỏ so giờ; D05 so giờ bằng chữ; D07 nhận khuôn lạ; D09 ảnh thư mục mang trường ảnh AI; D10 `steps` nhận `True`; D11 mất ảnh vẫn giữ «đã duyệt»; D13 `must_exist` dùng câu SQL mới (test T-092 bắt); D14 `auto` hỏng làm hỏng cả nháp |
| Chỉ test Soi Lỗi bắt | 4 | D02 `_plain_line` cho ký tự Cf; **D06 `save` bỏ `BEGIN IMMEDIATE`** (chỉ test 6 luồng bắt; chạy lại vẫn vậy); **D08 ảnh AI tạo trong app không bị ép nhãn «ai»**; D15 câu chỗ thiếu bỏ trần 2.000. Với D02, D15, ca đầu tiên hỏng là `xfail` SL-T145-1 đổi sang qua. Chạy riêng ca đọc file `test_draftgap_va_autostate_tu_choi_du_lieu_la_tu_file` thì ca này cũng bắt cả hai (`T-145-soi-loi-dot-bien-lai-3.log`) |
| Sống lượt đầu, bắt sau khi làm chặt test Soi Lỗi | 2 | P15 nhận `slot` kiểu `bool` (phần tử dựng tay; JSON `true` pydantic đã đổi thành 1); D12 nhận giờ không múi giờ (vẫn không ghi, nhưng báo «lệch» thay vì «phải có múi giờ»). Chạy lại (`T-145-soi-loi-dot-bien-lai.log`, bản gốc 340 + 143 qua): cả hai bị test Soi Lỗi bắt |
| Sống cả hai | 0 | |

**Ghi chú về D06.** Test `test_compare_and_write_hold_the_write_lock` của Thợ Máy không phân biệt được `BEGIN` thường với `BEGIN IMMEDIATE`. File nháp chạy chế độ `journal_mode = delete`, nên chỉ khóa đọc của câu `SELECT` cũng đủ làm lần ghi của kết nối kia báo «bận». Test 6 luồng của Soi Lỗi bắt được: không có khóa ghi từ đầu thì hai luồng cùng đọc giờ cũ. Đề nghị Thợ Máy giữ cả hai test khi sửa SL-T145-2.

Lượt đầu bị bỏ (đã dừng): bản sao thiếu `docs/team/reports`, nên test so hằng với báo cáo T-153 hỏng ngay ở bản gốc. Mọi đột biến của lượt đó «bị bắt» oan. Đã thêm thư mục, chạy lại từ bản gốc.

## Việc 5 · Test mọi nơi gọi — **13.030 qua, 0 hỏng**

- Danh sách 119 file test (`D:/ProMetal-ToolSEO/test-logs/T-145-soi-loi-files.txt`):
  - grep mọi file nhập `drafts`, `workflow`, `content.models`, `images.prompt`, kể cả nhập muộn;
  - cộng `test_app_pages.py`, `test_t092_nhap_bi_xoa.py`;
  - cộng 6 test quét cả gói (`test_google_service_account`, `test_images_process`, `test_soi_loi_t034`, `test_soi_loi_t106`, `test_tracking_model`, `test_wordpress_release`).
- Chạy 4 phần (31, 30, 31, 27 file), log bền `D:/ProMetal-ToolSEO/test-logs/T-145-soi-loi-nhanh-lo00..03.log`.

| Phần | File | Kết quả | Giờ chạy (+07:00) |
|---|---|---|---|
| lo00 | 31 | 1.869 qua, 15 bỏ qua | 13:58 → 14:09 |
| lo01 | 30 | 4.701 qua, 6 bỏ qua, 10 `xfail` | 14:09 → 14:27 |
| lo02 | 31 | 3.518 qua, 1 `xfail` | 14:27 → 14:58 |
| lo03 | 27 | 2.942 qua | 14:58 → 15:23 |
| **Cộng** | **119** | **13.030 qua, 0 hỏng, 0 `XPASS`, 21 bỏ qua, 11 `xfail`** | |

- 11 `xfail` đều có từ trước: R4-3 ×2, SL-T036-10 ×1, SL-T070-4 ×7, SL-T107-3 ×1.
- 21 bỏ qua đều do `skipif` có sẵn. Đã xem lý do (`-rs`) 7 ca ở 4 file nháp: «tạo symlink trên Windows cần quyền đặc biệt», «symlink thử trên Mac/Linux», «quyền kiểu POSIX». T-145 không thêm `skip` nào.

- File mới `tests/test_soi_loi_t145.py` (155 ca) chạy riêng: **143 qua, 12 `xfail`**, dưới 1 phút (chạy thêm một lần thứ tự ngẫu nhiên cùng 3 file T-145: 453 qua, 12 `xfail`). `--runxfail`: cả 12 hỏng đúng lý do ghi ở mục Lỗi mới.
- Không đụng `data/` thật. Móc kiểm `sys.addaudithook` (plugin `audit_data.py` của T-138) chạy 3 file T-145 + file Soi Lỗi (455 qua tính cả ca đối chứng, 12 `xfail`), kèm một ca đối chứng ghi thật: chỉ ghi nhận đúng 4 thao tác của ca đối chứng. Không lần mở, tạo, xóa nào trong `wt-T-145/data` hay `ProMetal-ToolSEO/data`; thư mục `wt-T-145/data` không có trước và sau mọi lượt chạy.
- `ruff check`, `ruff format --check` file test mới: sạch. detect-secrets: quét bản sao tạm (`PYTHONUTF8=1`, `--all-files`) gồm báo cáo, file test và một file mồi: mồi ra 3 phát hiện (Secret Keyword, Base64, AWS), hai file mới 0.

## Gộp thử — **không xung đột, không hỏng**

- **`main` `52453ed`** = gốc `bcfca4d` + 1 commit chỉ sửa tài liệu (10 file, «ghi sổ gộp đợt 1»). `git merge-tree` với `team/T-145`: không xung đột. Mã giống hệt nhánh nên không chạy lại test.
- **`team/T-143` `f67f4e0`** (đang làm, chưa qua Lá Chắn, cùng gốc `bcfca4d`).
  - Nhánh này thêm `autopick.py`, `image_usage.py`; thêm vào `tags.py` (trong đó có `text_facets` mà T-149 sẽ nối vào `ImageSlot`, xem lệch 2 của Thợ Máy); sửa `tests/conftest.py`.
  - `git merge-tree`: không xung đột chữ.
  - Bản gộp (worktree tạm, commit `19a9246` không đẩy) chạy 10 file: 3 file T-145, Soi Lỗi T-145, T-092, 4 file T-143, `test_images_tags.py`. Kết quả: **1.190 qua, 1 bỏ qua, 12 `xfail`** (đều của Soi Lỗi T-145), 0 hỏng, 10 phút. Đã kiểm `seo_app` nạp từ bản gộp; worktree tạm đã gỡ.

## Lỗi mới

| Mã | Mức | Mô tả | Test |
|---|---|---|---|
| **SL-T145-1** | Trung bình | **`clean_gaps` giữ lại mục mà khuôn lưu nháp `DraftGap` từ chối.** T-149 sẽ lưu kết quả của `clean_gaps` vào `AutoState.gaps`, khi đó lượt chạy không lưu được nháp (`ValidationError`, hay `DraftError` «dữ liệu sai khuôn»). Có 6 ca thật: (1) câu có `www.` hay (2) email: thân bài đi qua `clean_ai_text` có ký tự rộng 0 (Cf), `clean_gaps` chèn đúng ký tự đó vào câu để so, `DraftGap` cấm Cf; (3) câu chép qua chỗ xuống dòng; (4) câu dài hơn 2.000 ký tự; (5) «cần gì» có gạch mềm hay (6) dấu RLM: `clean_ai_text` giữ, `DraftGap` cấm. Ca (1), (2) chắc chắn xảy ra khi AI chép câu có địa chỉ web hay email. Chưa có đường gọi nên hôm nay chưa ảnh hưởng | `test_sl_t145_1_moi_muc_clean_gaps_giu_deu_luu_duoc_vao_nhap` (6 ca, `xfail(strict=True)`; `--runxfail`: `DraftGap` báo «phải là một dòng chữ thường» ×5, «at most 2000 characters» ×1) |
| **SL-T145-2** | Thấp | **So giờ lưu không thấy lần ghi xen giữa khi hai lần lưu rơi vào cùng một nhịp đồng hồ.** Giờ lưu lấy từ `datetime.now()`. Python 3.12 trên Windows đọc `GetSystemTimeAsFileTime` (nhịp danh định 15,6 ms; máy chủ dự án lúc đo 0,5 ms): 199.925/200.000 lần gọi liền nhau trả cùng giá trị; một lần lưu nháp mất ~11 ms; 1/300 lần lưu liền nhau trùng giờ. Ví dụ: lượt chạy lưu bản A, tab B mở bài, lượt chạy lưu tiếp trong cùng nhịp (giờ không đổi), tab B lưu bản cũ với giờ đã biết. Kết quả: tab B ghi đè, không báo lệch. Hiếm, nhưng mất dữ liệu im lặng | `test_sl_t145_2_luu_cung_nhip_dong_ho_khong_ghi_de_ban_moi` (`xfail(strict=True)`, đồng hồ thô giả bằng `tzinfo`; `--runxfail`: «DID NOT RAISE DraftConflictError»). Đối chứng: `test_dong_ho_tho_van_so_dung_khi_gio_khac` |
| **SL-T145-3** | Thấp, có từ trước | **Nháp của bản app mới hơn bị báo «Nháp này bị hỏng nên không mở được (sai ở: schema_version)».** Nháp không hỏng. Câu này dễ làm người dùng bấm «Xóa» khi quay về bản cũ. Bản 1.0 cũng vậy (đã thử, Việc 2), nên không sửa được cho 1.0. Phiếu T-145 cấm sửa thêm `drafts.py`, nên không thuộc lỗi của Thợ Máy | `test_sl_t145_3_nhap_khuon_moi_hon_khong_bi_bao_la_hong` (2 ca, `xfail(strict=True)`) |
| **SL-T145-4** | Thấp | **Chữ dài hơn 1.000 ký tự bị báo «Prompt có link, email hay số điện thoại» thay vì «dài quá».** `has_link` coi chữ dài hơn `MAX_SCAN_CHARS` (1.000) là có link, cách «không dò được thì chặn», đúng. Nhưng `prompt_problem` kiểm link trước khi các hàm gọi kiểm độ dài. Gặp ở ba đường: người dùng dán phần giữa dài khi sửa tay (`wrap_prompt`), AI viết một trường rất dài (`compose_prompt`, chỗ ảnh báo `detail="link"`), prompt nháp bị sửa (`check_final_prompt`). Vẫn bị chặn, chỉ sai lý do | `test_sl_t145_4_chu_dai_hon_1000_ky_tu_bao_dung_ly_do` (3 ca, `xfail(strict=True)`; `--runxfail`: `'link' == 'long'`). Đối chứng dưới 1.000 ký tự: `test_chu_dai_duoi_1000_ky_tu_bao_dung_la_dai_qua` |

Gợi ý sửa:

- **SL-T145-1:** sửa trước khi T-149 nối `clean_gaps` vào `AutoState`, ở lượt 2 T-145 (việc nhỏ) hoặc thành điều kiện của T-149. Hai cách:
  - `clean_gaps` chỉ giữ mục dựng được `DraftGap`;
  - hoặc `DraftGap.sentence` nhận đúng ký tự rộng 0 mà `break_autolinks` chèn (thân bài cũng có ký tự đó, cần để tô câu), còn `clean_gaps` bỏ Cf khỏi «cần gì» và bỏ câu nhiều dòng hay quá 2.000 ký tự.

  Gỡ `xfail` khi xong.
- **SL-T145-2:** trong giao dịch `BEGIN IMMEDIATE`, nếu giờ mới ≤ giờ đang có trong kho thì lấy giờ trong kho + 1 µs (giờ lưu luôn tăng). Hoặc thêm số lần lưu tăng dần để so thay giờ. Làm cùng T-149, trước khi có hai nơi cùng ghi.
- **SL-T145-3:** phiếu sau. Khuôn lớn hơn `SCHEMA_VERSION` thì báo riêng, ví dụ «Nháp này được lưu bằng bản phần mềm mới hơn; mở bằng bản mới, đừng xóa». T-147 ghi cách quay về bản 1.0 (Việc 2).
- **SL-T145-4:** kiểm độ dài trước `prompt_problem` trong `_checked_field`, `wrap_prompt`, `check_final_prompt`; hoặc `prompt_problem` trả `long` khi dài hơn 1.000 ký tự.

## Ghi nhận

- **GN-1 · Từ gợi chữ ngoài danh sách cấm.** Các chữ sau qua bộ kiểm: «a shop sign reading SUA CUA SAT», «signboard with large painted letters», «poster», «sticker with words», «the word open painted», «license plate», «business card», «neon writing», số đọc bằng chữ («call zero nine one two…»). «SUA CUA SAT» thiếu «chua» nên cũng không bị coi là tên doanh nghiệp.
  - Danh sách từ cấm đúng LC-T140-9, nên đây không phải lỗi của T-145.
  - Lời dặn hệ thống đã cấm nhắc «chữ, biển hiệu, biển số xe…»; lớp duyệt ảnh vẫn đỡ (LC-T140-15).
  - Kiến nghị Lá Chắn, Ngòi Bút xét thêm từ, như `sign` có ngữ cảnh, `signage`, `signboard`, `poster`, `sticker`, `plate`, `letters`, `words`, `writing`, `reading`, `saying`, số đếm tiếng Anh. Cẩn thận cụm thường gặp «signs of rust». Nên thử trong lần gọi Cloudflare thật (LC-T153-6).
- **GN-2 · «Empty scene» mà trường tự do tả người.** Ví dụ: vật chính «a smiling technician facing the camera», tình trạng «his face in sharp focus».
  - Mã nhận và ghép đuôi không vế người, đúng LC-T153-2 cách a. Prompt cuối vì vậy không còn câu «any person small and facing away».
  - Lời dặn hệ thống đã cấm («Người… chỉ chọn trong danh sách», «không nhắc mặt người») nhưng mã không kiểm.
  - `check_final_prompt` cũng nhận đuôi nào cũng được, không biết thành phần 6 trong phần giữa.
  - Kiến nghị: kiểm từ chỉ người, mặt ở trường tự do (ít nhất khi «Empty scene»), hay đưa ca này vào LC-T153-6.
- **GN-3 · Tổng đài 8 số lọt.** `personal_info` không bắt «1900 1234» (có từ trước, như ghi chú SL-T056), nên «cần gì» của chỗ thiếu có thể giữ số đó. Chỉ hiện ở bước duyệt, không lên website.
- **GN-4 · Một giá trị chọn ngoài danh sách ở một chỗ làm cả lần gọi thành `shape`.** Lý do: khuôn `Literal` nằm trong schema, lớp AI báo sai khuôn cho cả câu trả lời. Đúng phiếu («hay các chỗ của lần gọi»); Gemini, OpenAI ép giá trị theo danh sách nên hiếm gặp.

## Bằng chứng

- Thăm dò (scratchpad, chép vào ghi chú chung `T-145-soi-loi-scripts/`):
  - `sl145_probe.py`: `clean_gaps` → `DraftGap`, «Empty scene», từ gợi chữ, nhãn ảnh AI, khuôn 5;
  - `sl145_rollback.py`: quay về `v1.0`;
  - `sl145_mutate.py`: đột biến;
  - `run_lots.sh`: chạy 4 phần;
  - `tom_tat_log.py`: tóm tắt log đột biến, log 4 phần;
  - `test_doi_chung_audit.py`: ca đối chứng của móc kiểm `data/`.
- Log bền ở `D:/ProMetal-ToolSEO/test-logs/`:
  - `T-145-soi-loi-nhanh-lo00..03.log`, `T-145-soi-loi-nhanh-run.log`: chạy 4 phần;
  - `T-145-soi-loi-test-moi.log`, `T-145-soi-loi-runxfail.log`: test mới, `--runxfail`;
  - `T-145-soi-loi-dot-bien.log`, `T-145-soi-loi-dot-bien-lai.log`, `-lai-2.log`, `-lai-3.log`: đột biến, chạy lại sau khi làm chặt test;
  - `T-145-soi-loi-gop-thu-t143.log`: gộp thử với `team/T-143`;
  - `T-145-soi-loi-audit-data.txt`: móc kiểm `data/`.
- Chỉ commit báo cáo này và `tests/test_soi_loi_t145.py`. Không sửa mã của Thợ Máy.

## Lượt 2 (rút gọn: chỉ phần sửa)

| Mục | Nội dung |
|---|---|
| Ngày | 2026-12-29 (+07:00, giờ theo lệnh `date`) |
| Mã nguồn | `team/T-145` `c94fda7..efac531` (`c547c1e` sửa mã và test, `efac531` bằng chứng). Sửa ở `drafts.py` (`DraftGap.sentence`), `workflow.py` (`clean_gaps`), `prompt.py` (thứ tự kiểm độ dài), 3 file test T-145; trong `tests/test_soi_loi_t145.py` chỉ gỡ 2 dấu `xfail` |
| Kết quả | **ĐẠT** · SL-T145-1 (Trung bình) và SL-T145-4 (Thấp) **đã sửa đúng**, 0 lỗi mới, 3 ghi nhận. `xfail` của SL-T145-2, SL-T145-3 còn nguyên. 9 file test T-145 và nơi gọi thẳng: **1.399 qua, 0 hỏng**, 3 `xfail`. Thử đột biến 9 chỗ vừa sửa: test Thợ Máy bắt 7, 2 sống là đột biến tương đương. |

### Tóm tắt (cho chủ dự án)

- **Danh sách «chỗ nên bổ sung chất liệu thật» nay luôn lưu được vào nháp.** Câu có địa chỉ web hay email vẫn được giữ, mở lại nháp vẫn y nguyên và vẫn tô đúng chỗ trong bài.
- **Câu mô tả ảnh dài quá nay báo đúng «dài quá».** Câu dài có link vẫn bị chặn như trước.
- Không có lỗi mới. Anh/chị chưa phải làm gì.

### SL-T145-1 — **đã sửa**

- **`DraftGap.sentence` nhận ký tự rộng 0 chỉ ở đúng chỗ `break_autolinks` chèn.** 24 ca bị từ chối (test mới `test_l2_draftgap_tu_choi_rong_0_sai_cho_link_chua_ngat_va_cf_khac`):
  - ký tự rộng 0 sai chỗ: đầu câu, cuối câu, giữa từ, sau «www» mà không đứng trước «.», trước «//» mà không sau «:/», hai ký tự liền;
  - địa chỉ chưa ngắt: `www.`, `https://`, email, email viết bằng mã «&#64;»;
  - xuống dòng, U+2028;
  - 12 ký tự Cf khác: ZWNJ, ZWJ, LRM, RLM, RLO, LRI, nối từ, BOM, gạch mềm, U+180E, ALM, ký tự thẻ.
- **Mọi mục `clean_gaps` giữ đều lưu được vào nháp và mở lại y nguyên.** Đã thử 11 dạng câu có link (test mới `test_l2_cau_co_link_duoc_giu_khop_than_bai_luu_mo_lai_y_nguyen`):
  - `www.`, `https://`, `HTTPS://` viết hoa, có cổng `:8080`;
  - email, email có «+», hai link một câu (có `?y=1&z=2`);
  - link trong ngoặc, link in đậm, email viết bằng mã «&#64;», câu AI chép từ bản đã ngắt.

  Cả 11 dạng: `clean_gaps` giữ; câu nằm trong thân bài sau `clean_ai_text`, nên tô được; lưu vào nháp rồi mở lại giống từng ký tự.
- **Ngắt và bỏ ngắt là nghịch đảo của nhau.** Thử 1.500 câu ghép ngẫu nhiên từ mảnh link, email, mã ký tự, ký tự ngắt có sẵn (`test_l2_ngat_bo_ngat_la_nghich_dao_nen_phan_siet_khong_bo_oan`, hạt giống cố định):
  - `break_autolinks(unbreak_autolinks(câu đã ngắt)) == câu đã ngắt` ở mọi câu;
  - `DraftGap` nhận câu đã ngắt; chỉ từ chối khi còn ký tự rộng 0 sai chỗ.
- **9 ca gỡ `xfail` đúng:** diff `tests/test_soi_loi_t145.py` chỉ bỏ 6 dòng của 2 dấu `xfail`, không đổi phép so nào. Cả 9 ca qua: SL-T145-1 ×6, SL-T145-4 ×3.

### Phần siết thêm: câu có địa chỉ chưa ngắt bị từ chối — **không làm mất gợi ý nào trong lượt chạy thật**

- **Trong lượt chạy thật, câu chưa ngắt tới `clean_gaps` thường xuyên.** AI viết bài và `gaps` trong cùng một câu trả lời, nên câu AI chép có địa chỉ ở dạng thô (`www.example.vn`).
- **Nhưng `clean_gaps` tự ngắt câu** (`break_autolinks`) trước khi so với thân bài và trước khi dựng `DraftGap`. Thêm vào đó, ngắt và bỏ ngắt là nghịch đảo (mục trên), nên `DraftGap` không bao giờ thấy câu chưa ngắt từ `clean_gaps`. Thử thật: cả 11 dạng câu có link đều được giữ.
- **Phần siết chỉ chặn nháp bị sửa tay.** Khi đó cả phần `auto` bị bỏ, bài vẫn mở (test của Thợ Máy).
- **Gợi ý có thể mất, nhưng không do phần siết:**
  - (a) Câu có ký tự vô hình khác mà thân bài vẫn giữ. `clean_ai_text` giữ mọi ký tự Cf (đã thử 13 loại). Ví dụ emoji ghép (người + cờ lê, nối bằng ZWJ U+200D), dấu RLM. Câu đó khớp thân bài nhưng khuôn lưu không nhận, nên chốt cuối bỏ: mất dấu «Nên bổ sung» của câu ấy, không lỗi (test mới `test_l2_cau_co_ky_tu_vo_hinh_trong_than_bai_bi_bo_khong_loi`). Trước lượt 2, ca này làm hỏng lượt chạy (SL-T145-1).
  - (b) Câu có link Markdown, `<https://…>`, thẻ `<a>`. Thân bài sau `clean_ai_text` khác câu AI chép, nên câu bị bỏ ở bước «câu có thật trong bài». Có từ trước, như `clean_flags`.

### SL-T145-4 — **đã sửa**

- Cả ba đường (`wrap_prompt`, `compose_prompt` qua `_checked_field`, `check_final_prompt`) kiểm độ dài trước bộ kiểm, báo `long` «Prompt (hay một thành phần của prompt) dài quá giới hạn.».
- **Chữ dài có link thật vẫn bị chặn** (test mới `test_l2_chu_dai_co_link_that_van_bi_chan_bao_dai_qua`, 3 ca: `www.`, `https://`, tên miền trần): dài hơn 1.000 ký tự thì cả ba đường báo «dài quá»; cùng link trong chữ ngắn thì cả ba đường báo đúng `link`.
- `_assemble` đổi thứ tự theo cho đồng bộ: không đổi gì quan sát được, vì chuỗi ghép tối đa 883 ký tự (đột biến L09 bên dưới).

### `xfail` còn lại — **đúng**

`test_sl_t145_2_luu_cung_nhip_dong_ho_khong_ghi_de_ban_moi` (1 ca) và `test_sl_t145_3_nhap_khuon_moi_hon_khong_bi_bao_la_hong` (2 ca) vẫn `xfail(strict=True)`, lý do không đổi.

### Thử đột biến lượt 2 — **9 đột biến: 7 bị bắt, 2 tương đương**

Bản sao tạm (`git archive` HEAD + file test Soi Lỗi + `docs/team/reports`), mỗi lần một đột biến, chạy một lượt một lúc. Test Thợ Máy (3 file T-145, `-x`) trước; sống thì test Soi Lỗi. Bản gốc chạy trước: Thợ Máy 332 qua, Soi Lỗi 192 qua và 3 `xfail`; `seo_app` nạp từ bản sao. Log: `T-145-soi-loi-l2-dot-bien.log`.

| Kết quả | Số | Đột biến (ca bắt đầu tiên) |
|---|---|---|
| Test Thợ Máy bắt | 7 | L01 `DraftGap` bỏ phép so với bản ngắt lại (`test_bad_auto_fields_are_refused[gap-cau-link-chua-ngat]`); L02 `DraftGap` bỏ bước gỡ ngắt (`test_sentence_with_web_address_is_kept_and_storable[www]`); L03 `clean_gaps` bỏ chốt cuối dựng `DraftGap` (`test_final_gate_drops_what_the_draft_cannot_store_without_taking_a_slot`); L04 «cần gì» không bỏ ký tự Cf (`test_invisible_marks_are_removed_from_need[gach-mem]`); L06, L07, L08 kiểm độ dài sau bộ kiểm ở `_checked_field`, `wrap_prompt`, `check_final_prompt` (`test_too_long_is_reported_before_other_problems_on_every_path[duoi-1000]`) |
| Sống cả hai (tương đương) | 2 | L05 `clean_gaps` bỏ kiểm câu nhiều dòng: chốt cuối `DraftGap` vẫn bỏ câu đó, kết quả y hệt (lớp đỡ kép). L09 `_assemble` kiểm độ dài sau bộ kiểm: chuỗi ghép tối đa 883 ký tự (trần từng trường; phần sửa tay ≤ 600), không bao giờ tới ngưỡng 1.000 của `has_link`, nên không quan sát được |

### Test lượt 2

- 9 file (3 file T-145, `test_soi_loi_t145.py`, `test_sanitize_autolink.py`, `test_soi_loi_t031.py`, `test_publish_markdown.py`, `test_t153_cau_hinh_anh.py`, `test_t092_nhap_bi_xoa.py`): **1.399 qua, 0 hỏng**, 3 `xfail` (SL-T145-2, SL-T145-3), 17:04 → 17:08. Log `T-145-soi-loi-l2-lien-quan.log`. Không có thư mục `data/` trong worktree.
- `tests/test_soi_loi_t145.py`: **192 qua, 3 `xfail`**. 40 ca mới của lượt 2 qua hết.
- Không chạy lại 132 file: Chỉ Huy B đã đối chiếu log của Thợ Máy (14.036 qua, 0 hỏng).
- `ruff check`, `ruff format --check` file test: sạch. Không CR, không ký tự lạ.
- detect-secrets: quét bản sao tạm (`PYTHONUTF8=1`, `--all-files`) gồm báo cáo, file test và một file mồi: mồi ra 3 phát hiện (Secret Keyword, Base64, AWS), hai file 0.

### Ghi nhận lượt 2

- **GN-L2-1 · Gợi ý mất lặng lẽ khi câu có ký tự vô hình** (mục (a) ở trên). Hiếm, không hại an toàn. T-149 đã có LC-T144-2: đếm mục bị bỏ vào ghi chú lượt chạy. Nên đếm cả mục chốt cuối bỏ.
- **GN-L2-2 · Khuôn lưu `DraftGap` gắn với cách ngắt hiện tại của `break_autolinks`.** Nếu sau này `_AUTOLINK_CUT` ngắt thêm kiểu link mới, câu đã lưu trong nháp cũ (ngắt theo luật cũ) sẽ không còn qua `break_autolinks(unbreak_autolinks(câu)) == câu`. Khi đó mở nháp cũ là mất cả phần `auto`. Thân bài cũ cũng ngắt theo luật cũ, nên tô câu cũng lệch. Đổi hàm ngắt thì phải nâng khuôn nháp, hay chuyển dữ liệu, kèm test.
- **GN-L2-3 · Mọi đường tạo `DraftGap` phải đi qua `clean_gaps`, hay tự gọi `break_autolinks` trước.** Ví dụ nếu T-150 cho sửa câu ở bước duyệt. Không thì câu có địa chỉ sẽ bị `DraftGap` từ chối.

Script lượt 2 (ghi chú chung `T-145-soi-loi-scripts/`): `sl145_mutate_l2.py`.
