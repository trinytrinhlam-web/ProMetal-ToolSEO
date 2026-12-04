# Báo cáo T-155 · Đóng gói bản 1.0: README «Cài trên máy mới», ghi chú bản `docs/BAN-1.0.md`

| Mục | Nội dung |
|---|---|
| Agent | Thư Ký (`thu-ky`) · model: Claude Opus 5.5 |
| Phiếu | [T-155](../tickets/T-155-dong-goi-ban-1-0.md) (Chỉ Huy B giao 03/12) |
| Nhánh | `team/T-155` (từ `origin/main` `1e6515d`, đã có T-154 `7334c3e`) |
| Ngày nộp | 2026-12-03 13:32 (+07:00, theo lệnh `date`) |
| Kết quả | Việc 1, 2, 4 xong. Việc 3 (cài thử bản sạch) để Soi Lỗi: các bước ở mục 6. Sửa `README.md`, thêm `docs/BAN-1.0.md` và báo cáo này. Không sửa mã; `.env.example` giữ nguyên (chú thích không có chỗ sai) |

## Tóm tắt (cho chủ dự án)

- **README có phần mới «Cài trên máy mới (bản 1.0)»**, ngay đầu file. Gồm 10 bước theo đúng thứ tự:
  1. GitHub Desktop;
  2. `run.bat`;
  3. đặt mật khẩu;
  4. file `.env` (bảng từng dòng, dòng nào bắt buộc);
  5. khóa Gemini miễn phí;
  6. WordPress;
  7. Google;
  8. thư mục ảnh;
  9. công tắc Hẹn giờ/Đăng ngay;
  10. thử một bài nháp.

  Có thêm phần «Máy thứ hai».
- **Ghi chú bản `docs/BAN-1.0.md`**, viết lời thường:
  - bản 1.0 có gì;
  - giới hạn:
    - Gemini Flash miễn phí: không tìm Google, có lúc báo bận, có hạn mức ngày;
    - chế độ tự động và tạo ảnh AI trong app để dành cho bản 1.1;
    - Mac chưa thử trên máy thật;
    - ảnh HEIC tạm tắt;
  - việc anh/chị làm trên website;
  - cách cập nhật bản sau.
- **Một việc anh/chị cần làm trước bài hẹn giờ hay đăng ngay đầu tiên** (khoảng 5 phút). Trên WordPress, ở tài khoản phần mềm:
  - đặt **Biệt danh** và **Tên hiển thị công khai**;
  - đặt mật khẩu đăng nhập thật dài.

  Các việc khác trên website chỉ là nên làm, nhờ người làm web: chặn liệt kê người dùng, bật lại Instant Indexing…
- **README cập nhật theo hai buổi thử thật:**
  - Hẹn giờ, Đăng ngay đã thử và được dùng với bài thật; README có thêm phần «Trước khi dùng thật».
  - Trang 📈 Theo dõi khớp Search Console từng bài, nên bỏ khung «Chưa thử».
- **Còn lại:**
  - Soi Lỗi cài thử bản sạch trên máy này theo README;
  - Chỉ Huy gắn nhãn `v1.0` sau khi gộp.

## 1. Đã thay đổi

