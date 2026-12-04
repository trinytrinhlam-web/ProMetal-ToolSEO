# Biên bản Lá Chắn T-155 (rút gọn) · Tài liệu đóng gói bản 1.0: README «Cài trên máy mới», mục 11 theo T-154, `docs/BAN-1.0.md`

| Mục | Nội dung |
|---|---|
| Agent | Lá Chắn (`la-chan`) · model: **Claude Fable 5.1** (`claude-fable-5-1`; kiểm dòng «You are powered by» trước khi viết) |
| Phiếu | [T-155](../tickets/T-155-dong-goi-ban-1-0.md) · Thư Ký [T-155-thu-ky.md](T-155-thu-ky.md) (`d258a6b`) · phần cài thử bản sạch của Soi Lỗi chưa có lúc viết biên bản này |
| Nhánh | `team/T-155` đầu `d258a6b`, gốc `main` `1e6515d` (đã có T-154); worktree `wt-T-155` |
| Ngày | 2026-12-03, bắt đầu 14:44, kết thúc 15:01 (+07:00, theo lệnh `date`) |
| Mức kiểm | Rút gọn: đọc diff `README.md` (+136/−14), `docs/BAN-1.0.md` (mới, 93 dòng), báo cáo Thư Ký; đối chiếu với mã, biên bản T-154, `security.md`; chạy 5 file test đọc README trong `wt-T-155` |
| Kết luận | **ĐẠT** — gộp `main` được ngay về mặt tài liệu và bảo mật; không giá trị bí mật nào; hướng dẫn bảo mật đúng; giới hạn ghi đúng. Hai góp ý Thấp cho Thư Ký (mục 3), không chặn. Gắn nhãn `v1.0` sau khi Soi Lỗi cài thử bản sạch xong |

## Tóm tắt (cho chủ dự án)

- **Tài liệu không chứa khóa, mật khẩu, email hay đường dẫn thật nào.** Tôi quét bằng công cụ dò bí mật (có file mồi để chắc công cụ chạy) và đọc tay: chỉ có tên miền website (công khai) và mã số sáu ảnh thử trong Media (không phải bí mật).
- **Hướng dẫn bảo mật đúng với cách app chạy:** file `.env` không gửi đi, không lên GitHub (dự án đã chặn sẵn); file khóa Google để ngoài thư mục phần mềm, thư mục ảnh và thư mục đồng bộ mây; WordPress dùng tài khoản Biên tập viên riêng và mật khẩu ứng dụng, mỗi máy một mật khẩu; trước bài hẹn giờ hay đăng ngay đầu tiên phải đặt tên hiển thị và mật khẩu đăng nhập dài cho tài khoản phần mềm (đúng điều kiện tôi đặt ở T-154); việc chặn liệt kê người dùng ghi là «nên làm sớm, nhờ người làm web».
- **Gemini miễn phí** ghi đúng sổ rủi ro ngày 18/11: Google có thể dùng chữ và ảnh gửi lên; ảnh có mặt người, số nhà, biển hiệu thì tự gõ alt.
- **Giới hạn ghi thật:** Mac chưa thử trên máy thật, ảnh HEIC tạm tắt, chưa có chế độ tự động và tạo ảnh AI trong app (bản 1.1), FAQ chưa gửi lên website, chưa sửa bài cũ, chưa có GA4.
- **Hai chỗ nên thêm một câu** (không chặn): chép `.env` sang máy thứ hai bằng USB xong thì xóa khỏi USB (như đã dặn với file khóa); lần đầu `run.bat` tải `uv` từ trang của nhà phát hành (astral.sh), nên cần mạng tin cậy.

## 1. Đã kiểm

