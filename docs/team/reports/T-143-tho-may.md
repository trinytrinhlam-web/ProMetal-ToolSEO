# Báo cáo T-143 · Tự chọn ảnh thư mục, sổ ảnh đã gửi, kho đếm lượt (phiếu B)

| Mục | Nội dung |
|---|---|
| Agent | Thợ Máy (`tho-may`) · model: Claude Opus 5.5 · dưới Chỉ Huy B |
| Phiếu | [T-143](../tickets/T-143-tu-chon-anh-thu-muc-so-dem.md) · thiết kế T-140 (mục 1.1–1.7, 2.8, 6 phiếu B), T-141 (1.7, 2.4, 6, 7.1 dòng B) |
| Nhánh | `team/T-143`, từ `main` `ddcd23c`: mã, test `ef26978`; fixture thư mục dữ liệu `022330c`; sửa sau lượt thử «làm hỏng» `6dd4d6d`; gộp `main` `bcfca4d` (đã có T-137, T-138, T-142, T-144, T-148, T-153) ở `e279673`, không xung đột; test dùng `pacific_day` của T-148 `f67f4e0`; vòng lặp ca trần 9.000 có giới hạn `4dbe40b`; gộp `main` `52453ed` (chỉ tài liệu) `81aa370`; thêm ca kho đếm sau lượt thử «làm hỏng» 2 `9764513`; báo cáo ở commit ngay sau |
| Ngày nộp | 2026-12-04 (giờ máy, +07); bắt đầu 2026-11-19, máy khởi động lại nhiều lần giữa các lượt test |
| Kết quả | Hoàn thành yêu cầu 1–8. Chưa nối vào app: T-149 gọi hàm tự chọn trong lượt chạy, T-150 ghi sổ ảnh sau khi gửi, T-146 hiện số đếm ở Cài đặt |

## Tóm tắt (cho chủ dự án)

- **App tự tìm ảnh hợp trong thư mục ảnh cho từng chỗ cần ảnh của bài.**
  - Mỗi chỗ cần ảnh có một câu mô tả, ví dụ «cận cảnh bản lề cổng inox bị gỉ». App rút từ câu đó các chữ có trong danh sách thẻ (bản lề, cổng, inox, trước khi sửa…), rồi so với thẻ của ảnh. Thẻ ảnh lấy từ tên thư mục, ví dụ «CT012 - Cổng inox - Tân Phú/truoc».
  - App chỉ lấy ảnh khi **khớp rõ**: ảnh phải nói đúng vật mà mô tả nói (cổng, cửa kéo, bản lề…). Chỉ trùng khu vực hay «trước/sau» thì chưa đủ. Không có ảnh khớp thì chỗ đó để cho ảnh minh họa AI (phiếu sau).
  - Mô tả không nói tình trạng hư thì app **ưu tiên ảnh «sau khi làm»** hơn ảnh «trước khi làm». Ảnh «trước khi sửa» hay lộ mặt tiền nhà khách nhất.
- **Không mở ảnh, không gửi ảnh đi đâu khi tìm.**
  - App chỉ đọc tên thư mục, tên file. Google Drive không phải tải ảnh về máy.
  - App xem tối đa 5 thư mục hợp nhất, tối đa 1.000 ảnh mỗi lần.
- **Chỗ bạn đã chọn tay, hay đã bấm «Để trống chỗ này», app không bao giờ đổi.** Một ảnh không dùng hai lần trong một bài; hai bản sao giống hệt của cùng một ảnh tính là một.
- **Ảnh tự chọn không tự «Đã duyệt».** Bạn vẫn xem và duyệt ở bước cuối, như đã chốt.
- **Sổ nhỏ trên máy** ghi lại ảnh đã gửi lên website. Lần sau, khi hai ảnh hợp như nhau, app chọn ảnh chưa đăng bài nào. Sổ giữ tối đa 10.000 ảnh. Xóa sổ chỉ mất phần «tránh lặp lại».
- **Việc phụ (điều kiện B.2 của Lá Chắn T-138):** bộ kiểm thử của đội không còn ghi ảnh xem trước và ảnh minh họa AI vào thư mục `data` của phần mềm.
- **Bộ đếm lượt dùng chung**, cũng chỉ trên máy này. Nó đếm số ảnh AI đã tạo hôm nay (hạn mức Cloudflare đặt lại lúc 7:00 sáng) và số lần đã gọi Gemini hôm nay (đặt lại lúc 15:00 giờ Việt Nam từ tháng 11 tới tháng 3, 14:00 các tháng còn lại). App ghi số đếm **trước khi** gửi mỗi lệnh. Gần chạm mức đã đặt thì app dừng, không gọi tiếp.

## Đã thay đổi