| File | Thay đổi |
|---|---|
| `README.md:7` | Dòng Trạng thái: «bản 1.0 (03/12/2026)», dẫn tới `docs/BAN-1.0.md`; AI «đang dùng Gemini Flash miễn phí; dùng được cả Claude, ChatGPT»; Hẹn giờ, Đăng ngay «bật tay mỗi lần dùng»; chế độ tự động để bản 1.1. Giữ khuôn `> **Trạng thái:**` và ngoặc «kết nối WordPress (…)» không có chữ «ảnh» (test SL-T108-1) |
| `README.md:11-86` (mới) | **Cài trên máy mới (bản 1.0)**: 10 bước, mỗi bước dẫn mục chi tiết; bảng 9 dòng `.env` (cần cho gì, cách điền); bước 7 Google theo thứ tự làm được (Google Cloud → máy này → cấp quyền cho email tài khoản dịch vụ → trong app); phần «Máy thứ hai» |
| `README.md:143-148` (mục 4) | Chỗ còn demo: **ba** chỗ (thêm hai ô «Phong cách chung cho ảnh AI», «Chất lượng nén WebP» ở thẻ 🖼️ Ảnh, mục 3 dưới) |
| `README.md:155-156, 163` (mục 5) | Bản 1.0 chỉ cần khóa Gemini; bảng trạng thái nằm ở **Cài đặt → 🔌 Kết nối**, khung «Các kết nối khác»; bài soạn dở chỉ nằm trên máy đang soạn |
| `README.md:212` (mục 6 bước 10) | Thêm «Đăng bài: ✅» (cần cho Hẹn giờ, Đăng ngay) |
| `README.md:237, 313` (mục 7, 7.4) | Bước Chuẩn bị chỉ đọc bài đứng đầu Google khi bật tìm Google (bản 1.0 tắt); Hẹn giờ, Đăng ngay «đã thử trên website thật», bật công tắc trước |
| `README.md:545-575` (mục 11) | Bỏ «đang tắt … chưa thử trên website thật; Chỉ Huy sẽ thử cùng bạn»; ghi kết quả buổi thử 12/11 → 20/11 và Lá Chắn cho dùng từ 03/12. Phần mới **«Trước khi dùng thật»**: tên hiển thị, mật khẩu đăng nhập dài; đọc kỹ dòng «Hình thức» (mở lại nháp thì ngày giờ hẹn, «Ghi SEO lên website» về mặc định); công tắc chỉ giữ trong tab; bài thật đầu tiên mở từ dòng kế hoạch thì xem Sheet |
| `README.md:642` (mục 11) | «dời **cả** các file đó» khi có nhiều file `drafts.hong-…sqlite` (T-137 G-4) |
| `README.md:708` (mục 14) | Buổi thử 20/11: website tự đăng đúng giờ, không cần ai mở trang |
| `README.md:724, 748, 777, 809, 851-852` (mục 15) | Khung «Chưa thử với Search Console thật» thay bằng «Đã so với Search Console ngày 18/11/2026: khớp từng bài»; quyền «Hạn chế» đã xác nhận đủ; ba câu T-139 (phần trăm ngoài website, chênh trên số đã làm tròn, cảnh báo trùng chỉ so đường dẫn, tiêu đề); cột «Nguồn» cuộn ngang |
| `docs/BAN-1.0.md` (mới, 93 dòng) | Ghi chú bản: có gì (bảng 7 phần), đã thử thật; giới hạn (AI, chưa có, còn hạn chế); việc trên website (1 bắt buộc, 6 nên làm); cập nhật bản sau |

## 2. Nguồn của từng ý

