# Báo cáo T-155 · Đóng gói bản 1.0 · Việc 3: cài thử bản sạch · Soi Lỗi

| Mục | Nội dung |
|---|---|
| Agent | Soi Lỗi (`soi-loi`) · model: Claude Opus 5.5 · dưới Chỉ Huy B |
| Phiếu | [T-155](../tickets/T-155-dong-goi-ban-1-0.md) việc 3 · README «Cài trên máy mới (bản 1.0)» và các bước cho Soi Lỗi ở [`T-155-thu-ky.md`](T-155-thu-ky.md) mục 6 |
| Bản thử | `team/T-155` `d258a6b` (README mới, `docs/BAN-1.0.md`), clone từ GitHub vào thư mục tạm mới `D:/ProMetal-ToolSEO/cai-thu-1.0` (ngoài thư mục app thật). Sau lượt thử, nhánh có thêm `ccbd88e` (biên bản Lá Chắn); commit này chỉ thêm `docs/team/reports/T-155-la-chan.md`, README và mã không đổi |
| Máy | Windows 11 Pro của chủ dự án. `uv 0.13.4` và Python 3.12.15 (do `uv` quản lý) có sẵn |
| Ngày | 2026-12-03, 14:44 → 15:01 (+07, giờ máy) |
| **Kết luận** | **ĐẠT.** Làm đúng README bước 1–3 trên Windows: app mở trang đăng nhập, đăng nhập được bằng mật khẩu thử, mọi trang mở không lỗi. Mọi thẻ, nút mà bước 4–10 nhắc tới đều có trên màn hình, trừ các nút chỉ hiện sau khi đã có khóa hay file khóa (chưa thử). README: **0 chỗ sai**, **4 góp ý thêm chữ** (R-1 → R-4, không chặn). Ghi nhận cho Chỉ Huy: máy này có biến môi trường `GEMINI_API_KEY` mà app luôn dùng trước `.env` (G-1); thẻ Hẹn giờ trong app còn một câu cũ (G-2). Đã tắt app thử, xóa thư mục tạm; không đụng app thật |

## Tóm tắt (cho chủ dự án)

- Tôi cài thử bản 1.0 vào một thư mục mới trên máy này, làm đúng hướng dẫn «Cài trên máy mới»: bấm `run.bat` lần đầu, đặt mật khẩu bằng `set_password.bat`, mở lại rồi đăng nhập. **Cài được, đăng nhập được**, các trang mở bình thường.
- Thời gian:
  - trên máy này (đã có sẵn công cụ `uv`): lần đầu khoảng **2 phút** tới khi app mở; các lần sau khoảng 8 giây;
  - máy mới hoàn toàn: riêng phần tải thư viện mất khoảng **1 phút** với mạng ở đây, cộng thời gian tự cài `uv` và Python (chưa thử được vì máy này đã có).
- Tên các thẻ, các nút trong hướng dẫn khớp với màn hình.
- Nên thêm vài dòng vào hướng dẫn:
  - mật khẩu cần ít nhất 8 ký tự;
  - đặt mật khẩu xong thì nhấn phím bất kỳ để đóng cửa sổ;
  - cách xử lý khi app báo khóa AI «đang được đặt trong biến môi trường của máy».
- **Một điều anh/chị cần biết:** máy này có sẵn một khóa Gemini đặt trong «biến môi trường» của Windows (một cài đặt nằm ngoài file `.env`). App luôn dùng khóa đó, nên khóa nhập ở Cài đặt không có tác dụng. Nếu đó đúng là khóa đang dùng thì không sao; sau này đổi khóa thì phải đổi ở chỗ đó.
- Đã xóa sạch bản cài thử. App thật đang chạy (cổng 8501) không bị đụng.

## Đã thay đổi

| File | Thay đổi |
|---|---|
| `docs/team/reports/T-155-soi-loi.md` | Báo cáo này. Không sửa README, mã hay file nào khác |

## 1. Từng bước

Cách làm chung:
- không gọi AI, Google, WordPress thật;
- không nhập khóa, không bấm nút gọi mạng;
- app thử chạy ở cổng 8502, mở bằng khung trình duyệt của phiên.