| File | Thay đổi |
|---|---|
| `seo_app/images/tags.py` | **Chỉ thêm** (không đổi dòng cũ): `TextFacets` (mặt thẻ: vật, vật liệu, việc, khu vực, giai đoạn; tự kiểm mọi giá trị thuộc danh sách), `text_facets(text)`, bộ từ của chữ tự do `_build_text_vocabulary` dựng từ **đúng** các danh sách `_CATEGORY_OBJECTS`, `_CATEGORY_MATERIALS`, `_CATEGORY_ACTIONS`, `AREAS` kèm `_AREA_ALIASES`, `_AREA_PREFIXES`, `_PHASE_WORDS`, cùng chữ giai đoạn mới cho chữ tự do (`_TEXT_PHASE_WORDS`, `_TEXT_STRICT_WORDS`) và cụm bỏ qua (`_TEXT_IGNORED`). Cách đọc tên thư mục giữ nguyên |
| `seo_app/images/autopick.py` (mới) | Tự chọn ảnh cho cả bài: `ImageSlot`, `slot_facets`, `score`/`Match`, `ImageFingerprint`, `pick_images` → `AutoPickResult` (mỗi chỗ một `SlotPick`: ảnh kèm thẻ, hay mã lý do cố định), `SlotPick.draft_image()` (alt rỗng, chưa duyệt) |
| `seo_app/storage/image_usage.py` (mới) | Kho `data/image_usage.sqlite` qua `sqlite_file`: neuron Cloudflare theo ngày UTC (`estimate_neurons`, `reserve_cloudflare_image`, `settle_cloudflare_image`, `mark_cloudflare_day_full`, `cloudflare_today`), lần gọi Gemini theo khóa ngày nơi gọi đưa (`record_gemini_request`, `gemini_requests`), sổ ảnh đã gửi (`record_sent`, `used_fingerprints`, `sent_count`) |
| `tests/conftest.py` | Fixture tự chạy `_never_touch_real_image_usage` trỏ `DEFAULT_IMAGE_USAGE_FILE` sang thư mục tạm. Đặt **cuối file** để không chạm chỗ T-138 thêm fixture (gộp không xung đột) |
| `tests/conftest.py` (điều kiện B.2 Lá Chắn T-138; thư mục ảnh AI của T-142) | Bảng `DATA_DIRS` và fixture tự chạy `_never_touch_real_data_dirs` trỏ `PREVIEW_CACHE_DIR`, và `AI_IMAGES_DIR` khi module của T-142 có trên nhánh, sang thư mục tạm (mục 5) |
| `tests/test_t143_text_facets.py`, `tests/test_t143_autopick.py`, `tests/test_t143_image_usage.py`, `tests/test_t143_khong_ghi_data_that.py` (mới) | 53 + 48 + 53 + 8 ca (mục «Bằng chứng») |
| `docs/team/reports/T-143-tho-may.md` | Báo cáo này |

Không sửa `folders.py`, `image_tags.py` (chỉ gọi `resolve_many`), `drafts.py` (chỉ gọi `DraftImage.from_library`), `seo_app/ai/**`, `app/**`, `config/**`.

## 1. `text_facets` (yêu cầu 1, T-140 1.2)

- Làm sạch như tên thư mục (`clean_folder_name`: bỏ ký tự vô hình, điều khiển, đảo hướng; NFKC); tách chữ dính liền (`TanPhu`, `CửaKéo`, `Q7`); quét từ trái sang, ở mỗi chỗ lấy **cụm dài nhất** khớp danh sách, chữ không khớp bỏ qua. Không phân biệt hoa thường. Chỉ đọc 2.000 ký tự đầu.
- **So có dấu hay không dấu (Thợ Máy quyết, khác chữ «không dấu» của phiếu một chút):**
  - cả đoạn gõ không dấu: so không dấu, như tên thư mục («can canh ban le cong inox» → bản lề, cổng, inox);
  - đoạn có dấu: chữ có dấu so có dấu. Lý do: mô tả ảnh là câu đầy đủ, so không dấu thì «**kinh** nghiệm» thành vật liệu «kính», «**kể** cả» thành vật «kệ», «cửa **hàng**»… dễ chọn nhầm ảnh. Dấu đặt kiểu cũ («khoá», «hoà») vẫn nhận;
  - trong đoạn có dấu, cụm từ hai chữ trở lên gõ không dấu cả cụm vẫn nhận («Cổng inox **tan phu**»); một chữ không dấu đứng riêng thì không («kinh» ≠ «kính»).
- **«trước», «sau» đứng một mình không là giai đoạn** trong chữ tự do («phía sau», «mặt trước», «cửa sau»). Nhận: cụm dài của `_PHASE_WORDS` («trước khi sửa», «hoàn thiện»…), «trước khi …», «sau khi …», «ảnh/hình trước», «ảnh/hình sau». Nói cả hai («ảnh trước và sau khi sửa») thì giai đoạn để trống.
- **Chữ mới chỉ dùng cho chữ tự do, cách đọc tên thư mục không đổi** (test `test_cach_doc_ten_thu_muc_khong_doi`). Cần **Ngòi Bút duyệt chữ**:

| Danh sách | Chữ | Nghĩa |
|---|---|---|
| `_TEXT_PHASE_WORDS` → `truoc` | «trước khi», «hư hỏng», «bị hư», «bị hỏng», «bị gỉ», «gỉ sét», «rỉ sét», «bị rỉ», «bị xệ», «bị kẹt» | Tình trạng trước khi sửa |
| `_TEXT_PHASE_WORDS` → `sau` | «sau khi» | «sau khi sơn lại», «sau khi thay» |
| `_TEXT_STRICT_WORDS` → `truoc` (luôn so có dấu, kể cả đoạn không dấu) | «hư», «hỏng», «gỉ», «rỉ», «xệ», «kẹt» | Một chữ, bỏ dấu dễ nhầm: «xe máy», «két», «gì», «hông» |
| `_TEXT_IGNORED` (bỏ qua cả cụm) | «cửa hàng», «cửa ngõ», «từ khóa», «khóa học», «khung giờ», «khung cảnh» | Có chữ của danh sách mà không nói về vật đó |

- Kết quả chỉ gồm giá trị của danh sách: `TextFacets.__post_init__` kiểm lại từng giá trị (như `ImageTags`), test chữ tự do có tên người, số điện thoại, email, link, thẻ HTML, shortcode, mã CT, dấu hiệu ảnh AI ra đúng `cổng`, `inox`.

## 2. Chấm điểm, ứng viên, gán cả bài (yêu cầu 2–5)