| Ý | Nguồn |
|---|---|
| Đóng gói bản 1.0, thư mục + `run.bat`, không `.exe`; tự động vào 1.1 | `CLAUDE.md:43`, phiếu T-155 |
| Gemini Flash `gemini-3.8-flash` mọi việc, `web_search = false`, 503, hạn mức ngày | `config/ai.toml`; `CLAUDE.md:40`; README mục 7 (khung «Đang dùng Gemini Flash»), bảng lỗi «Tài khoản Gemini đã hết tiền hoặc hết hạn mức (quota) trong ngày.» |
| Alt bằng Gemini miễn phí, Google có thể dùng ảnh; đừng bấm AI viết alt với ảnh có người, số nhà | `CLAUDE.md:41`; biên bản T-138 «Tóm tắt»; README 7.2 |
| Hẹn giờ/Đăng ngay: thử 12/11 → 20/11, tự đăng đúng giờ (11:15 → 11:15), (b) KHÔNG ĐỔI 3/3, cho bật có điều kiện 03/12 | `T-154-la-chan.md` dòng 8, 11, 15, 26, 29; `T-154-thu-that-hen-gio.md` dòng 7, 35, 62, 65 |
| Điều kiện 1 (tên hiển thị, mật khẩu dài) và 4 khuyến nghị website (chặn `/wp-json/wp/v2/users`, Instant Indexing, 6 ảnh thử, 2 mật khẩu ứng dụng cũ) | `T-154-la-chan.md` mục 3 |
| Pingback, plugin báo bài mới tắt tạm 12/11, chưa rõ đã bật lại | `T-154-thu-that-hen-gio.md` dòng 22, 44 |
| Ba ghi nhận giao diện; mặc định ngày mai + `default_time` hay ngày giờ dòng kế hoạch; suýt hẹn trong ngày | `T-154-la-chan.md` mục 4; `schedule_picker` (`app/views/write.py`); nhật ký ca 3 lần 1 |
| «Trước khi dùng thật», ca S (Sheet sau khi gửi) chưa thử thật | `T-154-la-chan.md` mục 5, dòng 38 |
| Search Console khớp 17 bài, trang, 5 từ khóa; «Hạn chế» đủ; ba câu; cột «Nguồn» | `T-139-la-chan.md` dòng 11, 15-22, mục 2.1-2.4, mục 4 |
| Mang sang bản sau: tag, FAQ chưa gửi, Service/LocalBusiness, bài cũ/gộp/301, hủy/đổi giờ hẹn, GA4, lập chỉ mục | `CLAUDE.md:104-106` (Lộ trình), README mục 11 «Bài gửi đi gồm…» |
| Tạo ảnh AI trong app (Cloudflare) thuộc đợt 1.1 | `CLAUDE.md:41`; phiếu T-140, T-142, T-146 |
| HEIC tạm tắt; Mac chưa thử máy thật | `HEIC_ENABLED = False` (`seo_app/images/folders.py`); `CLAUDE.md` Giai đoạn 3 |
| `.env`, `data/` không lên GitHub; `uv` không tự nâng | `.gitignore` (`git check-ignore`); `run.bat` (chỉ cài khi `where uv` không thấy); `pyproject.toml` `required-version = ">=0.13.4"` |

## 3. Phát hiện thêm khi đọc như người mới cài (đã sửa trong README)

- **Hai ô demo không nói tới:** thẻ 🖼️ Ảnh của Cài đặt có ô «Phong cách chung cho ảnh AI» và thanh «Chất lượng nén WebP». Cả hai không lưu đi đâu (`app/views/settings.py:1006-1010`, kết quả không gán biến), được giữ đúng bố cục đã duyệt (`tests/test_settings_images.py::test_rest_of_the_tab_unchanged`). Trước đây README ghi «các thẻ khác của Cài đặt đã chạy thật»; nay ghi rõ ba chỗ demo. Không sửa mã. Nếu muốn bỏ hai ô này thì cần phiếu Họa Sĩ.
- **Bước 7 Google cũ sai thứ tự cho người mới:** bản nháp đầu bảo chia sẻ Sheet cho email tài khoản dịch vụ trước khi app hiện email đó. Nay xếp: Google Cloud → máy này (app hiện email) → cấp quyền → trong app; thêm nút «Chuẩn bị trang tính» cho Sheet mới.
- **Mục 7 còn ghi «nghiên cứu … các bài đứng đầu Google»** dù bản 1.0 tắt tìm Google: sửa.
- **Không sửa:** `T-133` kịch bản ca 6b («cột Nguồn, cuộn ngang») là việc 3 của T-139 nhưng ngoài phạm vi T-155 (chỉ README, `docs/BAN-1.0.md`, `.env.example`). Xin Chỉ Huy giao riêng nếu cần.

## 4. Kiểm chữ giao diện với mã