| Bước README | Làm thế nào khi thử | Kết quả |
|---|---|---|
| **1.** GitHub Desktop → Clone repository | `git clone --branch team/T-155` vào `D:/ProMetal-ToolSEO/cai-thu-1.0`. GitHub Desktop: **chưa thử** | Chạy được: 6 giây, 30 MB; có `.env.example`, chưa có `.env`, `.venv` |
| **2.** Bấm đúp `run.bat` lần đầu | Gọi `run.bat` bằng đường dẫn đầy đủ (như khi bấm đúp), chạy nền. Đặt `STREAMLIT_SERVER_HEADLESS=true` để không mở tab trong trình duyệt thật của chủ dự án | **Chạy được.**<br>• `uv` có sẵn nên nhánh «máy chưa có `uv`, `run.bat` tự cài»: **chưa thử**.<br>• `uv sync` tạo `.venv`, cài 69 gói: 1 phút 34 giây.<br>• Có dòng `warning: Failed to hardlink files; falling back to full copy…`: bộ đệm `uv` ở ổ C:, thư mục cài ở ổ D: (R-3).<br>• App mở sau khoảng 2 phút, ở **cổng 8502**: cổng 8501 đang là app thật nên Streamlit tự sang cổng kế, đúng README mục 13 «Lỡ mở app hai lần».<br>• Trang báo «Chưa đặt mật khẩu đăng nhập (hoặc APP_PASSWORD_HASH trong file .env bị sai).», kèm cách đặt bằng `set_password.bat` |
| 2 (cuối mục 2) `uv --version` ≥ 0.13.4 | `uv --version` | `uv 0.13.4`: đủ |
| **3.** Đóng cửa sổ đen | Tắt cả cây tiến trình của `run.bat` (cmd → uv → streamlit → python) | App thử tắt; app thật ở 8501 vẫn chạy |
| 3. Bấm đúp `set_password.bat`, gõ mật khẩu hai lần | `getpass` đọc thẳng bàn phím, đưa chữ qua ống không được. Chạy `set_password.bat` trong một console riêng không có cửa sổ, gửi phím như người gõ (script `type_password.py`). Mật khẩu thử 20 ký tự ngẫu nhiên, không ghi ra đâu ngoài thư mục nháp, đã xóa | **Chạy được**, 8 giây:<br>• hỏi «Nhập mật khẩu mới (gõ sẽ không hiện chữ):», rồi «Nhập lại mật khẩu:»;<br>• báo «Đã lưu mật khẩu mới vào …\.env.» và «Nếu app đang chạy, hãy tải lại trang (F5) rồi đăng nhập bằng mật khẩu mới.»;<br>• cuối cùng «Press any key to continue . . .» (R-2);<br>• chữ gõ không hiện trên màn hình console.<br>**`.env`:**<br>• tạo từ `.env.example`, đủ 69 dòng như mẫu, chỉ khác dòng `APP_PASSWORD_HASH` (mã băm `pbkdf2…`);<br>• `APP_TIMEZONE=Asia/Ho_Chi_Minh`, 10 dòng còn lại để trống;<br>• git bỏ qua `.env` (`.gitignore`) |
| 3. Bấm đúp `run.bat` lần nữa, đăng nhập | Như bước 2 | **Chạy được.**<br>• `uv sync` 1 giây (không cài gì thêm); app mở sau 8 giây, cổng 8502.<br>• Đăng nhập bằng mật khẩu thử: trang **Bài viết** mở, menu trên cùng Bài viết · Soạn bài · Kế hoạch · Theo dõi · Cài đặt · Kết nối WordPress.<br>• Khung «Đang viết» là 3 bài mẫu nhãn «🧪 Bản demo» (README mục 4 đã ghi; R-4).<br>• Tải lại trang thì phải đăng nhập lại (đúng README mục 4) |
| **4.** Các dòng `.env`; **Cài đặt → 🔌 Kết nối** | Mở thẻ, chỉ đọc | Bảng 9 dòng của README phủ đủ 12 biến trong `.env.example`.<br>**Thẻ khóa AI:**<br>• Claude, ChatGPT: «⚪ Chưa khai báo»;<br>• **Gemini: «✅ Đã khai báo»**, kèm câu «Khóa Gemini (Google) đang được đặt trong biến môi trường của máy (được ưu tiên hơn file .env), nên khóa nhập ở đây sẽ không có hiệu lực. Muốn dùng khóa mới, hãy gỡ biến GEMINI_API_KEY khỏi máy.» (G-1).<br>**Khung «Các kết nối khác»:**<br>• «✅ Mật khẩu đăng nhập — đã khai báo»;<br>• WordPress, Google service account, Google Sheets, Search Console, Thư mục ảnh: «⚪ … — chưa khai báo» |
| **5.** Khóa Gemini (thẻ Gemini → dán khóa → **Lưu** → **Kiểm tra**) | Chỉ đọc; không nhập khóa, không bấm | Có ô dán khóa, nút **Lưu**, **Kiểm tra**, **Xóa**, link `aistudio.google.com/apikey`.<br>Soạn bài ghi «Đang tắt tìm Google: AI không đọc bài đối thủ.».<br>Thử mù ghi «Đang dùng trong config/ai.toml: gemini-3.8-flash».<br>Khớp README |
| **6.** Kết nối WordPress | Mở menu, đọc | «Chưa khai báo WordPress. Điền WORDPRESS_URL, WORDPRESS_USERNAME và WORDPRESS_APP_PASSWORD trong file .env.», «xem mục Kết nối WordPress trong README.md». Nút **Kiểm tra kết nối** chỉ hiện khi đã điền: **chưa thử** |
| **7.** Google | Đọc thẻ **📗 Google** | Có «🔑 Tài khoản dịch vụ Google (file khóa) ⚪ Chưa khai báo», kèm dặn điền `GOOGLE_SERVICE_ACCOUNT_FILE` trong `.env`, file đặt ngoài thư mục phần mềm, thư mục ảnh, thư mục đồng bộ.<br>Có ô link Sheet, nút **Lưu**, **Kiểm tra kết nối**, **Chuẩn bị trang tính**.<br>Khung **📈 Search Console** có **🔎 Tìm thuộc tính**, **✅ Kiểm tra**.<br>Email tài khoản dịch vụ và nút **Lưu thuộc tính đã chọn** chỉ hiện khi đã có file khóa: **chưa thử** |
| **8.** Thư mục ảnh | Đọc thẻ **🖼️ Ảnh** | «Chưa khai báo. Điền IMAGE_FOLDERS trong file .env.»: khớp |
| **9.** Hẹn giờ, Đăng ngay | Đọc thẻ **📅 Hẹn giờ, đăng** | Có ô «Tôi hiểu: bài sẽ được hẹn giờ/đăng công khai thật trên website» và công tắc «Bật Hẹn giờ và Đăng ngay»: khớp. Chữ trong app còn câu cũ (G-2) |
| **10.** Thử một bài nháp | Mở Soạn bài, đọc; không chạy AI, không gửi | Đủ 5 bước «1 · Chuẩn bị», «2 · Dàn ý», «3 · Viết & kiểm tra», «4 · SEO», «5 · Xuất bản». Mở trang lần đầu mất khoảng 9 giây |
| Kế hoạch, 📈 Theo dõi | Mở menu, đọc | Mở được, báo đúng việc cần làm trước. Kế hoạch: «Chưa kết nối Google Sheets… Vào Cài đặt → 📗 Google…». Theo dõi: «Chưa chọn thuộc tính Search Console…» |
| Dọn | | **Xong:**<br>• tắt app thử;<br>• xóa `D:/ProMetal-ToolSEO/cai-thu-1.0`, gồm `.venv` 387 MB, `.env` thử và `data/drafts.sqlite` (app tạo khi mở trang). Dùng `shutil.rmtree` với tiền tố `\\?\`;<br>• kiểm: thư mục không còn, không còn tiến trình nào của bản thử.<br>Thư mục app thật, `data/` thật, `.env` thật không đụng tới |

Nhật ký máy chủ của app thử: không có dòng lỗi.

Console trình duyệt có:
- lỗi «không kết nối được», lúc app thử bị tắt;
- 404 ở `…/tracking/_stcore/health`: Streamlit tự dò khi mở thẳng địa chỉ trang con.

Cả hai đều không phải lỗi của app.

## 2. Thời gian cài lần đầu

| Lúc | Thời gian |
|---|---|
| Clone từ GitHub | 6 giây, 30 MB |
| `run.bat` lần đầu trên máy này. Bộ đệm `uv` có sẵn, ở ổ C:; thư mục ở ổ D: nên chép đầy đủ | `uv sync` 1 phút 34 giây, trong đó cài 69 gói 1 phút 22 giây; app mở sau khoảng 2 phút |
| **Đo thêm, giống máy mới:** `uv sync` với bộ đệm trống, bộ đệm và `.venv` cùng ổ C:, đặt trong thư mục nháp (đã xóa) | **60 giây**: tải và dựng 69 gói 49 giây, cài 9 giây. Bộ đệm 393 MB; `.venv` 387 MB |
| Máy mới thật cộng thêm | Tự cài `uv` (tải từ astral.sh) và Python 3.12 (`uv` tự tải): **chưa thử** |
| `set_password.bat` | 8 giây |
| `run.bat` các lần sau | 8 giây tới khi app mở |

## 3. Góp ý README (Thư Ký sửa; không chặn)

- **R-1:** Thêm vào mục 13, hay ngay bước 5, ca câu báo «Khóa … đang được đặt trong biến môi trường của máy (được ưu tiên hơn file .env)…» ở thẻ khóa AI, kèm cách gỡ biến. Có thể viết như câu `set_password` đang hướng dẫn cho `APP_PASSWORD_HASH`:
  - Start, gõ «environment variables» (Windows tiếng Việt: «biến môi trường»);
  - mở «Edit environment variables for your account»;
  - xóa dòng `GEMINI_API_KEY`;
  - tắt rồi mở lại app.

  Hiện README chỉ có ca `GSC_SITE_URL` (mục 15). Máy của chủ dự án đang gặp đúng ca này (G-1).
- **R-2:** Bước 3 (và mục 2 bước 4) ghi thêm:
  - mật khẩu **ít nhất 8 ký tự** (ngắn hơn thì cửa sổ báo «Mật khẩu cần ít nhất 8 ký tự. Thử lại.»);
  - thấy «Đã lưu mật khẩu mới…» thì **nhấn phím bất kỳ** để đóng cửa sổ. Windows tiếng Anh ghi «Press any key to continue . . .».
- **R-3:** Bước 2: lần đầu có thể thấy dòng `warning: Failed to hardlink files; falling back to full copy…` khi thư mục phần mềm không cùng ổ với ổ C:. Bình thường, không cần làm gì.
- **R-4 (tùy chọn):** Bước 3: nhắc rằng đăng nhập xong, trang Bài viết có sẵn 3 bài mẫu nhãn «🧪 Bản demo» (mục 4 đã ghi), để người mới không tưởng là bài thật.
- Báo cáo Thư Ký mục 6 (không phải README): cửa sổ đen in dòng «URL: http://localhost:8502», không phải «Local URL», vì `.streamlit/config.toml` đặt `address = "localhost"`. README mục 13 viết «địa chỉ in trong cửa sổ đen»: đúng.
- Hai góp ý của Lá Chắn (`T-155-la-chan.md` mục 3) không trùng bốn góp ý trên. Thư Ký có thể làm chung một lượt. R-1 nói chỗ đặt khóa API: Lá Chắn nên đọc lại câu chữ (theo ý 3 của Lá Chắn: đọc lại khi phần sửa đụng hướng dẫn bảo mật).
- Gắn nhãn `v1.0`: phía Soi Lỗi không còn gì chặn. Theo Lá Chắn, chờ README sửa theo các góp ý (nếu Chỉ Huy cho sửa).

## 4. Ghi nhận cho Chỉ Huy (ngoài README)

- **G-1:** Máy chủ dự án có **biến môi trường người dùng `GEMINI_API_KEY`** (Windows, `HKCU\Environment`; tôi chỉ kiểm tên, không đọc giá trị).
  - App, kể cả app thật, dùng biến này trước `.env` và bỏ qua khóa nhập ở Cài đặt. Vì vậy bản cài thử cũng thấy Gemini «đã khai báo».
  - Nên hỏi chủ dự án: đây có đúng là khóa đang dùng, đặt có chủ ý? Khi đổi khóa (như `SU-CO-2026-11-04`) phải đổi cả ở biến này.
  - Các biến khác của app (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `APP_PASSWORD_HASH`, `WORDPRESS_*`, `GOOGLE_*`, `GSC_SITE_URL`, `IMAGE_FOLDERS`, `APP_TIMEZONE`) không có trong biến môi trường người dùng hay máy.
  - Trong lúc thử, tôi không bấm nút nào gọi AI.
- **G-2:** Thẻ 📅 Hẹn giờ, đăng còn câu «Chỉ bật sau buổi thử thật trên website cùng Chỉ Huy.». Câu này cũ từ sau T-154 (03/12, Lá Chắn cho bật có điều kiện). README bước 9 và `docs/BAN-1.0.md` đã đúng. Sửa chữ trong app ở phiếu sau, vì T-155 không sửa mã.
- **G-3:** `run.bat` chạy `uv sync`, nên cài cả nhóm thư viện dành cho người phát triển (pytest, ruff…) vào máy người dùng. Lượt bộ đệm trống có tải `ruff`. Có từ trước, không hại. Có thể thêm `--no-dev` ở phiếu sau nếu muốn gọn.
- **G-4:** Trang Kế hoạch, ô tải file: nhãn ghi «tối đa 1 MB», dòng nhỏ mặc định của Streamlit ghi «200MB per file». Có từ trước.
- **Chưa thử:**
  - GitHub Desktop;
  - nhánh `run.bat` tự cài `uv`;
  - trình duyệt tự mở;
  - bước 5–10 làm thật (cần khóa, tài khoản, file khóa thật);
  - Mac.

## 5. Lệnh đã chạy

```text
# Windows 11, Git Bash + PowerShell. uv 0.13.4. Không gọi AI, Google, WordPress thật.
git clone -q --branch team/T-155 https://github.com/<chủ kho>/ProMetal-ToolSEO.git D:/ProMetal-ToolSEO/cai-thu-1.0
  → 6 s, d258a6b