**Mặt thẻ một chỗ** (`slot_facets`): vật, vật liệu, việc lấy từ mô tả chỗ ảnh; mô tả không có thì từ tiêu đề mục, rồi từ từ khóa của bài. Giai đoạn từ mô tả, rồi tiêu đề mục. Khu vực: khu vực của bài (`area`, khớp danh sách); không có thì khu vực nêu đầu tiên trong từ khóa, mô tả, tiêu đề mục. Mặt thẻ của ảnh: `text_facets` trên hạng mục (`ImageTags.category`), cộng khu vực, giai đoạn của thẻ.

**Điểm** (bảng của phiếu; Thợ Máy quyết chỗ phiếu chưa nói, có test bảng ca `test_bang_ca_cham_diem`):

| Thành phần | Điểm | Thợ Máy quyết |
|---|---|---|
| Vật trùng đúng | +6 **mỗi vật** | Mô tả «bản lề cửa kéo»: ảnh «Bản lề cửa kéo» 12 điểm, hơn ảnh «Cửa kéo» 6 điểm |
| Vật cùng họ | +3 mỗi vật | Cùng họ = các chữ của bên chung hơn là phần đầu của bên kia («cửa» – «cửa kéo», «khung» – «khung bảo vệ»). «lá cửa», «song cửa» **không** cùng họ «cửa» |
| Vật liệu trùng / khác hẳn | +2 / −2 | Cùng họ («sắt» – «sắt mạ kẽm», «kính» – «kính cường lực») là 0, không trừ |
| Việc trùng | +1 (một lần) | Tính cả cùng họ («sơn» – «sơn lại», «thay» – «thay mới») |
| Khu vực trùng khu vực của bài | +2 | Khác khu vực không trừ |
| Giai đoạn trùng / ngược | +2 / −2 | |

- **Ngưỡng:** có vật trùng đúng, hoặc tổng ≥ 5 và có vật cùng họ. Không có vật trùng hay cùng họ thì không bao giờ chọn.
- **Hòa điểm:** ảnh chưa dùng ở bài khác → giai đoạn hợp → ảnh sửa gần nhất → thứ tự `ImageRef`.
- **Khuyến nghị Lá Chắn (LC-T140-12 c), Thợ Máy chọn làm:** khi mô tả không nói tình trạng, «giai đoạn hợp» xếp ảnh `sau` trước, rồi ảnh không rõ giai đoạn, rồi ảnh `truoc`. Mô tả nói tình trạng hư thì ảnh `truoc` được +2 như bảng. Làm ở bước hòa điểm, không đổi bảng điểm.
- «Ảnh đã dùng ở bài khác» chỉ là tiêu chí hòa điểm đầu tiên (đúng phiếu), không loại hẳn: ảnh đã dùng vẫn được chọn khi không còn ảnh nào khác đủ hợp (`SlotPick.used_elsewhere = True` để giao diện có thể ghi chú).

**Ứng viên** (T-140 1.3, LC-T140-11):

1. Với mỗi thư mục gốc dùng được (`ImageLibrary.roots()`): `list_folder(root, "", recursive=False, page_size=200)`, thẻ thư mục con tầng đầu bằng `tags_for_folder`.
2. Chấm thư mục bằng chính hàm `score` với mọi chỗ còn trống. Bỏ thư mục có vật khác hẳn mọi chỗ («Mái tôn» khi bài cần «cổng»); thư mục chưa ghi vật («2024», «Ảnh công trình») vẫn được xét, xếp sau thư mục có vật hợp.
3. Tối đa **5** thư mục: `list_folder(root, thư_mục, recursive=True, page_size=200)` từng trang, tối đa **1.000** ảnh mỗi lần. Thẻ bằng `ImageTagStore.resolve_many` theo từng trang (≤ 200). Tham số `max_folders`, `max_images` chỉ hạ được, không nâng quá 5 và 1.000.
4. Ảnh có dấu hiệu AI (thư mục, tên file, thẻ sửa tay giữ AI) và ảnh trong thư mục gốc ảnh AI (`ai_roots` do trang đưa, hay tên gốc có dấu hiệu AI) vẫn là ảnh AI: `source="ai"`, chỉ giữ hạng mục.
5. Tổng thời gian quét tối đa 30 giây (mỗi lần `list_folder` còn giới hạn 10 giây riêng của T-048).
6. Ảnh ở thẳng thư mục gốc (không trong thư mục con) không được xét, đúng thiết kế 1.3.

**Gán cả bài** (`pick_images`): tham lam theo thứ tự chỗ. Chỗ có quyết định (`ImageSlot.decided`: «Để trống chỗ này»; `ImageSlot.chosen`: ảnh bạn chọn tay) → mã `decided`, không đụng; ảnh chọn tay (và bản sao của nó) không được tự chọn cho chỗ khác. Một ảnh không dùng hai lần; bản sao cùng tên (chữ thường, NFC), cỡ, giờ sửa làm tròn giây là một ảnh (`ImageFingerprint`).

**Mã lý do cố định** (`REASON_LABELS` có câu tiếng Việt cho trang): `decided`, `no_folders` (không có thư mục ảnh dùng được), `no_subject` (mô tả, tiêu đề mục, từ khóa không nêu vật nào trong danh sách), `no_match` (đã quét hết phần được phép, không ảnh nào đủ hợp), `scan_limit` (chưa thấy ảnh hợp mà còn phần chưa quét: quá 5 thư mục, quá 1.000 ảnh, quá giờ, thư mục không đọc được).

## 3. Kho `image_usage` (yêu cầu 6)