- Script đọc mọi chuỗi trong `app/`, `seo_app/`, `scripts/` bằng `ast` (ghép chuỗi nối liền, f-string thay chỗ biến bằng «{…}»), cộng `run.bat`, `set_password.bat`, `.env.example`, `config/ai.toml`.
- Kết quả: 58 chuỗi README và ghi chú bản trích, 55 có trong mã. Ba chuỗi «không thấy» đều đúng:
  - «… lượt hiển thị 28 ngày qua nằm ngoài website…» là khuôn `.format` `MSG_OUTSIDE` (`seo_app/tracking/refresh.py:153-156`), đối chiếu tay;
  - `Required uv version` là câu của chính `uv` (`pyproject.toml` `required-version`);
  - «Viết các bài tới hạn» là nút của bản 1.1, ghi ở mục «Chưa có».
- Đối chiếu tay thêm:
  - «vai trò: {roles}», «Viết bài: ✅ · Đăng bài: ✅ · Tải ảnh lên: ✅» (`app/views/wordpress.py:123-126`);
  - «SiteSEO: ghi được» (`seo_app/wordpress/client.py:737`);
  - bảng «Các kết nối khác» bỏ qua khóa AI (`app/views/settings.py:1029-1037`);
  - dấu trừ của chênh CTR là «-» thường (`signed_decimal_text`);
  - trạng thái Sheet «Đã hẹn giờ», «Đã đăng» (`seo_app/plan/model.py:61-62`).

## 5. Test, quét

| Việc | Kết quả |
|---|---|
| pytest (worktree `wt-T-155`, `uv sync --frozen` trước): các ca đọc README của `test_soi_loi_t112`, `test_soi_loi_t106`, `test_soi_loi_t138`, `test_t092_nhap_bi_xoa`, `test_t137_nhac_gui_trung` (`-k "readme or quay_lai_claude or siteseo_caption"`) | **9 qua, 0 hỏng**. Lần chạy đầu hỏng 1 ca, `test_sl_t108_1_readme_trang_thai_khop_trang_ket_noi`: dòng Trạng thái bị in đậm thêm «bản 1.0» nên mất khuôn `> **Trạng thái:**`. Đã sửa README, chạy lại qua |
| Test quét cả `docs/` | Không có (grep `tests/`: chỉ nhắc tên báo cáo trong chú thích) |
| detect-secrets (`PYTHONUTF8=1`), bản chép `README.md`, `docs/BAN-1.0.md` và báo cáo này, đứng tại thư mục chép, `--all-files` | **0** ở cả 3 file; file mồi (2 khóa giả: AWS, GitHub) bị bắt đủ 2 |
| Soát tay | Không email, không tên đăng nhập WordPress, không mã project, mã Sheet hay đường dẫn file khóa thật trong phần thêm (grep email, chuỗi dài từ 30 ký tự, tên tài khoản trong nhật ký buổi thử). Mã 6 ảnh thử là mã Media trên website, không phải bí mật; chủ dự án cần mã để tìm ảnh |
| Không chạy | Toàn bộ pytest (không đổi mã); không gọi AI, Google, website thật |

## 6. Việc 3: các bước cho Soi Lỗi (cài thử bản sạch)

Mục đích: làm đúng phần «Cài trên máy mới (bản 1.0)» như người mới, tới khi app mở trang đăng nhập và đăng nhập được, rồi ghi từng bước chạy được hay vướng.

1. **Bản để thử.**
   - Sau khi Chỉ Huy gộp T-155: clone `main`.
   - Trước khi gộp: clone nhánh `team/T-155`, vì README mới chỉ có ở nhánh này.
2. **Thư mục tạm mới, đường dẫn ngắn**, ví dụ `D:/T155-sach`.
   - Không nằm trong `D:/ProMetal-ToolSEO/ProMetal-ToolSEO` (thư mục app thật), không trong Google Drive, OneDrive.
   - Lệnh: `git clone --branch <main hay team/T-155> <địa chỉ origin> D:/T155-sach/ProMetal-ToolSEO`. Lấy địa chỉ bằng `git -C D:/ProMetal-ToolSEO/wt-T-155 remote get-url origin`.
   - Bước 1 của README dùng GitHub Desktop; thử bằng `git clone` thì ghi rõ khác biệt này.