netstat: 127.0.0.1:8501 LISTENING = app thật (D:\ProMetal-ToolSEO\ProMetal-ToolSEO\.venv\...\streamlit.exe)
STREAMLIT_SERVER_HEADLESS=true cmd /c "D:\ProMetal-ToolSEO\cai-thu-1.0\run.bat" < NUL   (run_app.sh, ghi giờ từng dòng)
  14:47:34 bắt đầu → 14:49:08 "Installed 69 packages in 1m 22s" → 14:49:33 "URL: http://localhost:8502"
taskkill /PID <cmd của run.bat> /T /F   (kiểm dòng lệnh có cai-thu-1.0\run.bat trước khi tắt)
python type_password.py <thư mục thử> <file mật khẩu nháp> <file chép màn hình> new
  → 5,3 s từ lúc mở console: thấy hai dòng hỏi, «Đã lưu mật khẩu mới…», «Press any key…»; mã 0;
    mật khẩu không hiện trên màn hình console
so .env với .env.example: 69/69 dòng, khác đúng dòng 15 (APP_PASSWORD_HASH)
run.bat lần 2: 14:52:30 bắt đầu → 14:52:38 "URL: http://localhost:8502"; đăng nhập trong khung trình duyệt
Đo thêm: UV_CACHE_DIR=<nháp>/uvcache UV_PROJECT_ENVIRONMENT=<nháp>/venv-cold uv sync
  → "Prepared 69 packages in 48.88s", "Installed 69 packages in 8.89s", 60 s, bộ đệm 393 MB
Dọn: shutil.rmtree("\\?\D:\ProMetal-ToolSEO\cai-thu-1.0"), bộ đệm và venv đo; xóa file mật khẩu thử
  → Test-Path: False; không còn tiến trình có "cai-thu-1.0"; 8501 vẫn là app thật
# detect-secrets (uvx, PYTHONUTF8=1, bản sao ngoài git kèm file mồi tiếng Việt): chỉ file mồi bị
#   báo (khóa AWS mẫu), báo cáo này sạch
```