- **Neuron Cloudflare, ngày UTC** (LC-T140-7):
  - `estimate_neurons(steps, w, h)` = số ô 512 (làm tròn lên mỗi chiều) × 4,80 + `steps` × 9,60 (ảnh 1024², 4 bước: 57,6); `steps` 1–8, loại `bool`.
  - `reserve_cloudflare_image(steps)`: kiểm trần 9.000 và ghi phần ước tính trong **một** giao dịch `BEGIN IMMEDIATE`, **trước** khi gửi; chạm trần → `UsageLimitReached`, không ghi. Không có bước «trả lại» khi lệnh lỗi: lỗi mạng, hết giờ vẫn đã tính.
  - `settle_cloudflare_image(reservation, w, h)`: sửa theo cỡ ảnh thật, đúng ngày của lần ghi trước khi gửi.
  - `mark_cloudflare_day_full()`: nhận 3036 thì ghi đầy ngày UTC đó.
- **Lần gọi Gemini** (LC-T141-12): `record_gemini_request(day, model, cap=0)` ghi **một** request trước khi gửi (gọi cho mỗi request, kể cả lần thử lại); `cap` > 0 thì kiểm trần trong cùng giao dịch. `day` là `date` do nơi gọi tính bằng `ai.limits.pacific_day` của T-148 (kho không nhận `datetime` để tránh nhầm ngày); tên mô hình kiểm mẫu, ≤ 100 ký tự.
- **Sổ ảnh đã gửi** (T-140 1.5, LC-T140-11): `record_sent(entries)` (T-150 gọi sau khi website xác nhận nháp): dấu vân tay + `ImageRef`; ảnh trùng dấu vân tay lên đầu sổ; giữ 10.000 dòng mới nhất. `used_fingerprints()` chỉ trả dấu vân tay (không trả đường dẫn, không mở file); dòng sai khuôn bị bỏ. Hai hàm này **không ném lỗi kho**: `False` / rỗng.
- **Lỗi kho khi đếm:** `ImageUsageError` câu cố định, không đường dẫn. Nơi gọi **không gửi** lệnh khi chưa ghi được (ghi trong docstring module).
- **File** (F1, F3, T-136): `sqlite_file.guard` (`trusted_schema = OFF`, giới hạn bước, độ dài), so cấu trúc `sqlite_master` khớp đúng ba bảng **trong cùng giao dịch**, `is_healthy` (cỡ ≤ 32 MB, phiên bản đầu file, `quick_check`), `create_tables` một giao dịch; `dir_has_link` trước mọi lần mở; chính file, file nhật ký là liên kết thì chỉ gỡ liên kết. File hỏng, cấu trúc lạ, số đếm sai khuôn (chữ, âm, vô cực, quá lớn) → bỏ file, tạo lại, chạy lại thao tác một lần.
- **Hai luồng, hai tab** cùng ghi: không mất lần nào (test 6 luồng × 5 lần = 30).

## 4. Điều kiện Lá Chắn đã làm