| Việc | Kết quả |
|---|---|
| Phạm vi | Đúng phiếu: chỉ `README.md`, `docs/BAN-1.0.md`, báo cáo; không sửa mã, không sửa `.env.example` |
| Bí mật | `detect-secrets` (`PYTHONUTF8=1`, bản sao `README.md`, `docs/BAN-1.0.md`, báo cáo Thư Ký, `.env.example`, có file mồi): chỉ bắt file mồi. Đọc tay phần thêm: không email, tên đăng nhập, mã Sheet, mã project, đường dẫn file khóa, mật khẩu ứng dụng; tên miền website và mã Media sáu ảnh thử là thông tin công khai |
| `.env` | README bước 4 và mục 5: «Không gửi file này cho ai, không đưa lên GitHub»; `.gitignore` có `.env`, `.env.*`, `data/`. Bảng 9 dòng `.env` khớp đủ 12 tên biến của `.env.example` (`ANTHROPIC`, `OPENAI` gộp một dòng; `WORDPRESS_*` gộp một dòng). Khóa AI nhập trong app, app không hiện lại; bảng «Các kết nối khác» chỉ «đã khai báo / chưa khai báo» (`settings.py:1029-1037`, U2) |
| File khóa Google | Bước 7: «cất file khóa **ngoài** thư mục phần mềm, thư mục ảnh và thư mục đồng bộ lên mây» (đúng LC-T094-11, thêm cả mây); tài khoản dịch vụ không cấp vai trò; Sheet quyền Người chỉnh sửa; Search Console quyền **Hạn chế**, không Toàn quyền, không Owner (LC-T120); mục 14 giữ cách xử lý khi lộ file khóa (xóa khóa trên Google Cloud, tạo khóa mới) |
| WordPress | Tài khoản **Biên tập viên** riêng; mật khẩu ứng dụng tạo khi đăng nhập bằng chính tài khoản đó, mỗi máy một mật khẩu; `WORDPRESS_USERNAME` là tên đăng nhập, không phải tên mật khẩu ứng dụng; kiểm tra kết nối phải thấy «vai trò: editor», «Đăng bài: ✅» (`wordpress.py:123-126`, đúng chuỗi mã), «SiteSEO: ghi được» |
| T-154 → mục 11, `BAN-1.0.md` | Điều kiện 1 của T-154 (Biệt danh + Tên hiển thị công khai + mật khẩu đăng nhập dài, trước bài thật đầu tiên) có ở README bước 6, mục 11 «Trước khi dùng thật» và `BAN-1.0.md` việc 1 (bắt buộc), kèm lý do đúng (bài công khai hiện tên tác giả). Bốn khuyến nghị của T-154 (chặn `/wp-json/wp/v2/users`, mật khẩu quản trị mạnh và giới hạn đăng nhập sai, Instant Indexing, sáu ảnh thử, hai mật khẩu ứng dụng cũ) thành việc 2–7 «nên làm sớm». Ba ghi nhận giao diện của T-154 ghi đúng mức Thấp, không chặn; lời dặn «đọc kỹ dòng Hình thức» có mặt. «Lá Chắn cho dùng với bài thật từ 03/12/2026, kèm một điều kiện»: đúng kết luận T-154 |
| Gemini miễn phí | Bước 5 và `BAN-1.0.md`: không tìm Google, 503, hạn mức ngày, «Google có thể dùng chữ và ảnh gửi lên để cải tiến sản phẩm (chấp nhận 18/11/2026)», tự gõ alt với ảnh có mặt người, số nhà, biển hiệu: đúng dòng sổ rủi ro 18/11 của `security.md` §6 và README 7.2 |
| Giới hạn | Mac chưa thử máy thật (đúng `CLAUDE.md`, memory 22/10); HEIC tạm tắt (`HEIC_ENABLED = False`, T-107); chưa có chế độ tự động, tạo ảnh AI trong app, nút 🎨 Tạo ảnh khóa (`[tasks.image]` tắt); FAQ chưa gửi (T-132); chưa sửa bài cũ, 301; chưa GA4; ghi Sheet sau khi gửi chưa thử với Sheet thật (T-154 khuyến nghị): đều đúng |
| Hướng dẫn khớp mã | `run.bat`: chưa có `uv` thì tự cài (`where uv` rồi `irm https://astral.sh/uv/install.ps1 \| iex`), có rồi thì không nâng; `pyproject.toml` `[tool.uv] required-version = ">=0.13.4"`; `hash_password.py:136, 211`: chưa có `.env` thì chép từ `.env.example`; câu «Chưa đặt mật khẩu đăng nhập…» (`main.py:44`). Thư Ký đã đối chiếu 58 chuỗi bằng script `ast` (báo cáo mục 4) |
| Test đọc README (`wt-T-155`, nền, log file) | `test_soi_loi_t106`, `test_soi_loi_t112`, `test_soi_loi_t138`, `test_t092_nhap_bi_xoa`, `test_t137_nhac_gui_trung`: 169 qua, 0 hỏng (15 phút 50 giây, máy bận) |

## 2. Không có gì phải sửa trước khi gộp

- Không câu nào trong README hay ghi chú bản nới một chốt bảo mật đang có (công tắc Hẹn giờ/Đăng ngay vẫn mặc định tắt, giữ trong tab; màn hình xác nhận; mật khẩu ứng dụng; quyền Hạn chế).
- Không hướng dẫn nào bảo người dùng dán khóa, mật khẩu vào chat, email hay file ngoài `.env`.
- Phần «Máy thứ hai» giữ nguyên tắc mỗi máy một `.env`, chép bằng USB; file khóa chép xong xóa khỏi USB.