3. **`uv` trên máy này đã có sẵn** (`uv 0.13.4`, Chỉ Huy nâng ngày 21/10, T-078). Vì vậy:
   - nhánh «máy chưa có `uv`, `run.bat` tự cài» **không thử được**: ghi «chưa thử»;
   - kiểm `uv --version` từ 0.13.4 trở lên (bước 2 của README).
4. **Chạy `run.bat` lần đầu**, chạy nền:
   - đợi dòng `Local URL`;
   - mở địa chỉ đó trong trình duyệt khung của phiên;
   - thấy «Chưa đặt mật khẩu đăng nhập (hoặc APP_PASSWORD_HASH trong file .env bị sai).» là đạt.

   App thật của chủ dự án có thể đang chạy ở cổng 8501: đọc đúng cổng trong dòng `Local URL` của lần chạy thử, đừng mở nhầm app thật. Thử xong thì tắt tiến trình.
5. **Đặt mật khẩu thử bằng `set_password.bat`.**
   - Mật khẩu thử tự tạo, từ 8 ký tự; không ghi ra báo cáo.
   - `scripts/hash_password.py` hỏi bằng `getpass`. Trên Windows, `getpass` đọc thẳng từ bàn phím, nên đưa chữ vào qua ống (`echo … |`) không được: chạy trong một tab terminal thật và gõ.
   - Không làm được thì ghi «vướng» và cách đã dùng thay.
   - Kiểm hai điều:
     - `.env` được tạo từ `.env.example`;
     - `APP_PASSWORD_HASH` có mã băm, `APP_TIMEZONE=Asia/Ho_Chi_Minh` (có sẵn trong file mẫu), mọi dòng khác để trống.
6. **Chạy `run.bat` lần nữa, đăng nhập bằng mật khẩu thử.**
   - Trang **Bài viết** mở.
   - **Cài đặt → 🔌 Kết nối**:
     - ba thẻ khóa AI «⚪ Chưa khai báo»;
     - khung «Các kết nối khác»: «Mật khẩu đăng nhập — đã khai báo», các mục khác «chưa khai báo».
   - **Không** nhập khóa, không bấm nút gọi AI, Google, WordPress.
7. **Đọc lại các bước 4–10 của README** (không làm thật vì cần khóa và tài khoản thật). Ghi chỗ khó hiểu, sai thứ tự hay tên nút không khớp màn hình.
8. **Ghi kết quả** vào `docs/team/reports/T-155-soi-loi.md`: bảng bước → chạy được / vướng / chưa thử, thời gian `uv sync` lần đầu, ảnh chụp nếu có (không có mật khẩu, mã băm).
9. **Dọn.**
   - Tắt app.
   - Xóa `D:/T155-sach`. `.venv` có đường dẫn dài: nếu xóa thường không được thì dùng `shutil.rmtree` với tiền tố `\\?\`.
   - Không đụng thư mục app thật, `data/` thật, `.env` thật.

## 7. Việc 4: đề xuất gắn nhãn `v1.0` (Chỉ Huy làm)

Sau khi T-155 (và báo cáo Soi Lỗi việc 3) gộp vào `main`, gắn nhãn cho **commit gộp đó** trên `main`, không cho commit trên nhánh `team/T-155`:

```
git tag -a v1.0 -m "Bản 1.0 (03/12/2026): bản thủ công đã kiểm định; xem docs/BAN-1.0.md" <commit gộp>
git push origin refs/tags/v1.0
```

- Kiểm trước: `git tag -l v1.0` rỗng (chưa có nhãn trùng tên), `git status` sạch.
- Nhãn chỉ đánh dấu, không đổi gì trên máy chủ dự án. GitHub Desktop vẫn cập nhật như cũ (Fetch, Pull). Bản 1.1 gắn `v1.1` theo cùng cách.