| Điều kiện | Đã làm | Test |
|---|---|---|
| **LC-T140-7** kho qua `sqlite_file.guard` (so cấu trúc, `trusted_schema = OFF`, `dir_has_link`) | `_guard`, `_app_tables` trong `_connect`, `_is_healthy`, `_prepare` | `test_cau_truc_la_thi_bo_file` (4 ca), `test_cau_truc_doi_sau_buoc_chuan_bi_van_bi_bat` (kiểm trong cùng giao dịch), `test_file_qua_co_thi_bo`, `test_file_hong_thi_tao_lai`, `test_data_la_lien_ket_thi_khong_ghi_gi`, `test_chinh_file_la_hard_link_…`, `test_file_nhat_ky_la_lien_ket_thi_go` |
| LC-T140-7 ngày UTC | `utc_day` | `test_ngay_utc_doi_luc_7_gio_sang_viet_nam` |
| LC-T140-7 ước tính 4 ô × 4,80 + `steps` × 9,60 trước khi gọi, cập nhật theo cỡ thật | `estimate_neurons`, `settle_cloudflare_image` | `test_uoc_tinh_neuron`, `test_sua_theo_co_anh_that`, `test_sua_theo_co_anh_dung_ngay_cua_lan_ghi` |
| LC-T140-7 trần 9.000 | `NEURON_DAILY_CAP`, kiểm trong giao dịch ghi | `test_cham_tran_9000_thi_khong_ghi_khong_gui` (156 ảnh, lần 157 bị từ chối, không ghi) |
| LC-T140-7 ghi trước khi gửi (kể cả lỗi mạng, hết giờ) | `reserve_cloudflare_image`, không có bước trả lại | `test_ghi_truoc_khi_gui_va_giu_khi_lenh_loi` |
| LC-T140-7 3036 → ghi đầy cả ngày | `mark_cloudflare_day_full` | `test_3036_ghi_day_ca_ngay` |
| LC-T140-7 không tự thử lại, lô ≤ 8 ảnh, dừng ở lỗi đầu | Thuộc client (T-142) và lượt chạy (T-149); kho không thử lại gì | — |
| **LC-T140-11** chỉ `list_folder` (tên, `stat`), trang ≤ 200, tối đa 5 thư mục, 1.000 ảnh | `_Scan`, `PAGE_SIZE`, kẹp `max_folders`, `max_images` | `test_trang_toi_da_200_anh_…`, `test_toi_da_5_thu_muc` (2 ca), `test_toi_da_1000_anh_khong_noi_duoc_qua_tran`, `test_mac_dinh_1000_anh` |
| LC-T140-11 không `read_image_bytes` khi tìm (đếm = 0) | Không gọi; cả `stat_image` cũng không | `test_tim_anh_khong_mo_file_nao` (đếm `read_image_bytes` = 0, `stat_image` = 0) |
| LC-T140-11 không `list_folder` từ đường dẫn của nháp | `ImageSlot.chosen` chỉ để so | `test_chi_list_folder_tu_goc_xuong_khong_tu_duong_dan_cua_nhap` |
| LC-T140-11 `text_facets` chỉ trả giá trị danh sách (chữ tự do, có dấu, không dấu, dính chữ) | `TextFacets.__post_init__` | `test_bang_ca_cham_mat_the` (13 ca), `test_chu_tu_do_khong_lot_thanh_the`, `test_moi_gia_tri_tra_ve_thuoc_danh_sach` (4 ca), `test_text_facets_tu_kiem_gia_tri` (6 ca) |
| LC-T140-11 dấu vân tay = tên chữ thường, cỡ, giờ sửa làm tròn giây | `ImageFingerprint.of` | `test_dau_van_tay_lam_tron_giay_chu_thuong`, `test_mot_anh_khong_dung_hai_lan_ban_sao_tinh_la_mot` |
| LC-T140-11 sổ ảnh qua `sqlite_file`, ghi sau khi website xác nhận, ≤ 10.000 dòng, không dùng để mở file | `record_sent` (nơi gọi T-150), `used_fingerprints` chỉ trả dấu vân tay | `test_so_anh_toi_da_10000_dong_bo_dong_cu_nhat`, `test_ghi_lai_anh_cu_dua_len_dau_so`, `test_dong_sai_khuon_trong_so_bi_bo` |
| **LC-T140-12** (bản sửa theo T-141): ảnh tự chọn không bao giờ tự duyệt | `SlotPick.draft_image()` luôn alt rỗng, `alt_approved=False`, không băm | `test_anh_tu_chon_khong_bao_gio_tu_duyet` |
| LC-T140-12 «Để trống chỗ này», lựa chọn tay không bao giờ bị đè | `ImageSlot.is_decided` (giá trị lạ cũng tính là có quyết định) | `test_khong_de_chon_tay_va_de_trong`, `test_anh_chon_tay_khong_tu_chon_lai_ca_ban_sao` |
| LC-T140-12 khuyến nghị ưu tiên ảnh `sau` | Hòa điểm «giai đoạn hợp» (mục 2) | `test_mo_ta_khong_noi_tinh_trang_uu_tien_anh_sau`, `test_mo_ta_noi_hu_hong_chon_anh_truoc` |
| **LC-T141-12** kho đếm dùng chung ghi **mỗi request** trước khi gửi | `record_gemini_request` | `test_moi_request_gemini_ghi_mot_lan`, `test_tran_gemini_khong_ghi_khi_da_toi`, `test_ngay_thai_binh_duong_qua_moc_doi_gio` (4 ca) |
| **LC-T141-4** hàm gán ảnh không ghi duyệt | Như LC-T140-12 | như trên |
| F1, F3 | Mục 3 «File» | như LC-T140-7 |
| A3 (không gửi ảnh cho AI để so) | Không gọi AI, không mạng; chỉ tên thư mục, tên file | `test_tim_anh_khong_mo_file_nao`, `test_khong_ghi_gi_vao_thu_muc_anh`; bộ chặn mạng của `conftest` áp mọi ca |

## 5. Điều kiện B.2 Lá Chắn T-138; điều kiện B.2 Lá Chắn T-142 (thư mục ảnh AI)

Chỉ Huy B giao thêm 19/11 (biên bản Lá Chắn T-138 `f2014f4`, mục 3: «một dòng conftest + thêm vào ca "trỏ ra ngoài dự án"»), rồi 20/11 thêm `AI_IMAGES_DIR` (kho ảnh AI `data/ai_images` của T-142, đề xuất G-4 của Soi Lỗi T-142; module `seo_app/images/generated.py` chưa có trên nhánh này). Biên bản Lá Chắn T-142 (`a9ee007`) sau đó ghi đúng việc này thành **điều kiện B.2** của T-142: fixture tự chạy trỏ `AI_IMAGES_DIR` sang thư mục tạm, kèm ca ghim «kho mặc định trong test không nằm trong thư mục dự án». Cả hai có ở đây.

- `tests/conftest.py`: bảng `DATA_DIRS` (module, hằng thư mục, ca được giữ giá trị thật) và fixture tự chạy **mới** `_never_touch_real_data_dirs`, ở cuối file, không viết lại fixture nào của T-138. Fixture trỏ từng hằng sang thư mục tạm riêng từng test, như các kho:
  - `seo_app.images.process.PREVIEW_CACHE_DIR` (`data/image_previews`). Trang Soạn bài đọc giá trị này lúc chạy (`write.preview_cache`), nên test mở trang có ảnh mà quên fixture `previews` của `test_app_images.py` cũng không ghi vào `data/`. Fixture `previews` cũ giữ nguyên (chạy sau, đè bằng thư mục của nó);
  - `seo_app.images.generated.AI_IMAGES_DIR` (`data/ai_images`), **tự áp khi module có trên nhánh**: chưa có thì bỏ qua dòng đó (chỉ khi lỗi nạp đúng là thiếu chính module đó; lỗi nạp khác vẫn báo). Nhánh đã gộp `main` có T-142 nên dòng này đang áp (trước khi gộp đã chạy thử trên bản gộp với T-142). Hằng bị đổi tên mà module còn thì `setattr` báo lỗi, không lặng lẽ bỏ qua.