## 3. Góp ý (Thấp, không chặn; Thư Ký làm khi tiện, có thể cùng lượt với kết quả cài thử của Soi Lỗi)

1. **«Máy thứ hai», dòng chép `.env` bằng USB:** thêm «chép xong xóa khỏi USB» như dòng file khóa ngay trên, vì `.env` chứa mật khẩu ứng dụng WordPress và khóa Gemini.
2. **Bước 2 «Mở app lần đầu»:** thêm nửa câu «`run.bat` tải `uv` từ trang của nhà phát hành (astral.sh)», để người cài biết lần đầu máy tải và chạy bộ cài từ internet (hành vi có từ Giai đoạn 0, không đổi ở phiếu này); làm trên mạng tin cậy.
3. Gắn nhãn `v1.0` (việc 4 của phiếu) chỉ sau khi Soi Lỗi cài thử bản sạch xong và README sửa theo (nếu có); không cần Lá Chắn đọc lại trừ khi phần sửa đụng hướng dẫn bảo mật.

## Đối chiếu tiêu chí xong

- [x] Trọng tâm của Chỉ Huy: không bí mật (mục 1); hướng dẫn bảo mật đúng: file khóa ngoài thư mục, `.env` không gửi đi, mật khẩu ứng dụng, Biên tập viên, Gemini miễn phí và sổ rủi ro 18/11, tên hiển thị và mật khẩu dài trước bài hẹn giờ đầu (T-154), chặn liệt kê người dùng, chép `.env` sang máy thứ hai (mục 1, 2); giới hạn đúng (mục 1).
- [x] Chỉ đọc; test chỉ chạy trong `wt-T-155`; không gọi website thật; `detect-secrets` sạch.
- [x] Kết luận ĐẠT; hai góp ý Thấp (mục 3).

## Lượt 2 (đọc lại phần sửa README, 2026-12-03)

| Mục | Nội dung |
|---|---|
| Model | Claude Fable 5.1 (kiểm dòng «You are powered by» trước khi viết) |
| Đọc | `git diff 89e528c 621bca3 -- README.md` (9 dòng thêm, 4 dòng sửa; Chỉ Huy B sửa theo Soi Lỗi R-1 → R-4 và hai góp ý Thấp ở mục 3); biên bản Soi Lỗi `T-155-soi-loi.md` mục 3. Chỉ đọc, không chạy test (Chỉ Huy chạy 6 file test đọc README) |
| Kết luận | **ĐẠT.** Ba chỗ đụng hướng dẫn bảo mật đều đúng với mã và với câu chữ app đang dùng; một gợi ý chữ (Thấp, không chặn) ở dưới |

1. **Khóa AI trong biến môi trường của máy** (bước 5, dòng mới ở mục 13): đúng. App đọc `os.environ` trước `.env` (`config.py:114-124`, T-105, LC-T120-23); câu báo trích đúng chuỗi `settings.py:95`; cách gỡ («Edit environment variables for your account» → chọn dòng → Delete → OK, đóng cửa sổ đen rồi mở lại) khớp hướng dẫn sẵn có của `set_password` (`hash_password.py:91-92`) và đúng phạm vi biến của tài khoản (không đụng biến hệ thống). Không có giá trị khóa nào trong README.
   - Gợi ý chữ (Thấp): thay «Đúng là khóa đang dùng thì để nguyên» bằng lời khuyên nên **gỡ biến rồi nhập khóa trong app**, để mọi khóa nằm một chỗ là `.env`: biến môi trường của tài khoản Windows được mọi chương trình chạy dưới tài khoản đó đọc (kể cả bản thử của app, như Soi Lỗi G-1 gặp), và lần đổi khóa sau (như sự cố 04/11) dễ quên biến này nên app vẫn dùng khóa cũ. Giữ câu hiện tại cũng không sai.
2. **Chép `.env` bằng USB rồi xóa khỏi USB** («Máy thứ hai» và mục 5): đúng góp ý 1 của mục 3; lý do ghi đúng (mật khẩu ứng dụng WordPress, khóa AI).
3. **Bộ cài `uv` tải từ astral.sh, làm ở mạng nhà hoặc công ty**: đúng góp ý 2 của mục 3; `run.bat` chạy `irm https://astral.sh/uv/install.ps1 | iex` khi máy chưa có `uv`.
4. R-2 (mật khẩu ít nhất 8 ký tự, nhấn phím bất kỳ), R-3 (cảnh báo hardlink của `uv` khi thư mục khác ổ C:), R-4 (ba bài mẫu «🧪 Bản demo»): không đụng bảo mật, chữ khớp hành vi.