- **Giữ giá trị thật cho hai ca, không sửa test cũ:** `test_images_process.py::test_cache_mac_dinh_nam_trong_data_da_gitignore` (T-049) và `test_t142_generated_images.py::test_default_folder_is_ignored_by_git` (T-142) kiểm chính giá trị mặc định thật (so đường dẫn, hỏi `.gitignore`, không ghi gì): fixture để nguyên giá trị thật cho đúng hai ca đó. Đổi tên ca thì ca đó hỏng ngay (thấy giá trị đã trỏ), không lặng lẽ bỏ qua; `test_ca_giu_gia_tri_that_co_that` kiểm tên ca có thật. Cách khác là gắn dấu `pytest.mark` vào ca cũ: phải sửa test cũ (R5), nên tôi không làm.
- `tests/test_t143_khong_ghi_data_that.py` (mới):
  - `test_moi_kho_va_thu_muc_mac_dinh_tro_ra_ngoai_du_an`: mọi `DEFAULT_…_FILE` của mọi module trong `seo_app/storage` **và** mọi thư mục `DATA_DIRS` có trên nhánh trỏ ra ngoài thư mục dự án. Ba kho lưu tạm của T-138 chỉ bị đòi khi có fixture `_never_touch_real_caches` của T-138 (viết lúc T-138 chưa vào `main`); nhánh nay đã gộp `main` nên đòi đủ, cùng ý ca của T-138;
  - `test_thu_muc_ai_images_duoc_tro_khi_co_module_t142`: thư mục ảnh AI trỏ ra ngoài dự án (bỏ qua khi nhánh chưa có module của T-142; nay chạy thật);
  - `test_anh_xem_truoc_cua_trang_soan_bai_khong_ghi_vao_data_that`: dựng ảnh xem trước qua đúng `write.preview_cache()`: file cache nằm ở thư mục tạm, `data/` thật không đổi;
  - 4 fixture tự chạy có trong mọi ca.
- **Với T-138 (đã vào `main`):** ca «trỏ ra ngoài» của T-138 (`test_every_storage_default_file_points_outside_the_project`) chỉ xét `seo_app/storage`; ca mới của tôi xét thêm `DATA_DIRS`. Câu trong docstring `_never_touch_real_image_tags` («Cache ảnh xem trước … do test giao diện ảnh tự trỏ») nay đã cũ. Tôi không sửa vì nó sát fixture của T-138 (Chỉ Huy dặn chỉ thêm phần của mình); nên sửa ở phiếu dọn sau.
- **Còn ngoài điều kiện (Thấp):** `PreviewCache()` và `AIImageStore()` (T-142) không truyền thư mục thì dùng giá trị mặc định **gắn lúc định nghĩa hàm** (thư mục thật), không theo hằng đã trỏ. Hôm nay chỉ ca T-049 gọi `PreviewCache()` (chỉ đọc `enabled`), không chỗ nào gọi `AIImageStore()` trống. Trang luôn truyền thư mục. Đề xuất cho phiếu nối kho ảnh AI vào trang (T-149, T-150): đọc `generated.AI_IMAGES_DIR` lúc chạy như `write.preview_cache`, hoặc T-142 đổi mặc định thành `None` rồi đọc hằng khi gọi.

## Bằng chứng

**Test T-143** (nhánh cuối, đã gộp `main`): 53 + 48 + 53 + 8 = **162 qua**, 0 bỏ qua, 0 hỏng (`tests/test_t143_text_facets.py`, `tests/test_t143_autopick.py`, `tests/test_t143_image_usage.py`, `tests/test_t143_khong_ghi_data_that.py`). `uv run ruff check .`: sạch.

**Test liên quan, trên nhánh đã gộp `main` `bcfca4d`** (`f67f4e0`; 134 file; chạy 17 nhóm, mỗi nhóm một file kết quả vì máy hay khởi động lại; sau đó chỉ đổi `tests/test_t143_image_usage.py`, đã chạy lại trong 162 ca trên):

- Danh sách: mọi file test gọi `seo_app.images.tags`, `seo_app.images.folders`, `seo_app.storage`, `sqlite_file`, `seo_app.images.generated` (`AI_IMAGES_DIR`), `PREVIEW_CACHE_DIR`, `seo_app.ai.limits`; mọi test quét cả gói (`iter_modules`, `walk_packages`, glob `*.py`); `test_app_pages.py`; 4 file test T-143. Có `tests/test_t138_khong_ghi_data_that.py`, `tests/test_t142_generated_images.py`, `tests/test_images_process.py`, `tests/test_app_images.py`.
- Kết quả: **11.446 qua**, 66 bỏ qua, 15 xfail (có sẵn), **0 hỏng, 0 lỗi**. Cả 66 ca bỏ qua là ca chỉ chạy được trên Mac/Linux hay cần quyền tạo symlink trên Windows (symlink, quyền POSIX, FIFO, `renameat2`, ổ không phân biệt hoa thường).
- Sau lượt chạy, worktree không có thư mục `data/` (không test nào ghi vào `data` thật).
- Gộp thêm `main` `52453ed` (chỉ tài liệu: bảng việc, phiếu, `CLAUDE.md`), không xung đột; không test nào đọc các file đó.

**Trước khi gộp `main`** (đã báo các lượt trước, ghi lại đủ):

- 125 file test liên quan trên `022330c`: 11.016 qua, 67 bỏ qua (66 ca Mac/Linux, symlink; 1 ca thư mục ảnh AI khi chưa có T-142), 15 xfail, 0 hỏng.
- Gộp thử (`git merge-tree`, chạy trên cây gộp): với `main` `ec5fac0` 360 qua, 1 bỏ qua (chưa có T-142); với `team/T-142` `a9ee007` 192 qua; với `team/T-138` `f2014f4` 164 qua; với `team/T-142` `28bb809` 59 qua. Không xung đột chữ.

**Thử «làm hỏng»** (sửa tạm một chỗ trong bản sao cây, chạy test T-143, trả nguyên; chỉ đếm «failed» là bắt, «error» là lỗi dựng):

- Lượt 1 (03/12, trên bản trước `6dd4d6d`): 2 kiểu **sống sót**, đã sửa ở `6dd4d6d`:
  - «trước», «sau» đứng một mình thành giai đoạn: test chỉ có cụm nhiều chữ → thêm ca `chi-phia-sau`, `chi-mat-truoc` (một chữ đứng riêng);
  - ảnh chọn tay được tự chọn lại: kiểm theo `ImageRef` thừa vì dấu vân tay đã bắt → bỏ kiểm thừa, kiểu làm hỏng đổi thành bỏ hẳn tập «đã lấy» ban đầu.
  - Bản gốc phần B.2 hỏng trong bản sao vì bản sao thiếu `.gitignore` (ca T-049 hỏi git): lỗi dựng, đã chép `.gitignore` vào bản sao.
- Lượt 2 (03/12–04/12, trên `6dd4d6d`): 27/29 kiểu bị bắt (1 kiểu bị bắt sau khi sửa vòng lặp treo), 2 kiểu **sống sót**:
  - «không ghi neuron trước khi gửi» làm **treo** ca trần 9.000 (vòng `while True` chạy mãi khi kho không ghi): đổi thành vòng tối đa 200 lượt (`4dbe40b`), script thêm giới hạn 300 giây; chạy lại thì bắt (15 ca hỏng);
  - «không gỡ file là liên kết»: ca hard link dùng file ngoài là rác, bước kiểm sức khỏe cũng bỏ nên không phân biệt được → file ngoài nay là kho đếm đúng cấu trúc (`9764513`);
  - «không kiểm cấu trúc» (tắt so cấu trúc trong giao dịch **và** kiểm sức khỏe): lớp thứ ba (`sqlite_file.create_tables`) vẫn bắt mọi ca cũ → thêm ca file bị đổi sau bước chuẩn bị (trigger lạ chèn giữa bước chuẩn bị và giao dịch) và ca file quá cỡ, mỗi ca chỉ một lớp bắt; tách kiểu làm hỏng thành từng lớp (`9764513`).
- Lượt 3 (04/12, trên cây cuối `9764513`, đã gộp `main`): bản gốc `154 passed in 19.57s`; bản gốc B.2 `9 passed in 7.25s`. **31/31 kiểu bị bắt**:

| Kiểu làm hỏng | File | Kết quả |
|---|---|---|
| So không dấu cả với đoạn có dấu | `tags.py` | bắt (3 ca hỏng) |
| «trước», «sau» đứng một mình thành giai đoạn | `tags.py` | bắt (2 ca hỏng) |
| Chữ dễ nhầm («hư», «gỉ»…) so không dấu | `tags.py` | bắt (1 ca hỏng) |
| Chỉ cần vật cùng họ là chọn (bỏ ngưỡng 5 điểm) | `autopick.py` | bắt (2 ca hỏng) |
| Không trừ điểm vật liệu khác hẳn | `autopick.py` | bắt (1 ca hỏng) |
| Ưu tiên ảnh «trước» hơn ảnh «sau» | `autopick.py` | bắt (1 ca hỏng) |
| Không bỏ thư mục có vật khác hẳn | `autopick.py` | bắt (1 ca hỏng) |
| Mở file ảnh khi tìm | `autopick.py` | bắt (26 ca hỏng) |
| Tham số nâng được quá 5 thư mục | `autopick.py` | bắt (1 ca hỏng) |
| Tham số nâng được quá 1.000 ảnh | `autopick.py` | bắt (1 ca hỏng) |
| Tự chọn đè chỗ đã quyết | `autopick.py` | bắt (2 ca hỏng) |
| Ảnh chọn tay được tự chọn lại cho chỗ khác | `autopick.py` | bắt (2 ca hỏng) |
| Một ảnh (hay bản sao) dùng hai lần | `autopick.py` | bắt (2 ca hỏng) |
| Bỏ ưu tiên ảnh chưa dùng ở bài khác | `autopick.py` | bắt (1 ca hỏng) |
| Ảnh tự chọn tự «Đã duyệt» | `autopick.py` | bắt (1 ca hỏng) |
| Không ghi neuron trước khi gửi | `image_usage.py` | bắt (16 ca hỏng) |
| Bỏ kiểm trần 9.000 neuron | `image_usage.py` | bắt (2 ca hỏng) |
| Nhận 3036 mà không ghi đầy ngày | `image_usage.py` | bắt (1 ca hỏng) |
| Ngày theo giờ máy thay vì UTC | `image_usage.py` | bắt (1 ca hỏng) |
| Bỏ kiểm trần lần gọi Gemini | `image_usage.py` | bắt (1 ca hỏng) |
| Sổ ảnh giữ quá 10.000 dòng | `image_usage.py` | bắt (1 ca hỏng) |
| Không kiểm thư mục `data` là liên kết | `image_usage.py` | bắt (1 ca hỏng) |
| Không so cấu trúc trong giao dịch, không kiểm sức khỏe file (cả hai) | `image_usage.py` | bắt (2 ca hỏng) |
| Chỉ bỏ so cấu trúc trong giao dịch | `image_usage.py` | bắt (1 ca hỏng) |
| Chỉ bỏ kiểm sức khỏe file (cỡ, đầu file, `quick_check`) | `image_usage.py` | bắt (1 ca hỏng) |
| Không gỡ file đếm là liên kết | `image_usage.py` | bắt (1 ca hỏng) |
| Bỏ fixture trỏ kho đếm ra ngoài dự án | `conftest.py` | bắt (2 ca hỏng) |
| Fixture không trỏ thư mục dữ liệu | `conftest.py` (B.2) | bắt (3 ca hỏng) |
| Bỏ dòng ảnh xem trước khỏi `DATA_DIRS` | `conftest.py` (B.2) | bắt (2 ca hỏng) |
| Ca nào cũng giữ giá trị thật | `conftest.py` (B.2) | bắt (3 ca hỏng) |
| Tên ca giữ giá trị thật bị sai | `conftest.py` (B.2) | bắt (2 ca hỏng) |

**Quét bí mật** (`PYTHONUTF8=1 uvx detect-secrets scan --all-files .`, chạy trong thư mục chép riêng các file đổi của nhánh, kể cả báo cáo này, cùng một file mồi tiếng Việt có khóa giả): 9 file của nhánh (8 file mã, test đổi so với `main` và báo cáo này) cùng file mồi: **chỉ file mồi bị bắt** (`Secret Keyword`, `Base64 High Entropy String`), 0 file của nhánh.

## Đối chiếu tiêu chí xong

- [x] Yêu cầu 1 `text_facets` (mục 1; `tests/test_t143_text_facets.py`).
- [x] Yêu cầu 2 chấm điểm, ngưỡng, hòa điểm; khuyến nghị Lá Chắn đã quyết (mục 2; `test_bang_ca_cham_diem`, các ca hòa điểm).
- [x] Yêu cầu 3 ứng viên (mục 2; các ca ngân sách quét, thẻ sửa tay `test_the_sua_tay_duoc_dung`, ảnh AI).
- [x] Yêu cầu 4 hàm cho cả bài (mục 2; `test_khong_de_chon_tay_va_de_trong`, `test_ly_do_co_dinh`, `test_tieu_de_muc_roi_tu_khoa_…`).
- [x] Yêu cầu 5 chỉ đọc tên (mục 4).
- [x] Yêu cầu 6 kho `image_usage` (mục 3).
- [x] Yêu cầu 7 `conftest` (`test_conftest_tro_kho_ra_ngoai_du_an`, `test_kho_mac_dinh_khong_ghi_vao_data_that`; `tests/test_t138_khong_ghi_data_that.py` qua trên nhánh đã gộp `main`: mục «Bằng chứng»).
- [x] Yêu cầu 8 test (mục 4).
- [x] Điều kiện B.2 Lá Chắn T-138 và điều kiện B.2 Lá Chắn T-142 (`AI_IMAGES_DIR`) (mục 5; `tests/test_t143_khong_ghi_data_that.py`; chạy lại test ảnh, gộp thử với T-142: mục «Bằng chứng»).
- [x] Test mọi nơi gọi `tags.py` và test quét cả gói qua; `ruff` sạch; `detect-secrets` sạch (mục «Bằng chứng»).

## Rủi ro và điểm cần chú ý

- **Đã gộp `main` `bcfca4d`** (T-137, T-138, T-142, T-144, T-148, T-153) vào nhánh, không xung đột: fixture của T-138 ở giữa `tests/conftest.py`, fixture của tôi ở cuối file. Test quét của T-138 thấy `image_usage.DEFAULT_IMAGE_USAGE_FILE` đã trỏ ra ngoài; fixture tự trỏ `AI_IMAGES_DIR` của T-142, ca giá trị thật của T-142 vẫn qua (mục «Bằng chứng»).
- **Với T-148:** kho nhận `date` cho lần gọi Gemini; test của kho nay dùng chính `ai.limits.pacific_day` của T-148 (cả hai mốc đổi giờ mùa hè của Mỹ năm 2026). T-149 đưa `pacific_day(now)` khi ghi.
- **So có dấu trong đoạn có dấu** (mục 1): mô tả trộn có dấu và một chữ không dấu đứng riêng («Cửa keo») chỉ nhận phần có dấu («cửa», cùng họ «cửa kéo»). Mô tả do AI viết từ dàn ý luôn có dấu, từ khóa gõ không dấu thì so không dấu: hai trường hợp chính đều đúng.
- **Đoạn gõ không dấu** vẫn có thể nhận nhầm chữ ngắn («kinh nghiem» → «kính»): giống cách đọc tên thư mục hiện nay; chỉ ảnh hưởng điểm vật liệu.
- **«làm», «thay» là việc trong danh sách** và cũng là chữ thường gặp («làm việc», «thay vì»): chỉ thêm 1 điểm, không đủ chọn ảnh.
- **Mỗi lần `list_folder` quét lại cả cây thư mục** (trang chỉ là lát cắt của lần quét): 1.000 ảnh của một thư mục là 5 lần quét. Tổng giới hạn 30 giây; Drive chậm thì chỗ đó ra `scan_limit`, người dùng vẫn chọn tay được.
- **Bộ đếm là lời khuyên** (Lá Chắn T-140 (5)): file sửa được, hai máy không thấy nhau, đồng hồ máy có thể sai. Chốt cuối là 3036 của Cloudflare và 429 của Google. File đếm hỏng thì đếm lại từ 0.

## Đề xuất

- **T-149** (lượt chạy): gọi `pick_images` với `ImageSlot(decided=…, chosen=…)` dựng từ nháp; ghi `SlotPick.draft_image()`; với mỗi request Gemini gọi `record_gemini_request(pacific_day(now), model, cap=…)` trước khi gửi; trước mỗi ảnh AI gọi `reserve_cloudflare_image(steps)`, nhận ảnh thì `settle_…`, nhận 3036 thì `mark_cloudflare_day_full()`.
- **T-150** (đường gửi): sau khi website xác nhận nháp đã tạo, `record_sent([...ImageEntry của ảnh thư mục đã tải...])`; trả `False` thì bỏ qua.
- **T-146** (Cài đặt): `cloudflare_today().images_left()`, `gemini_requests(pacific_day(now))`.
- **Ngòi Bút:** duyệt bảng chữ ở mục 1.

## Câu hỏi cho chủ dự án

Không có.
