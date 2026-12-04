# SEO App

Phần mềm chạy ngay trên máy tính (Windows và Mac) để triển khai kế hoạch SEO cho website WordPress: nghiên cứu, viết bài bằng AI, xử lý ảnh, tối ưu meta/schema, gắn liên kết nội bộ, đăng bài và theo dõi thứ hạng.

App mở trong trình duyệt tại địa chỉ `http://localhost:8501`. Địa chỉ này chỉ dùng được trên chính máy bạn, người khác không truy cập được.

> **Trạng thái:** **bản 1.0** (03/12/2026; có gì, giới hạn, việc nên làm trên website: [`docs/BAN-1.0.md`](docs/BAN-1.0.md)). Đã có đăng nhập, kết nối WordPress (kiểm tra kết nối, xem chuyên mục/thẻ, tạo thử bài nháp chữ), viết bài bằng AI (đang dùng Gemini Flash miễn phí; dùng được cả Claude, ChatGPT; có thử mù để chọn mô hình, xem mục 7), chọn ảnh thật từ thư mục cho bài (mục 9), bước SEO: tiêu đề, mô tả cho Google, đường dẫn, liên kết nội bộ, schema hỏi đáp (mục 10), gửi bài lên website dạng Nháp, Hẹn giờ hay Đăng ngay, có thể ghi luôn tiêu đề, mô tả SEO vào SiteSEO (mục 11; Hẹn giờ, Đăng ngay bật tay mỗi lần dùng), kế hoạch trên Google Sheets (mục 14), theo dõi lượt hiển thị, lượt click, vị trí từng bài trên Google qua Search Console (mục 15). Chế độ tự động (AI tự chạy hết các bước, bạn duyệt một lần ở bước cuối) để dành cho bản 1.1.

---

## Cài trên máy mới (bản 1.0)

Làm lần lượt từ bước 1 tới bước 10. Bước nào cũng có phần chi tiết ở mục ghi trong ngoặc.

1. **Cài GitHub Desktop và tải phần mềm** (mục 1). Cài GitHub Desktop, đăng nhập GitHub, chọn **File → Clone repository** → `ProMetal-ToolSEO`. Chọn thư mục lưu **trên ổ máy**: không nằm trong Google Drive, OneDrive hay thư mục ảnh.
2. **Mở app lần đầu**: bấm đúp `run.bat` (Mac: `run.command`, mục 3).
   - Máy chưa có `uv` thì cửa sổ đen tự cài `uv`, Python và thư viện: mất vài phút, cần mạng. Bộ cài `uv` tải từ trang của nhà phát hành (astral.sh), nên làm ở mạng nhà hoặc công ty, không dùng Wi-Fi công cộng.
   - Máy đã có `uv` từ trước thì `run.bat` **không** nâng nó. Kiểm `uv --version` phải từ 0.13.4 trở lên (cuối mục 2).
   - Lần đầu có thể thấy dòng `warning: Failed to hardlink files; falling back to full copy…` (khi thư mục phần mềm không nằm trên ổ C:): bình thường, không cần làm gì.
   - Trình duyệt mở app và báo «Chưa đặt mật khẩu đăng nhập…»: bình thường.
3. **Đặt mật khẩu**: đóng cửa sổ đen, bấm đúp `set_password.bat`, gõ mật khẩu hai lần (chữ không hiện khi gõ). Lần đầu, việc này tự tạo file `.env` từ file mẫu `.env.example`. Bấm đúp `run.bat` lần nữa và đăng nhập.
   - Mật khẩu cần **ít nhất 8 ký tự**. Thấy «Đã lưu mật khẩu mới…» thì nhấn phím bất kỳ để đóng cửa sổ.
   - Đăng nhập xong, trang **Bài viết** có sẵn 3 bài mẫu nhãn «🧪 Bản demo»: dữ liệu mẫu, không phải bài thật (mục 4).
4. **Các dòng trong file `.env`** (mục 5). Mở bằng Notepad; sửa xong thì tắt app (đóng cửa sổ đen) rồi mở lại. Không gửi file này cho ai, không đưa lên GitHub.

   | Dòng | Cần cho | Cách điền |
   |---|---|---|
   | `APP_PASSWORD_HASH` | Đăng nhập app (**bắt buộc**) | `set_password.bat` tự ghi; đừng tự gõ |
   | `APP_TIMEZONE` | Giờ hẹn đăng | Để nguyên `Asia/Ho_Chi_Minh` |
   | `GEMINI_API_KEY` | Mọi việc AI (**bắt buộc** để viết bài) | Nhập trong app, bước 5 |
   | `ANTHROPIC_API_KEY`, `OPENAI_API_KEY` | Không cần ở bản 1.0 | Để trống; chỉ cần khi đổi sang Claude, ChatGPT (mục 7.2) |
   | `WORDPRESS_URL`, `WORDPRESS_USERNAME`, `WORDPRESS_APP_PASSWORD` | Gửi bài, liên kết nội bộ, trang 📈 Theo dõi (**bắt buộc** để gửi bài) | Sửa tay, bước 6 |
   | `GOOGLE_SERVICE_ACCOUNT_FILE` | Trang Kế hoạch (Google Sheets), trang 📈 Theo dõi (Search Console) | Sửa tay, bước 7 |
   | `GOOGLE_SHEET_ID` | Trang Kế hoạch | App tự ghi khi bạn dán link Sheet ở Cài đặt (bước 7) |
   | `GSC_SITE_URL` | Trang 📈 Theo dõi | App tự ghi khi bạn chọn thuộc tính ở Cài đặt (bước 7) |
   | `IMAGE_FOLDERS` | Chọn ảnh thật cho bài | Sửa tay, bước 8 |

   Muốn biết mục nào đã điền: **Cài đặt → 🔌 Kết nối**. Khóa AI xem ở thẻ từng hãng; các mục khác ở khung «Các kết nối khác», ghi «đã khai báo» hay «chưa khai báo» (không hiện giá trị).
5. **Khóa AI: Gemini Flash miễn phí** (mục 7, 7.1).
   - Bản 1.0 dùng mô hình `gemini-3.8-flash` cho mọi việc AI, nên chỉ cần **một khóa Gemini** gói miễn phí, lấy ở https://aistudio.google.com/apikey. Không cần khóa Claude, ChatGPT.
   - Nhập trong app: **Cài đặt → 🔌 Kết nối** → thẻ Gemini → dán khóa → **Lưu** → **Kiểm tra**.
   - Thẻ Gemini báo «Khóa Gemini (Google) đang được đặt trong biến môi trường của máy…»: máy có sẵn khóa đặt ngoài file `.env`, app dùng khóa đó và bỏ qua khóa nhập trong app. Đúng là khóa đang dùng thì để nguyên; muốn đổi khóa thì gỡ biến đó trước (mục 13).
   - Gói miễn phí có giới hạn:
     - AI không tìm Google (không đọc bài đối thủ);
     - có lúc báo bận (lỗi 503): đợi vài phút rồi bấm lại;
     - hết hạn mức trong ngày: đợi sang ngày mới.
   - Google có thể dùng chữ và ảnh gửi lên để cải tiến sản phẩm (chủ dự án đã chấp nhận ngày 18/11/2026). Ảnh có mặt người, số nhà, biển hiệu của khách thì tự gõ alt, đừng bấm **✨ AI viết alt** (mục 7.2).
6. **Kết nối WordPress** (mục 6). Phần trên website làm một lần; phần `.env` làm ở mỗi máy.
   - Tạo tài khoản **Biên tập viên** riêng cho app. Đăng nhập bằng chính tài khoản đó, tạo **mật khẩu ứng dụng** (mỗi máy có thể tạo một mật khẩu riêng, đặt tên theo máy).
   - Điền `WORDPRESS_URL`, `WORDPRESS_USERNAME` (tên đăng nhập của tài khoản Biên tập viên, không phải tên của mật khẩu ứng dụng), `WORDPRESS_APP_PASSWORD`. Tắt, mở lại app.
   - Bật **AI Abilities** của SiteSEO (từ bản 1.4.0) để app ghi được tiêu đề, mô tả SEO.
   - Menu **Kết nối WordPress** → **Kiểm tra kết nối**. Phải thấy:
     - «vai trò: editor»;
     - «Viết bài: ✅ · Đăng bài: ✅ · Tải ảnh lên: ✅»;
     - «SiteSEO: ghi được».
   - **Trước bài hẹn giờ hay đăng ngay đầu tiên** (một lần, trên website): đặt **Biệt danh** và **Tên hiển thị công khai** cho tài khoản Biên tập viên, ví dụ «Pro-Metal», và đặt mật khẩu **đăng nhập** của tài khoản này thật dài, ngẫu nhiên (mục 11, «Trước khi dùng thật»).
7. **Google: kế hoạch và theo dõi** (mục 14, 15). Không bắt buộc; cần cho trang Kế hoạch và trang 📈 Theo dõi. Làm theo thứ tự:
   - **Trên Google Cloud (một lần):**
     - tạo project riêng, bật **Google Sheets API** và **Google Search Console API**;
     - tạo tài khoản dịch vụ (không cấp vai trò nào), tải file khóa JSON.
   - **Trên máy này:**
     - cất file khóa **ngoài** thư mục phần mềm, thư mục ảnh và thư mục đồng bộ lên mây;
     - điền `GOOGLE_SERVICE_ACCOUNT_FILE`, tắt, mở lại app;
     - **Cài đặt → 📗 Google** hiện **email của tài khoản dịch vụ**.
   - **Cấp quyền cho email đó (một lần):**
     - chia sẻ Sheet kế hoạch cho email đó, quyền **Người chỉnh sửa**;
     - thêm email đó vào Search Console, quyền **Hạn chế**.
   - **Trong app:**
     - **Cài đặt → 📗 Google**: dán link Sheet → **Lưu** → **Kiểm tra kết nối** (Sheet mới thì bấm thêm **Chuẩn bị trang tính**);
     - khung **📈 Search Console**: **🔎 Tìm thuộc tính** → chọn → **Lưu thuộc tính đã chọn** → **✅ Kiểm tra**.
   - Đã thử thật ngày 18/11/2026: số trên trang 📈 Theo dõi khớp Search Console từng bài.
8. **Thư mục ảnh** (mục 8). Không bắt buộc.
   - Điền `IMAGE_FOLDERS`: thư mục **chứa** các thư mục công trình, ví dụ trên USB hay Google Drive for Desktop.
   - Tắt, mở lại app. **Cài đặt → 🖼️ Ảnh** phải thấy «✅ tìm thấy».
   - App tạm chưa nhận ảnh HEIC của iPhone: dùng ảnh JPEG (mục 9).
9. **Hẹn giờ, Đăng ngay** (mục 11). Mặc định tắt.
   - Mỗi lần muốn dùng: **Cài đặt → 📅 Hẹn giờ, đăng** → tick «Tôi hiểu: …» → bật **Bật Hẹn giờ và Đăng ngay**.
   - Công tắc chỉ giữ trong tab đó, trong lần mở app đó.
   - Làm việc «Trước bài hẹn giờ hay đăng ngay đầu tiên» ở bước 6 trước.
10. **Thử một bài nháp** (mục 7.4, 11): **Soạn bài** → nhập từ khóa → đi hết 5 bước → hình thức **Nháp** → **📤 Gửi nháp**. Mở bài trong trang quản trị WordPress xem lại; bài thử thì xóa sau.

**Máy thứ hai**

- Làm lại bước 1–5 và bước 8.
- Bước 6: chỉ điền `.env` (có thể tạo thêm một mật khẩu ứng dụng cho máy này).
- Bước 7: chỉ làm phần «Trên máy này» (chép file khóa bằng USB, chép xong xóa khỏi USB) và phần «Trong app».
- Cũng có thể chép cả file `.env` bằng USB (chép xong xóa khỏi USB: file có mật khẩu ứng dụng WordPress và khóa AI), rồi sửa những dòng có đường dẫn riêng của máy (`GOOGLE_SERVICE_ACCOUNT_FILE`, `IMAGE_FOLDERS`).
- Bài đã gửi, kế hoạch, số liệu Google nằm trên website và Google, nên hai máy thấy như nhau. **Bài đang soạn dở** thì chỉ nằm trên máy đang soạn (thư mục `data`), máy kia không thấy.

---

## 1. Tải phần mềm về máy

Nên dùng **GitHub Desktop** (https://desktop.github.com) để sau này cập nhật chỉ cần bấm một nút:

1. Cài GitHub Desktop và đăng nhập tài khoản GitHub.
2. Chọn **File → Clone repository**, chọn `ProMetal-ToolSEO`, chọn thư mục lưu (không nằm trong Google Drive hay OneDrive, xem mục 8) → **Clone**.

Cách khác: trên trang GitHub của dự án, bấm **Code → Download ZIP**, rồi giải nén.

## 2. Chạy lần đầu trên Windows

1. Mở thư mục dự án, **bấm đúp `run.bat`**.
   - Nếu Windows hiện "Windows protected your PC", bấm **More info → Run anyway**.
2. Lần đầu, cửa sổ đen sẽ tự cài `uv` (công cụ quản lý Python), Python và các thư viện. Có thể mất vài phút, cần có mạng.
3. Trình duyệt tự mở app. Lúc này app sẽ báo **"Chưa đặt mật khẩu"**, đây là bình thường.
4. Đóng cửa sổ đen (app sẽ tắt), rồi **bấm đúp `set_password.bat`** và nhập mật khẩu hai lần (ít nhất 8 ký tự). Khi gõ mật khẩu, chữ sẽ không hiện ra. Thấy «Đã lưu mật khẩu mới…» thì nhấn phím bất kỳ để đóng cửa sổ.
5. Bấm đúp `run.bat` lần nữa và đăng nhập.

**Công cụ `uv` phải từ bản 0.13.4 trở lên.** Bản cũ hơn còn tin một chứng chỉ bảo mật đã bị lộ (lỗi GHSA-hq85-5cpj-mr62), nên kẻ xấu có thể giả kho thư viện Python để cài mã độc vào máy. Với `uv` cũ, app không mở: cửa sổ đen báo `Required uv version …` (xem mục 13). `run.bat` chỉ cài `uv` khi máy chưa có, **không tự nâng** bản đã có. Máy đã cài `uv` từ trước thì kiểm và nâng như sau:

1. Bấm phím Windows, gõ `cmd`, nhấn Enter: cửa sổ **Command Prompt** (nền đen) mở ra. Không cần mở thư mục dự án.
2. Gõ `uv --version` rồi nhấn Enter. So từng số: `uv 0.13.4`, `0.13.5`, `0.14.0`… là đủ mới, không cần làm gì thêm; `uv 0.12.23` hay `0.13.3` là cũ.
3. Bản cũ: gõ `uv self update` rồi nhấn Enter, đợi xong (cần mạng). **Làm bước này ở mạng nhà hoặc công ty, không dùng Wi-Fi công cộng**: `uv` cũ tải bản mới qua đúng kênh chứng chỉ bị lộ. Gõ lại `uv --version` để chắc đã từ 0.13.4 trở lên.
4. Đóng cửa sổ, bấm đúp `run.bat` như thường.

- Cửa sổ báo không tìm thấy lệnh `uv` (`'uv' is not recognized…` hay câu tương tự): ở bước 2, 3 gõ `%USERPROFILE%\.local\bin\uv.exe` thay cho `uv` (đó là chỗ `run.bat` cài `uv`).
- `uv self update` báo không tự nâng được (thường do `uv` được cài bằng `pip`, không phải bằng `run.bat`): gõ `pip install --upgrade uv`, hoặc cài lại `uv` theo hướng dẫn ở https://docs.astral.sh/uv/getting-started/installation/. Cũng làm ở mạng nhà hoặc công ty, không dùng Wi-Fi công cộng.

## 3. Chạy lần đầu trên Mac

1. Mở thư mục dự án, **bấm đúp `run.command`**.
   - Nếu Mac báo "không thể mở vì không xác định được nhà phát triển": **chuột phải (hoặc Control + bấm) vào file → Open → Open**. Chỉ cần làm một lần.
   - Nếu Mac báo không có quyền chạy file: mở ứng dụng **Terminal**, gõ `chmod +x ` (có dấu cách ở cuối), kéo file `run.command` vào cửa sổ Terminal, nhấn Enter. Làm tương tự với `set_password.command`.
2. Lần đầu, cửa sổ Terminal sẽ tự cài `uv`, Python và thư viện. Có thể mất vài phút.
3. Trình duyệt mở app và báo **"Chưa đặt mật khẩu"**.
4. Tắt app (nhấn `Control + C` trong Terminal hoặc đóng cửa sổ), rồi **bấm đúp `set_password.command`** và nhập mật khẩu.
5. Bấm đúp `run.command` lần nữa và đăng nhập.

**Công cụ `uv` phải từ bản 0.13.4 trở lên** (lý do ở cuối mục 2). Với `uv` cũ, app không mở: cửa sổ Terminal báo `Required uv version …` (xem mục 13). `run.command` chỉ cài `uv` khi máy chưa có, **không tự nâng** bản đã có. Máy đã cài `uv` từ trước thì kiểm và nâng như sau:

1. Nhấn `Command + Space`, gõ `Terminal`, nhấn Enter. Không cần mở thư mục dự án.
2. Gõ `uv --version` rồi nhấn Enter. So từng số: `uv 0.13.4`, `0.13.5`, `0.14.0`… là đủ mới; `uv 0.12.23` hay `0.13.3` là cũ.
3. Bản cũ: gõ `uv self update` rồi nhấn Enter, đợi xong (cần mạng). **Làm bước này ở mạng nhà hoặc công ty, không dùng Wi-Fi công cộng**: `uv` cũ tải bản mới qua đúng kênh chứng chỉ bị lộ. Gõ lại `uv --version` để chắc đã từ 0.13.4 trở lên.
4. Đóng Terminal, bấm đúp `run.command` như thường.

- Terminal báo không tìm thấy lệnh `uv` (`command not found: uv`): ở bước 2, 3 gõ `~/.local/bin/uv` thay cho `uv` (đó là chỗ `run.command` cài `uv`).
- `uv self update` báo không tự nâng được (thường do `uv` được cài bằng `pip`): gõ `pip3 install --upgrade uv`, hoặc cài lại `uv` theo hướng dẫn ở https://docs.astral.sh/uv/getting-started/installation/. Cũng làm ở mạng nhà hoặc công ty, không dùng Wi-Fi công cộng.

## 4. Dùng hằng ngày

- **Mở app:** bấm đúp `run.bat` (Windows) hoặc `run.command` (Mac).
- **Tắt app:** đóng cửa sổ đen / Terminal. Đóng tab trình duyệt thì app chưa tắt.
- **Đổi mật khẩu hoặc quên mật khẩu:** chạy lại `set_password.bat` / `set_password.command`.
- Tải lại trang (F5) thì phải đăng nhập lại. Đây là chủ ý để bảo mật. Nút **Đăng xuất** nằm ở trang Cài đặt.
- **Menu trên cùng**: **Bài viết** (các bài đang viết), **Soạn bài** (viết một bài qua 5 bước), **Kế hoạch** (đưa kế hoạch của bạn vào, mục 14), **Theo dõi** (số liệu Google của từng bài, mục 15), **Cài đặt**, **Kết nối WordPress**.
- Chỗ nào có nhãn cam **«🧪 Bản demo»** là đang dùng dữ liệu mẫu để bạn xem trước: bấm thử thoải mái, không gửi gì đi đâu. Bản 1.0 còn ba chỗ như vậy:
  - khung «Đang viết» ở trang **Bài viết**;
  - thẻ **✍️ Văn phong** ở **Cài đặt**: muốn đổi văn phong thật thì sửa `config/content.toml` (mục 7.5);
  - hai ô **Phong cách chung cho ảnh AI**, **Chất lượng nén WebP** ở thẻ **🖼️ Ảnh** của Cài đặt: sửa không có tác dụng; chất lượng ảnh đổi ở mục `[images]` trong `config/content.toml`.

  Nhãn của trang Cài đặt hiện ở đầu trang. Danh sách thư mục ảnh và các thẻ khác của Cài đặt đã chạy thật. Mọi bước của **Soạn bài**, trang **Kế hoạch**, **📈 Theo dõi** đều chạy thật.

## 5. File cấu hình `.env`

Khóa API, mật khẩu WordPress, đường dẫn thư mục ảnh… đều nằm trong file **`.env`** ở thư mục dự án. File này được tạo tự động khi bạn đặt mật khẩu, dựa trên file mẫu `.env.example`. Mỗi dòng trong file mẫu đều có chú thích tiếng Việt.

- **Mở file:** dùng Notepad (Windows) hoặc TextEdit (Mac). Trên Mac, file bắt đầu bằng dấu chấm bị ẩn; trong Finder nhấn `Command + Shift + .` để hiện.
- **Khóa API AI (Claude, ChatGPT, Gemini)** nhập ngay trong app: **Cài đặt → 🔌 Kết nối**, dán khóa, bấm **Lưu** rồi **Kiểm tra**. App ghi vào `.env` và không bao giờ hiện lại khóa (xem mục 7.1). Bản 1.0 chỉ cần khóa Gemini (mục 7).
- **Chỉ điền mục cần dùng** (bảng ở phần «Cài trên máy mới (bản 1.0)», bước 4). **Cài đặt → 🔌 Kết nối**, khung «Các kết nối khác» cho biết mục nào đã khai báo, mục nào chưa (không hiện giá trị).
- Sửa `.env` xong thì tắt app rồi mở lại.
- **Bảo mật:**
  - Không gửi `.env` qua email hay chat, không đưa lên GitHub (dự án đã chặn sẵn).
  - File khóa JSON (service account) của Google phải để ngoài thư mục dự án và ngoài thư mục ảnh (mục 14).
- **Dùng trên hai máy:**
  - Mỗi máy cần một file `.env` riêng. Có thể chép bằng USB, chép xong xóa khỏi USB.
  - Bài đã gửi, kế hoạch và thứ hạng nằm trên WordPress / Google, nên hai máy luôn thấy cùng dữ liệu. Bài đang soạn dở thì chỉ nằm trên máy đang soạn (thư mục `data`).

## 6. Kết nối WordPress

App gửi bài sang WordPress bằng **Application Password** (mật khẩu ứng dụng): một mật khẩu riêng cho app, khác mật khẩu đăng nhập thường. Bạn có thể thu hồi nó bất cứ lúc nào mà không ảnh hưởng tài khoản.

**Tạo tài khoản riêng cho app, vai Biên tập viên**

Đừng dùng tài khoản quản trị cho app. Tài khoản **Biên tập viên** (Editor) viết được bài, tải được ảnh, nhưng không cài được plugin, không đổi được cài đặt website: lỡ lộ mật khẩu ứng dụng thì thiệt hại nhỏ hơn nhiều.

1. Đăng nhập trang quản trị WordPress (`https://ten-mien-cua-ban/wp-admin`) bằng tài khoản quản trị.
2. Vào **Người dùng → Thêm mới** (Users → Add New User):
   - **Tên người dùng**: đây chính là **tên đăng nhập** của tài khoản, ví dụ `bien-tap-seo`. Ghi lại tên này.
   - Email: phải là email chưa dùng cho tài khoản nào khác trên website.
   - Mật khẩu: đặt mật khẩu mạnh (app không dùng mật khẩu này).
   - **Vai trò**: chọn **Biên tập viên** (Editor).

   Bấm nút thêm người dùng ở cuối trang.

**Tạo mật khẩu ứng dụng trên chính tài khoản đó**

3. Đăng xuất, rồi đăng nhập lại bằng tài khoản Biên tập viên vừa tạo. Mật khẩu ứng dụng phải tạo **trên tài khoản Biên tập viên**, không phải trên tài khoản quản trị.
4. Vào **Hồ sơ** (Profile) ở menu bên trái, kéo xuống mục **Application Passwords** (Mật khẩu ứng dụng).
5. Gõ một **tên cho mật khẩu**, ví dụ `SEO App - may cong ty`, rồi bấm **Thêm Application Password mới**. Tên này chỉ để sau này bạn nhận ra mật khẩu dùng ở đâu, **không phải** tên đăng nhập.
6. WordPress hiện một dãy dạng `abcd efgh ijkl mnop qrst uvwx`. **Chép ngay**: dãy này chỉ hiện một lần.

**Khai vào app**

7. Mở file `.env`, điền:
   ```
   WORDPRESS_URL=https://ten-mien-cua-ban
   WORDPRESS_USERNAME=ten-dang-nhap-cua-tai-khoan-bien-tap-vien
   WORDPRESS_APP_PASSWORD=abcd efgh ijkl mnop qrst uvwx
   ```
   - `WORDPRESS_USERNAME` là **tên đăng nhập** của tài khoản Biên tập viên (ở bước 2, ví dụ `bien-tap-seo`), **không phải** tên bạn đặt cho mật khẩu ứng dụng ở bước 5 (ví dụ `SEO App - may cong ty`). Nhầm hai tên này thì app báo «WordPress từ chối đăng nhập (mã 401)…».
   - Quên tên đăng nhập: đăng nhập bằng tài khoản quản trị, vào **Người dùng → Tất cả người dùng** (Users → All Users), xem cột **Tên người dùng** (Username).

**Bật cho app ghi SEO vào SiteSEO**

Phần này cần cho công tắc **Ghi SEO lên website** (mục 10). Không làm thì app vẫn tạo bài nháp bình thường, bạn chép tay tiêu đề, mô tả vào hộp SiteSEO.

8. Đăng nhập bằng tài khoản quản trị, vào **Plugin → Plugin đã cài** (Plugins → Installed Plugins), xem phiên bản của **SiteSEO**: phải từ **1.4.0** trở lên. Cũ hơn thì cập nhật SiteSEO trước (bản cũ không có mục ở bước 9).
9. Trong menu **SiteSEO** bên trái, mở mục **AI Abilities** và bật công tắc ở đó.

**Kiểm tra**

10. Tắt app rồi mở lại. Vào menu **Kết nối WordPress** và bấm **Kiểm tra kết nối**. Đúng thì thấy:
    - «Kết nối thành công tới …»;
    - «Tài khoản: … — vai trò: editor». `editor` là Biên tập viên. Thấy `administrator` là app đang dùng nhầm tài khoản quản trị: làm lại bước 3–7;
    - «Viết bài: ✅», «Đăng bài: ✅» (cần cho Hẹn giờ, Đăng ngay ở mục 11), «Tải ảnh lên: ✅»;
    - «SiteSEO: ghi được». Thấy «SiteSEO: chưa bật (…)» thì làm lại bước 8–9 rồi bấm kiểm tra lần nữa; thấy «SiteSEO: chưa dò được (…)» thì đợi một lúc rồi bấm lại.

Ở trang này bạn còn có thể:
- bấm **Tải chuyên mục và thẻ** để xem danh sách đang có trên website;
- **tạo thử một bài nháp** chỉ có chữ, không có ảnh, để kiểm kết nối. Muốn thử gửi ảnh thì dùng «Gửi nháp» ở trang **Soạn bài**: ảnh ở đó đã qua bước làm sạch (bỏ số seri máy, tên chủ máy…) trước khi lên website.

App **chỉ tạo bài nháp**: khách không thấy bài cho tới khi bạn tự bấm Đăng trong WordPress. Bài thử có thể xóa trong WordPress sau khi kiểm tra.

**Lưu ý trên website**

- **Không dùng trình sửa `.htaccess` của SiteSEO Pro.** Khi lưu, trình sửa này xóa mất các dòng có dạng `<…>` (ví dụ `<IfModule …>`) trong file `.htaccess`, làm lệch cấu hình website (đã gặp khi thử thật). Cần sửa `.htaccess` thì nhờ người làm web sửa qua cPanel của hosting, và sao lưu file trước khi sửa.
- **Gỡ mật khẩu ứng dụng không còn dùng**, nhất là trên tài khoản quản trị. Mật khẩu ứng dụng có đủ quyền của tài khoản chứa nó: mật khẩu trên tài khoản quản trị mà lộ thì người khác làm được mọi việc trên website. Đăng nhập tài khoản đó, vào **Người dùng → Hồ sơ**, mục **Application Passwords**, bấm **Thu hồi** (Revoke) ở dòng không dùng nữa. Thu hồi nhầm mật khẩu app đang dùng thì app báo «từ chối đăng nhập»: tạo mật khẩu mới (bước 3–7).

**Lỗi thường gặp**

| App báo | Cách xử lý |
|---|---|
| "WordPress từ chối đăng nhập (mã 401)…" | **Kiểm tên đăng nhập trước.** `WORDPRESS_USERNAME` trong `.env` phải là tên đăng nhập của tài khoản Biên tập viên, không phải tên đặt cho mật khẩu ứng dụng (bước 7). Sai tên đăng nhập, sai mật khẩu hay website chặn, app đều báo cùng câu này, nên lỗi trông giống lỗi hosting mà thường chỉ do nhầm tên (đã gặp khi thử thật). Rồi kiểm `WORDPRESS_APP_PASSWORD` là mật khẩu ứng dụng tạo **trên chính tài khoản đó** (không phải mật khẩu đăng nhập thường, không phải mật khẩu ứng dụng của tài khoản khác). Sửa `.env` xong thì tắt app rồi mở lại. Đã đúng cả hai mà vẫn lỗi: có thể plugin bảo mật (Wordfence, iThemes…) đang tắt Application Passwords, hoặc hosting chặn header `Authorization`; nhờ người quản lý website kiểm tra. |
| "Không tìm thấy REST API" | Kiểm tra `WORDPRESS_URL`. Trong WordPress vào **Cài đặt → Đường dẫn tĩnh** (Settings → Permalinks), bấm **Lưu thay đổi** một lần. |
| "không đủ quyền" | Tài khoản của app cần vai trò Biên tập viên (bước 2). Bấm **Kiểm tra kết nối** để xem dòng «vai trò: …». |
| "Lỗi chứng chỉ bảo mật (SSL)" | Website chưa có https hợp lệ. Kiểm tra bằng cách mở website trên trình duyệt. |

## 7. Viết bài bằng AI

Trang **Soạn bài** dùng AI thật cho 3 bước đầu: **Chuẩn bị** (nghiên cứu từ khóa; đọc các bài đứng đầu Google khi bật tìm Google, bản 1.0 đang tắt, xem khung dưới), **Dàn ý**, **Viết & kiểm tra**. Ở bước **Viết & kiểm tra** bạn chọn ảnh cho bài (mục 9); bước **SEO** có AI gợi ý tiêu đề, mô tả cho Google và liên kết nội bộ (mục 10); bước **Xuất bản** gửi bài kèm ảnh lên website dạng nháp, hẹn giờ hay đăng ngay (mục 11). **Hẹn giờ**, **Đăng ngay** đã thử trên website thật; mỗi lần dùng phải bật công tắc ở Cài đặt (mục 11).

App dùng được 3 hãng AI: **Claude** (Anthropic), **ChatGPT** (OpenAI) và **Gemini** (Google). **Không có hãng mặc định**: bạn có khóa của hãng nào thì dùng hãng đó, và đổi hãng cho từng việc khi cần (xem "Đổi hãng hoặc mô hình" bên dưới). Việc nào trong `config/ai.toml` đang ghi hãng nào thì hãng đó phải có khóa.

> **Đang dùng Gemini Flash miễn phí (từ 18/11/2026).** Mọi việc AI tạm dùng mô hình `gemini-3.8-flash`, chỉ cần khóa Gemini (`GEMINI_API_KEY`). Khóa Gemini ở gói miễn phí nên có hai giới hạn:
>
> - **Không tìm Google**: bước Chuẩn bị chỉ phân tích ý định tìm kiếm, góc mới, câu hỏi từ hiểu biết chung của AI, **không đọc bài đối thủ**. Trang Soạn bài ghi một dòng «Đang tắt tìm Google: AI không đọc bài đối thủ».
> - **Có lúc báo bận** (lỗi 503, Google quá tải): đợi vài phút rồi bấm lại.
>
> Muốn bài tốt hơn thì làm một trong hai cách, rồi sửa `config/ai.toml` (mục 7.2):
>
> - **Quay lại Claude**: nhập khóa Claude ở **Cài đặt → 🔌 Kết nối**, rồi ở từng việc ghi `provider = "anthropic"`, `model = "claude-opus-5-5"` (việc `alt`: `"claude-sonnet-5-5"`), và ở mục `[tasks.research]` đổi lại `web_search = true` để bước Chuẩn bị đọc lại bài đứng đầu Google. Ghi chú đầu file `config/ai.toml` có sẵn cách làm.
> - **Bật thanh toán cho khóa Gemini** (trên trang Google AI Studio) để dùng mô hình Pro (ví dụ `gemini-3.1-pro-preview`) và bật lại tìm Google (`web_search = true` ở mục `[tasks.research]`).

### 7.1. Lấy khóa API và nhập vào app

Khóa API là một dãy chữ-số riêng của bạn, để app gọi AI thay bạn. Chỉ cần khóa của hãng bạn định dùng.

| Hãng | Lấy khóa ở | Có cần nạp tiền không |
|---|---|---|
| Claude (Anthropic) | https://console.anthropic.com → mục **API Keys** | Cần: nạp tiền (credit) vào tài khoản API. Khác với gói Claude chat. |
| ChatGPT (OpenAI) | https://platform.openai.com/api-keys | Cần: thêm thẻ hoặc nạp tiền trả trước ở trang quản lý thanh toán (Billing). Khác với gói ChatGPT Plus. |
| Gemini (Google) | https://aistudio.google.com/apikey | Thường có bậc miễn phí với hạn mức thấp; muốn dùng nhiều thì bật thanh toán. Hết hạn mức thì app báo (xem bảng lỗi). |

App tính tiền theo lượng chữ AI đọc và viết, giá do từng hãng quy định và có thể đổi. Xem giá mới nhất trên trang giá của hãng, đừng dựa vào con số cũ.

Nhập khóa ngay trong app, không cần mở file:

1. Vào **Cài đặt → 🔌 Kết nối**, ở mục **🔑 Khóa API cho AI** chọn thẻ của hãng.
2. Dán khóa vào ô, bấm **Lưu**. App ghi vào file `.env` trên máy này và không bao giờ hiện lại khóa.
3. Bấm **Kiểm tra**: app hỏi thử máy chủ của hãng xem khóa dùng được không (không tốn tiền). Báo xanh "Khóa … dùng được." là xong. Muốn gỡ khóa thì bấm **Xóa**.

Khóa nằm trong `.env` của từng máy, nên máy thứ hai cần nhập lại một lần.

### 7.2. Đổi hãng hoặc mô hình cho từng việc

Mỗi việc (nghiên cứu, dàn ý, viết bài, viết lại một phần, kiểm tra văn phong, gợi ý tiêu đề và mô tả SEO, gợi ý liên kết nội bộ) dùng một mô hình riêng, khai báo trong `config/ai.toml`. Mở bằng Notepad / TextEdit, sửa hai dòng `provider` và `model` của việc cần đổi, lưu file rồi tải lại trang (F5, sẽ phải đăng nhập lại). Không cần sửa code.

Ví dụ đổi việc viết bài sang ChatGPT:

```toml
[tasks.write]
provider = "openai"        # "anthropic" (Claude), "openai" (ChatGPT) hoặc "gemini"
model = "gpt-5.1"          # tên mô hình đúng theo tài liệu của hãng đó
effort = "high"
max_tokens = 32000
```

- Tên mô hình do hãng đặt và đổi theo thời gian. Xem danh sách mới nhất trong tài liệu của hãng, gõ sai thì app báo "Không có mô hình …".
- `effort` là mức "suy nghĩ" của AI (`low`, `medium`, `high`, `xhigh`, `max`): càng cao càng kỹ nhưng chậm và tốn tiền hơn. Claude và ChatGPT dùng đúng mức bạn ghi. Gemini chỉ có 3 mức (`low`, `medium`, `high`): `xhigh` và `max` được tính là `high`. Mô hình không có chế độ suy nghĩ thì app tự bỏ qua `effort`.
- Việc đang dùng hãng nào thì hãng đó phải có khóa. Thiếu khóa thì ngay khi mở **Soạn bài**, app báo màu vàng và khóa tạm các bước dùng AI.

**Việc viết alt cho ảnh (`[tasks.alt]`) gửi ảnh công trình cho hãng AI.** Alt là dòng chữ mô tả ảnh cho Google và người khiếm thị. Để viết alt, app gửi ảnh công trình cho hãng ghi ở `[tasks.alt]` (từ 18/11/2026 đang ghi Gemini Flash, khóa miễn phí; trước đó là Claude Sonnet). Ảnh gửi đi là bản sao đã bỏ GPS, EXIF, không kèm tên file hay đường dẫn; chữ gửi kèm chỉ gồm quy tắc viết alt (mục `[alt]` trong `config/content.toml`), từ khóa của bài và hạng mục, khu vực, trước/sau đọc từ tên thư mục (mục 8). Nhưng hãng AI vẫn thấy mọi thứ **trong** ảnh: nhà khách, số nhà, người trong ảnh. App chỉ gửi ảnh cho hãng AI khi bạn bấm **✨ AI viết alt** (hay **🔄 AI viết lại alt**) ở một ảnh đã chọn (mục 9), mỗi lần một ảnh. Vì vậy:

- Nên dùng Claude hoặc khóa **trả phí** của OpenAI / Gemini.
- Khóa Gemini **miễn phí** (đang dùng): Google có thể dùng ảnh gửi lên để cải tiến sản phẩm, và người duyệt của Google có thể xem ảnh. Chủ dự án đã chấp nhận điều này ngày 18/11/2026 (sổ rủi ro `docs/team/security.md` mục 6, dòng 2026-11-18). Ảnh có mặt người, số nhà, biển hiệu của khách thì đừng bấm **✨ AI viết alt**: tự gõ alt vào ô **Alt** (mục 9). Quay lại Claude hay bật thanh toán cho khóa Gemini thì không còn điều này.

### 7.3. Thử mù: chọn mô hình viết hay nhất

Không biết nên dùng hãng nào? Cho 2–3 mô hình viết cùng một đề, chấm điểm không biết tên, rồi mới xem bài nào của ai.

1. Vào **Cài đặt → 🤖 Mô hình AI**. Bảng phía trên cho biết mỗi việc đang dùng mô hình nào (đọc thật từ `config/ai.toml`). Các hãng chưa có khóa hiện nhãn xám "chưa có khóa" và không chọn được.
2. Ở mục **🎭 Thử mù**, nhập **Từ khóa thử** (và ghi chú nếu muốn), chọn **2 mô hình** hoặc **3 mô hình**. Với mỗi ứng viên, chọn hãng, tên mô hình và mức nghĩ (effort). Có thể thử giữa các mô hình của cùng một hãng.
3. App báo trước: *"Bấm chạy sẽ gọi AI N lần (mỗi mô hình một lần) và có tốn tiền"*. Mỗi bài thử ngắn (một mở bài và một mục), không tìm web nên tốn rất ít. Bấm **▶️ Chạy thử mù**.
4. Các bài hiện dưới tên **A / B / C** theo thứ tự ngẫu nhiên, tên mô hình bị che. Kéo thanh **Điểm** (1–10) cho từng bài.
5. Bấm **Chấm xong — hiện tên mô hình**. Bảng xếp hạng hiện ra kèm hãng và mô hình của từng bài, cùng hướng dẫn sửa `config/ai.toml` để dùng mô hình điểm cao nhất. Điểm đã chốt thì không chấm lại được; muốn thử lại, bấm **🔄 Xóa kết quả**.

Thử mù **không đọc và không ghi** `config/ai.toml` (không có mục `blind_test` trong đó): giới hạn độ dài bài thử cố định trong app. Muốn dùng kết quả, bạn tự sửa `config/ai.toml` như mục 7.2.

### 7.4. Soạn một bài

1. Vào **Soạn bài**, nhập từ khóa, bấm **Phân tích từ khóa**. Điền phần **Chất liệu thật** (kinh nghiệm, số liệu, câu hỏi khách hay hỏi): AI không tự bịa phần này.
2. Bấm **Tiếp: tạo dàn ý**, sửa / xóa / sắp xếp lại các mục, rồi bấm **Duyệt dàn ý**. AI viết toàn bài, tự rà soát theo checklist và sửa một lượt trước khi đưa bạn xem.
3. Ở bước **Viết & kiểm tra**: viết lại từng phần theo yêu cầu, sửa tay, áp dụng hoặc bỏ qua các gợi ý. Chỗ tô đỏ `[cần bổ sung: ...]` là nơi cần bạn điền số liệu thật.
4. Cũng ở bước này, mục nào có khung **📷 Chỗ cần ảnh** thì chọn ảnh, viết alt rồi duyệt (mục 9).
5. Ở bước **SEO**: chọn tiêu đề, mô tả hiện trên Google, đường dẫn của bài, liên kết nội bộ, schema hỏi đáp (mục 10).
6. Ở bước **Xuất bản**, hình thức **Nháp**, bấm **📤 Gửi nháp** để gửi bài nháp kèm ảnh lên website (mục 11). Hẹn giờ, Đăng ngay thì bật công tắc ở Cài đặt trước (mục 11).

Mỗi bước AI mất khoảng 1–4 phút. Bài đang soạn được **tự lưu** sau mỗi thay đổi (vào `data/drafts.sqlite` trên máy, không lên GitHub). Tải lại trang hay tắt app vẫn không mất bài: vào **Soạn bài**, khung **Bài đang soạn dở** ở bước 1 có nút Mở và Xóa.

### 7.5. Tùy chỉnh khác (không cần sửa code)

Mở bằng Notepad / TextEdit:
- `config/ai.toml`: hãng, mô hình, mức "suy nghĩ" (effort) và độ dài tối đa (`max_tokens`) cho từng việc.
- `config/content.toml`: cách xưng hô, giọng văn, cụm từ cấm, checklist rà soát; mục `[meta]`: đuôi thương hiệu « | Pro-Metal» gắn sau tiêu đề SEO, các cụm nên tránh trong tiêu đề, mô tả SEO.
- `config/business_profile.md`: hồ sơ doanh nghiệp AI được phép dùng. Ý nào chưa chắc, đánh dấu bằng nhãn `[CẦN XÁC NHẬN]` thì AI bỏ qua ý đó (viết hoa hay thường, có dấu hay không dấu, ngoặc vuông `[ ]` hay ngoặc tròn `( )` đều được; nhớ gõ dấu mở ngoặc). Nhãn đặt trên tiêu đề (ví dụ `## 7. … [CẦN XÁC NHẬN]`) thì AI bỏ cả mục, tới tiêu đề cùng cấp kế tiếp. Khi đã xác nhận, xóa nhãn đi. Chi tiết nằm ngay đầu file đó.

### 7.6. Lỗi thường gặp

Dấu `…` là chỗ app điền tên cụ thể (tên hãng, tên mô hình, con số).

| App báo | Cách xử lý |
|---|---|
| "Chưa có khóa Anthropic (Claude) (ANTHROPIC_API_KEY). Vào Cài đặt → 🔌 Kết nối để nhập khóa. Các bước dùng AI tạm khóa cho tới khi sửa xong.", hoặc "…OpenAI (OPENAI_API_KEY)…", "…Google Gemini (GEMINI_API_KEY)…" | Việc đó trong `config/ai.toml` đang dùng hãng chưa có khóa. Vào **Cài đặt → 🔌 Kết nối** nhập khóa, hoặc đổi hãng của việc đó (mục 7.2). |
| "Khóa ANTHROPIC_API_KEY trong file .env không đúng." (cũng có bản cho `OPENAI_API_KEY`, `GEMINI_API_KEY`) | Tạo khóa mới ở trang của hãng, nhập lại ở **Cài đặt → 🔌 Kết nối**, bấm **Kiểm tra**. |
| Ở nút Kiểm tra: "Khóa Claude (hoặc ChatGPT, Gemini) không đúng hoặc đã bị thu hồi." | Như trên: khóa sai hoặc đã bị xóa ở trang của hãng. |
| Ở nút Kiểm tra: "Khóa … không có quyền truy cập…" | Khóa đúng nhưng tài khoản chưa được cấp quyền dùng API. Mở trang của hãng (Console, OpenAI, Google AI Studio) để kiểm tra. |
| "Tài khoản Anthropic đã hết tiền (credit)." | Nạp thêm credit ở console.anthropic.com → Billing. |
| "Tài khoản OpenAI đã hết tiền (credit) hoặc hết hạn mức." | Nạp thêm tiền hoặc kiểm tra hạn mức ở trang quản lý thanh toán của OpenAI. |
| "Tài khoản Gemini đã hết tiền hoặc hết hạn mức (quota) trong ngày." | Đợi sang ngày mới, hoặc bật thanh toán ở Google AI Studio. |
| "Bài dài quá giới hạn (… token). Tăng max_tokens của việc «…» trong config/ai.toml." | Mở `config/ai.toml`, tăng `max_tokens` của việc được nêu tên (ví dụ từ 32000 lên 48000). |
| "AI trả về dữ liệu không đúng khuôn (có thể bài bị cắt vì quá giới hạn … token)…" (Claude) | Bấm thử lại; nếu vẫn lỗi, tăng `max_tokens` như trên. |
| Ở thử mù: "Bài thử dài quá giới hạn 2000 token của phần thử mù…" | Giới hạn này cố định, không sửa trong `config/ai.toml`. Chọn effort thấp hơn (`low` hoặc `medium`) cho ứng viên đó rồi chạy lại. |
| "Anthropic đang giới hạn số lần gọi. Đợi một phút rồi thử lại." (cũng có bản cho OpenAI, Gemini) | Đợi một phút rồi bấm lại. |
| "Anthropic báo lỗi … Thử lại sau ít phút." (cũng có bản cho OpenAI, Gemini), "… trả lời quá lâu. Bấm thử lại." | Máy chủ của hãng đang bận hoặc quá tải. Đợi vài phút rồi thử lại. |
| "Không có mô hình «…». Kiểm tra lại tên trong config/ai.toml." | Tên mô hình gõ sai hoặc hãng đã bỏ mô hình đó. Xem tên đúng trong tài liệu của hãng và sửa `model`. |
| "Tài khoản … không được dùng mô hình «…»." | Tài khoản chưa được cấp mô hình đó. Đổi sang mô hình khác hoặc hỏi hãng. |
| "… không nhận yêu cầu (lỗi 400…) với mô hình «…». Kiểm tra tên mô hình và các thông số…" | Kiểm tra `model`, `max_tokens`, `effort`, `web_search` của việc được nêu tên trong `config/ai.toml`. |
| "Gemini chưa phục vụ khu vực mạng bạn đang dùng (User location is not supported)…" | Tắt VPN hoặc proxy rồi thử lại, hoặc đổi việc đó sang hãng khác trong `config/ai.toml`. |
| "Không kết nối được tới … Kiểm tra mạng Internet." hoặc "Mất kết nối tới … giữa chừng…" | Kiểm tra mạng rồi bấm thử lại. |
| "Máy chủ … trả về dữ liệu lạ (có thể do mạng Wi-Fi hoặc proxy)…" | Thường do Wi-Fi bắt đăng nhập hoặc proxy công ty chen vào. Đăng nhập Wi-Fi hoặc đổi mạng rồi thử lại. |
| "AI từ chối yêu cầu này. Thử diễn đạt lại từ khóa hoặc ghi chú." | Bộ lọc an toàn của hãng chặn. Đổi cách viết từ khóa hoặc ghi chú. |
| "Thư viện của … chưa cài hoặc sai phiên bản. Đóng app, chạy lại run.bat / run.command…" | Đóng app, bấm đúp `run.bat` / `run.command` để app cài đúng thư viện. |

## 8. Đặt thư mục ảnh

App lấy ảnh công trình từ các thư mục bạn khai báo (USB, thư mục Google Drive for Desktop…) và đọc **thẻ** của mỗi ảnh từ **tên thư mục**: mã công trình, hạng mục, khu vực, trước/sau, ảnh thật hay ảnh AI. Đặt thư mục theo cách dưới đây để app đọc đúng thẻ; cách chọn ảnh cho bài ở mục 9.

**Khai báo thư mục**

1. Mở `.env`, điền dòng `IMAGE_FOLDERS`. Nhiều thư mục thì ngăn cách bằng dấu `;`, ví dụ:
   ```
   IMAGE_FOLDERS=E:/anh-cong-trinh;G:/My Drive/Anh SEO
   ```
   Trên Mac, ví dụ: `/Volumes/USB/anh-cong-trinh`.
2. Tắt app rồi mở lại. Vào **Cài đặt → 🖼️ Ảnh**: mỗi thư mục hiện tên ngắn (chỉ tên thư mục cuối, không hiện đường dẫn đầy đủ) kèm "✅ tìm thấy" hoặc "⚠️ Chưa thấy thư mục ảnh số … trên máy này (USB chưa cắm hoặc Google Drive chưa chạy?)".

- Khai báo thư mục **chứa** các thư mục công trình, đừng khai báo từng công trình: app không lấy mã công trình, hạng mục, khu vực, trước/sau từ tên của chính thư mục đã khai báo, chỉ từ tên các thư mục bên dưới nó.
- Thêm thư mục mới thì ghi vào **cuối** dòng, đừng đổi thứ tự các thư mục đã có: app nhớ ảnh theo số thứ tự thư mục trong dòng này (ảnh đã chọn trong bài đang soạn dở, dấu «ảnh AI» gắn tay ở mục 9), đổi thứ tự thì những thứ này không còn khớp đúng ảnh.
- Đừng để thư mục phần mềm (thư mục có `run.bat`) nằm trong Google Drive, OneDrive (hay thư mục nào tự đồng bộ lên mạng) hoặc trong thư mục ảnh. Trong đó có file `.env` (khóa AI, mật khẩu WordPress) và thư mục `data/` (bài đang soạn, dấu «ảnh AI» gắn tay): để vậy thì các file này lên mạng hoặc lẫn vào thư mục ảnh.

**Đặt tên thư mục công trình**

Mỗi công trình một thư mục; ảnh trước và sau khi làm để trong hai thư mục con:

```
Anh SEO/                            ← thư mục đã khai báo
├── CT012 - Cổng inox - Tân Phú/
│   ├── truoc/                      ảnh trước khi làm
│   ├── sau/                        ảnh sau khi làm
│   └── Ảnh AI/                     ảnh tạo bằng AI cho công trình này (nếu có)
└── Ảnh AI/                         ảnh tạo bằng AI dùng chung
```

- Tên thư mục công trình gồm các phần cách nhau bằng ` - ` (gạch ngang, hai bên có dấu cách), thứ tự nào cũng được:
  - mã công trình: `CT` và số, ví dụ `CT012`;
  - hạng mục: ghép từ danh sách có sẵn, ví dụ `Cổng inox`, `Cửa kéo`, `Lan can sắt`, `Mái tôn`;
  - khu vực: một quận/huyện của TP.HCM, Bình Dương hoặc Bà Rịa – Vũng Tàu, ví dụ `Tân Phú`, `Quận 7`, `Dĩ An`.
- Phần nào không có trong danh sách của app (tên khách, số điện thoại, địa chỉ, năm) thì app bỏ qua cả phần đó và không gửi đi đâu. Vì vậy hãy tách bằng ` - `: viết `CT012 - Cổng inox - Nhà anh Tuấn - Tân Phú`, đừng viết `CT012 Cổng inox nhà anh Tuấn - Tân Phú` (phần đầu có tên khách nên mất luôn mã và hạng mục).
- Thư mục trước/sau: `truoc` / `sau`, hoặc `Trước`, `Trước khi làm`, `Hiện trạng`, `Sau`, `Sau khi làm`, `Hoàn thành`… Ảnh để thẳng trong thư mục công trình thì không có thẻ trước/sau.
- Một thư mục ghi hai khu vực khác nhau (`Quận 7 - Tân Phú`) thì app để trống khu vực, không đoán.
- App hiểu cả tên không dấu (`Tan Phu`, `q7`), nhưng **nên gõ có dấu** (xem phần dưới).

**Ảnh AI**

- Để ảnh tạo bằng AI trong một thư mục con có chữ **AI**, ví dụ `Ảnh AI`, nằm **bên dưới** thư mục đã khai báo (trong thư mục công trình, hoặc ngay dưới thư mục đã khai báo như hình trên). Ảnh AI không bao giờ mang mã công trình, khu vực, trước/sau (chỉ giữ hạng mục), để bài viết không giới thiệu ảnh AI như công trình thật.
- Cũng có thể khai báo riêng thư mục ảnh AI làm một mục của `IMAGE_FOLDERS` (ví dụ `G:/My Drive/Ảnh AI`): tên thư mục đó có chữ AI hay tên công cụ tạo ảnh thì **mọi** ảnh trong đó là ảnh AI, khung chọn ảnh ghi «🤖 Mọi ảnh trong thư mục gốc này là ảnh AI».
- Các chữ làm ảnh thành ảnh AI. App tìm ở tên thư mục đã khai báo, tên **mọi** thư mục bên dưới nó và ở **tên file ảnh**, không phân biệt hoa thường:
  - chữ `AI` đứng riêng (`Ảnh AI`, `Hình AI`, `ai`, `IMG_AI_01.jpg`), và `GenAI`, `AI images`;
  - `minh họa`, `trí tuệ nhân tạo`, `phối cảnh`, `mô phỏng`, `render`, `do máy tạo`, `tạo tự động`;
  - tên công cụ tạo ảnh: Gemini, Imagen, Nano Banana, ChatGPT, GPT, DALL-E, Midjourney, Stable Diffusion, SDXL, Firefly, Copilot, Designer, Bing, Image Creator, Leonardo, Ideogram, Flux, Grok, Kling, Dreamina, Jimeng, Seedream, ComfyUI, Runway, Krea, Canva, Recraft, NightCafe, SeaArt, Hailuo, Sora. Tên file mặc định khi tải ảnh từ các công cụ này (ví dụ `Gemini_Generated_Image_….png`, `Designer (3).png`) cũng được nhận ra.
- Gõ tên công cụ theo cách viết chuẩn, liền một chữ: `Midjourney`, `Firefly`, `Copilot`, `Seedream`. App nhận được vài kiểu gõ tách (`Mid Journey`, `Co-Pilot`) nhưng không phải mọi kiểu: `Hai Luo`, `Leo nardo` thì không.

**Thư mục ảnh thật: tránh các chữ trên**

- Tên thư mục ảnh thật (kể cả thư mục khai báo trong `IMAGE_FOLDERS`) đừng có chữ `AI` đứng riêng hay tên công cụ đứng riêng (`Sora`, `Flux`, `Designer`, `Canva`, `Bing`…), ví dụ `Thuốc hàn Flux`, `Công ty Designer Home`: cả thư mục bị coi là ảnh AI và **mất thẻ** công trình.
- Gõ tên thư mục ảnh thật **có dấu**: `Nhà chị Ái`, `Nhà anh Minh Hòa` là ảnh thật; gõ không dấu `Nha chi Ai`, `Nha anh Minh Hoa` thì app đọc ra chữ `AI`, `minh họa` và coi là ảnh AI.
- Không để ảnh lấy từ mạng, ảnh tham khảo, ảnh của nơi khác trong thư mục ảnh: app không phân biệt được và coi chúng là ảnh công trình thật.

**App không ghi gì vào thư mục ảnh**

- App chỉ đọc ảnh: không đổi tên, không di chuyển, không ghi file nào vào thư mục ảnh hay Drive.
- Dấu «ảnh AI» bạn gắn bằng nút **🤖 Đây là ảnh AI** (mục 9) chỉ nhớ trên **máy đang dùng**, trong file `data/image_tags.sqlite`; máy kia không thấy. Muốn hai máy cùng thấy thì để ảnh AI vào thư mục có chữ AI trên Drive.
- Ảnh trong thư mục ảnh AI (hoặc tên file có dấu hiệu AI) luôn là ảnh AI, trong app không đổi được thành ảnh thật. Muốn đổi thì đổi tên hoặc chuyển ảnh sang thư mục khác.

**Lỗi thường gặp**

| App báo | Cách xử lý |
|---|---|
| "Không mở được file lưu thẻ ảnh (có thể chương trình khác đang giữ file, hoặc không có quyền ghi). Ảnh vẫn dùng thẻ đọc từ tên thư mục." (báo mãi, thử lại vẫn vậy) | Đóng chương trình khác đang mở file `data/image_tags.sqlite` (phần mềm xem file SQLite, phần mềm sao lưu…) rồi thử lại. Vẫn báo thì tắt app, xóa file `data/image_tags.sqlite`, mở lại app: chỉ mất các dấu «ảnh AI» gắn tay. Ảnh đã gắn dấu mà không nằm trong thư mục có chữ AI thì chọn lại sẽ là **Ảnh thật**: kiểm lại các ảnh đó. |
| "File lưu thẻ ảnh sửa tay bị hỏng nên đã được cất sang một bên (tên «…», cùng thư mục). Các dấu «ảnh AI» đã gắn tay trước đó không còn…" | App đã tự tạo file mới. Xem lại các ảnh AI không nằm trong thư mục có chữ AI, bấm lại **🤖 Đây là ảnh AI** nếu cần. |
| "Chưa lưu được dấu «ảnh AI» trên máy này: … Trong lần làm việc này app vẫn coi ảnh là ảnh AI." | Dấu chưa được lưu: lần sau chọn lại ảnh này, app coi là ảnh thật. Xử lý như dòng "Không mở được file lưu thẻ ảnh…" rồi bấm lại, hoặc chuyển ảnh vào thư mục có chữ AI. |

## 9. Chọn ảnh cho bài

Ở bước **Viết & kiểm tra** của **Soạn bài**, mục nào AI đề xuất cần ảnh (ở bước **Dàn ý** có nhãn **📷 cần ảnh**) thì có khung **📷 Chỗ cần ảnh**, kèm mô tả ảnh nên dùng. Cần khai báo thư mục ảnh trước (mục 8).

**Chọn ảnh thật**

1. Bấm **📁 Chọn ảnh từ thư mục**. Khung chọn ảnh mở ngay dưới chỗ đó: ô **Thư mục ảnh** (thư mục đã khai báo, chỉ hiện tên), ô **Thư mục con** để mở thư mục bên trong, nút **⬆ Lên một cấp**, **🔄 Quét lại**. Mỗi trang 12 ảnh nhỏ.
   - App chỉ xem thư mục khi bạn mở nó. Ổ Google Drive chậm thì app báo đang quét ở nền: đợi vài giây rồi bấm **🔄 Xem kết quả**.
   - App nhận ảnh JPG, PNG, WebP, mỗi ảnh tối đa 40 MB. Lối tắt, mục ẩn, file khác (kể cả ảnh AVIF `.avif`) bị bỏ qua (khung ghi số mục bỏ qua).
   - **Tạm chưa nhận ảnh HEIC của iPhone** (file `.heic`, `.heif`): thư viện đọc HEIC đang chờ bản vá lỗi bảo mật, nên ảnh HEIC không hiện trong khung. Hãy dùng ảnh JPEG: ảnh gửi qua Zalo đã là JPEG; muốn iPhone chụp thẳng JPEG thì vào **Cài đặt → Camera → Định dạng → Tương thích nhất**.
2. Bấm **Chọn** dưới ảnh muốn dùng. Khung hiện ảnh xem trước, tên file, thư mục, và:
   - **📷 Ảnh thật** hoặc **🤖 Ảnh AI**. Ảnh AI có dòng «Vì sao là ảnh AI: …» (tên thư mục, tên file có chữ AI hay tên công cụ tạo ảnh, hoặc ảnh đã được đánh dấu).
   - **Thẻ** đọc từ tên thư mục, ví dụ «Mã CT012 · Cổng inox · Tân Phú · Trước khi làm». Tên thư mục chưa theo quy ước (mục 8) thì ghi «Chưa có thẻ (tên thư mục chưa theo quy ước).»
   - **Vị trí GPS**: «📍 Ảnh có vị trí GPS: vị trí này lên website cùng ảnh.» hoặc «Ảnh không có vị trí GPS.» (ảnh gửi qua Zalo thường đã mất GPS).
3. Viết alt (dòng chữ mô tả ảnh cho Google và người khiếm thị): tự gõ vào ô **Alt**, hoặc bấm **✨ AI viết alt**. AI chỉ xem đúng ảnh này, và là bản sao đã bỏ GPS, thông tin máy chụp (hãng AI nào, xem mục 7.2). Chưa ưng thì bấm **🔄 AI viết lại alt** hoặc sửa tay. Ô **Chú thích dưới ảnh** không bắt buộc. Alt dài tối đa 125 ký tự (dưới ô có đếm), chú thích tối đa 200; dài hơn thì app nhắc.
4. Đọc lại alt và chú thích: đúng với ảnh, không có tên, số điện thoại, địa chỉ khách. Rồi tick **✅ Đã duyệt**. Sửa chữ thì phải tick lại. Alt có dãy số giống số điện thoại thì app nhắc.

Còn ảnh nào chưa có alt hay chưa tick **Đã duyệt** thì chưa gửi bài được (mục 11). Nút khác: **📂 Mở thư mục chứa ảnh**, **🔁 Chọn ảnh khác**, **✖ Bỏ ảnh**. Ảnh đã chọn, alt, chú thích được lưu cùng bài đang soạn dở trên máy này; mở lại bài, app kiểm lại ảnh trên máy và báo nếu ảnh đã bị xóa hay đổi tên.

Lúc bạn tick **Đã duyệt**, app nhớ «dấu vân tay» của đúng bản ảnh đang hiện (lưu trong nháp trên máy, không gửi đi đâu). Mở lại bài mà file ảnh đã bị thay bằng ảnh khác cùng tên thì ở khung ảnh app bỏ **Đã duyệt** («Ảnh này khác bản bạn đã duyệt trước đó…»), bắt xem lại ảnh, alt, chú thích rồi duyệt lại; bấm gửi thẳng ở bước Xuất bản thì app dừng, chưa gửi gì. Bài soạn dở lưu bằng bản app cũ (trước khi app có dấu vân tay này) thì các ảnh đã duyệt phải tick **Đã duyệt** lại một lần; app báo «… nháp không có «dấu vân tay» của ảnh lúc duyệt …».

**Ảnh AI**

Tạo ảnh ngay trong app đang tạm hoãn (hai nút **🎨 Tạo ảnh**, **🔄 Prompt khác** bị khóa). Cách làm:

1. Ở đầu khung chỗ cần ảnh, chọn **Ảnh AI**: app hiện **prompt** (lời mô tả để tạo ảnh). Bấm biểu tượng ở góc khung để sao chép, hoặc **✏️ Sửa prompt**.
2. Dán prompt vào Gemini (hoặc công cụ tạo ảnh khác), tải ảnh về máy.
3. Lưu ảnh vào thư mục có chữ **AI** hay **minh họa** trong tên (ví dụ `Ảnh AI`, `Ảnh minh họa`), bên dưới thư mục đã khai báo (mục 8).
4. Bấm **📁 Chọn ảnh từ thư mục**, mở thư mục đó, chọn ảnh: khung hiện **🤖 Ảnh AI**. Ảnh AI lên website với alt mở đầu «Minh họa», chú thích (nếu có) mở đầu «Ảnh minh họa (AI)», tên file `minh-hoa-ai-…`, không mang mã công trình, khu vực, trước/sau.

Chọn **Ảnh AI** ở đầu khung chỉ để hiện prompt. Ảnh có phải ảnh AI hay không là do tên thư mục, tên file, hoặc nút dưới đây.

**Nút 🤖 Đây là ảnh AI**: ảnh hiện **📷 Ảnh thật** mà thật ra do AI tạo (ví dụ lỡ để lẫn trong thư mục công trình) thì bấm nút này. Alt được thêm «Minh họa» ở đầu, chú thích (nếu có) thêm «Ảnh minh họa (AI)», và phải duyệt lại; mọi chỗ trong bài dùng cùng ảnh cũng đổi theo.

- **Trong app không đổi lại thành ảnh thật được.** Lỡ bấm nhầm thì đổi tên file ảnh (hoặc chuyển sang thư mục khác), bấm **🔄 Quét lại** rồi chọn lại.
- Dấu này chỉ nhớ trên **máy đang dùng**, trong file `data/image_tags.sqlite`. Xóa file đó, đổi thứ tự thư mục trong `IMAGE_FOLDERS`, hay dùng máy kia thì khi chọn lại, ảnh đó là **Ảnh thật**. Vì vậy cách chắc nhất vẫn là để ảnh AI trong thư mục có chữ AI.

## 10. Bước SEO: tiêu đề, mô tả, đường dẫn

Bước **4 · SEO** của **Soạn bài** chuẩn bị những gì Google thấy: dòng tiêu đề và đoạn mô tả trên trang kết quả tìm kiếm, đường dẫn của bài; kèm liên kết tới các bài đã có trên website và schema hỏi đáp. Làm sau khi bài đã viết xong ở bước **Viết & kiểm tra**. Mọi lựa chọn ở bước này được **tự lưu vào nháp** như các bước trước.

- Các nút AI (✨, 🔄 của ô tiêu đề, mô tả) cần khóa của hãng ghi ở `[tasks.meta]`, `[tasks.links]` trong `config/ai.toml` (mục 7.2). Thiếu khóa thì nút mờ, bạn vẫn tự gõ được.
- Chưa kết nối WordPress (mục 6) thì đầu bước có một dòng báo nhẹ «Chưa kết nối WordPress nên chưa có danh sách bài đã đăng…». Tiêu đề, mô tả, đường dẫn, khung chép, schema vẫn dùng được; chỉ thiếu kiểm trùng và liên kết nội bộ.

**Tiêu đề và mô tả (meta title, meta description)**

1. Bấm **✨ AI gợi ý tiêu đề và mô tả SEO** (nút này chỉ hiện khi hai ô còn trống). AI đưa vài phương án; ô **Meta title** và **Meta description** hiện phương án đầu, dưới ô ghi «Bản 1/…».
2. Cạnh mỗi ô có ba nút: **🔄** để AI viết lại **riêng ô đó** (ô kia giữ nguyên), **↶** về bản trước, **↷** tới bản sau. Tự sửa chữ trong ô cũng thành một bản mới, nên luôn quay lại được bản AI.
3. Ô Meta title **không cần gõ tên thương hiệu**: app tự gắn đuôi « | Pro-Metal» khi tiêu đề cộng đuôi không quá 60 ký tự (đổi đuôi ở mục `[meta]` của `config/content.toml`, mục 7.5).

**Nhãn Nên / Cảnh báo / Chặn**

Dưới mỗi ô có nhãn màu, số ký tự (đếm như Google thấy; tiêu đề tính cả đuôi « | Pro-Metal») và lý do:

| Nhãn | Nghĩa | Khi nào |
|---|---|---|
| **Nên** (xanh) | Dùng được. | Tiêu đề 50–60 ký tự, mô tả 120–155 ký tự. Hơi ngắn hay hơi dài một chút vẫn là Nên, kèm lời nhắc. |
| **Cảnh báo** (cam) | Vẫn dùng được, nên sửa. | Tiêu đề dưới 30 hay trên 65 ký tự, mô tả dưới 70 hay trên 160 ký tự (Google cắt bớt); giống nhiều một bài đã đăng. |
| **Chặn** (đỏ) | Không chép được, không ghi lên website. | Ô trống; có ký tự lạ không nhìn thấy (thường lẫn vào khi dán từ nơi khác: xóa ô rồi gõ lại); có thẻ HTML hay dấu `<` viết liền chữ, số (ví dụ `<2m`: viết «dưới 2m»); có `%%`, mã ký tự kiểu `&#37;`, đoạn dạng shortcode `[...]`; trùng hệt tiêu đề, mô tả hay đường dẫn của một bài đã đăng. |

**Đường dẫn (slug)**

- Ô **Đường dẫn (slug)** tự gợi ý từ từ khóa: không dấu, nối bằng gạch ngang, ví dụ `cua-cong-inox-tan-phu`. Sửa tay được, app tự bỏ dấu và nối gạch ngang. Nút **🔄** bên cạnh gợi ý lại từ từ khóa.
- Nên 3–7 từ, không quá 60 ký tự; trống hay trùng hệt đường dẫn của bài đã đăng thì **Chặn**.
- Từ khóa chính có vấn đề (trống, có ký tự lạ, có chữ website không nhận như `<2m`, dài quá 200 ký tự) thì dưới ô đường dẫn có thêm dòng **Từ khóa chính** nhãn **Chặn**, kèm câu «… Sửa từ khóa ở bước 1 · Chuẩn bị.»

**Kiểm trùng với bài đã đăng**

App lấy danh sách bài đã đăng trên website và so với tiêu đề, mô tả, đường dẫn của bài này: trùng hệt một bài thì **Chặn**, giống nhiều thì **Cảnh báo**, kèm tên bài bị trùng. Danh sách được lưu tạm trên máy (file `data/site_index.sqlite`, dùng lại tới 6 giờ). Vừa đăng bài mới trên website thì bấm **🔄 Tải lại danh sách bài** (ở phần Liên kết nội bộ). Website có quá nhiều bài thì app báo «… danh sách chưa đủ, kiểm trùng có thể sót.»

**Xem trước và «Chép sang SiteSEO»** (cột bên phải)

- **Xem trước trên Google**: tiêu đề (đã gắn đuôi), tên website › đường dẫn, mô tả, gần giống cách Google hiện.
- **Chép sang SiteSEO**: ba khung **Tiêu đề SEO** (đã gắn đuôi), **Mô tả SEO**, **Đường dẫn (slug)**. Bấm biểu tượng ở góc khung để chép. Trong trang sửa bài nháp của WordPress: tiêu đề, mô tả dán vào hộp SiteSEO. Đường dẫn thì app đã gửi kèm bài (mục 11); khung này để xem, hay chép khi muốn sửa tay. Ô đang **Chặn** thì khung ghi «…: chưa chép được.» kèm lý do.
- Muốn app tự ghi tiêu đề, mô tả thay vì chép tay: xem «Ghi SEO lên website» bên dưới.

**Liên kết nội bộ**

Cần kết nối WordPress và có bài đã đăng cùng chủ đề.

1. Bấm **✨ AI gợi ý liên kết**. App chọn bài đích trong các bài đã đăng; AI chỉ chọn **cụm từ có sẵn trong bài** để đặt link, không viết thêm chữ.
2. Bảng **Dùng / Cụm từ trong bài / Trỏ tới bài**: bỏ tick **Dùng** ở dòng không muốn.
3. Nút mờ thì dòng chữ bên dưới nói lý do: AI chưa dùng được (thiếu khóa), hay chưa có danh sách bài đã đăng. Dòng «Chưa có bài đã đăng nào cùng chủ đề để đặt liên kết.» nghĩa là website chưa có bài phù hợp.

Lúc gửi, app chèn link ở các dòng còn tick **Dùng** vào bài (mục 11). Bài có link nội bộ thì ngay trước khi gửi, app tải lại danh sách bài đã đăng để kiểm link.

**Schema Hỏi đáp (FAQ)**

Schema là đoạn mã giúp Google hiểu phần hỏi đáp của bài. Mở khung **Schema (dữ liệu có cấu trúc cho Google)**:

- Bài cần có một mục tên «Câu hỏi thường gặp» (hay «Hỏi đáp»). Mỗi câu hỏi là tiêu đề con hay dòng in đậm, kết thúc bằng dấu «?», câu trả lời nằm ngay bên dưới. Chưa đúng dạng thì app nói cách viết lại.
- Đúng dạng thì app hiện đoạn mã (chép bằng biểu tượng ở góc) và ô **Dùng schema Hỏi đáp (FAQ) này cho bài**. Ô này chỉ ghi nhớ lựa chọn trong nháp: **app chưa gửi schema lên website**.

**Ghi SEO lên website** (ở bước Xuất bản)

Ở bước **5 · Xuất bản**, phía trên nút gửi có công tắc **Ghi SEO lên website**, **mặc định tắt**. Gửi **Đăng ngay** thì bắt buộc bật (mục 11).

- **Tắt:** app chỉ tạo bài nháp; bạn chép tay từ khung «Chép sang SiteSEO».
- **Bật:** ngay sau khi tạo bài nháp, app ghi **tiêu đề SEO** (đã gắn đuôi), **mô tả SEO** và **từ khóa chính** vào hộp SiteSEO của **chính bài nháp app vừa tạo trong lần gửi đó**, rồi hỏi lại website để chắc bài vẫn là nháp. App không ghi SEO vào bài nào khác: bài đã có sẵn trên website, bài nháp tạo ở lần gửi trước, bài đã chuyển sang «Chờ duyệt» hay đã đăng đều không bị đụng tới. Schema không ghi; đường dẫn, liên kết nội bộ đi cùng bài (mục 11).
- Cần làm trước trên website: SiteSEO từ bản 1.4.0, bật **AI Abilities** (mục 6, bước 8–10: **Kiểm tra kết nối** thấy «SiteSEO: ghi được»).
- Ô nào đang **Chặn** ở bước SEO thì không ghi ô đó, các ô còn lại vẫn ghi. Bật công tắc là thấy trước: «Sẽ không ghi …: ở bước SEO đang báo «Chặn» (xem lý do ở đó).»
- Khung **Kiểm tra trước khi gửi** có dòng «✅ SEO: tiêu đề, mô tả, đường dẫn đã sẵn sàng» hoặc «⚠️ SEO: … chưa dùng được (xem bước SEO)».

Gửi xong, dưới dòng «Đã tạo bài nháp trên WordPress (mã …)» có một dòng kết quả SEO:

| App báo | Cách xử lý |
|---|---|
| «Đã ghi SEO vào hộp SiteSEO của bài nháp.» | Xong. Bấm **Mở bài nháp trong WordPress** xem hộp SiteSEO. |
| «Website chưa cho phần mềm ghi SEO (SiteSEO chưa bật Abilities)…» | Lần này chép tay từ khung «Chép sang SiteSEO». Lần sau: bật AI Abilities (mục 6, bước 8–9). |
| «Đã ghi tiêu đề, mô tả SEO vào bài nháp. Từ khóa chính chưa ghi được…» | Chép tay từ khóa chính vào hộp SiteSEO. |
| «Bài này không còn là bản nháp trên website…» | Bài vừa bị đăng hay bị xóa trước khi app ghi; app không sửa bài đã đăng. Sửa tay trong WordPress nếu cần. |
| «Ghi SEO lên website không thành công…», «Không kiểm được bài nháp trên WordPress trước khi ghi SEO…», «Ghi SEO lên website gặp lỗi không mong đợi…» | Bài nháp vẫn còn. Mở bài nháp trong WordPress xem hộp SiteSEO; thiếu chữ thì chép tay từ khung «Chép sang SiteSEO» (đừng gửi lại: gửi lại sẽ tạo thêm một bài nháp nữa). |
| «… Kiểm lại ngay sau khi ghi SEO: …» | Đã ghi, nhưng lúc hỏi lại website có trục trặc. Mở bài trong WordPress xem bài còn là nháp và hộp SiteSEO đã đúng chữ. |
| «… Không ghi …: ở bước SEO đang báo «Chặn»…» | Các ô bị Chặn không được ghi. Sửa ở bước SEO rồi chép tay vào hộp SiteSEO. |

## 11. Gửi bài lên WordPress: Nháp, Hẹn giờ, Đăng ngay

Cần kết nối WordPress trước (mục 6). Ở bước **5 · Xuất bản** của **Soạn bài**, ô **Hình thức** có ba cách gửi:

| Hình thức | Bài lên website thế nào | Nút gửi |
|---|---|---|
| **Nháp** (mặc định) | Bài nháp: khách chưa thấy cho tới khi bạn tự bấm Đăng trong trang quản trị WordPress. | **📤 Gửi nháp** |
| **Hẹn giờ** | Bài được hẹn giờ: WordPress tự đăng đúng ngày giờ bạn chọn, không cần mở app lúc đó. | **📅 Gửi và hẹn giờ …** |
| **Đăng ngay** | Bài hiện công khai ngay khi bấm. | **🚀 Gửi và đăng công khai ngay** |

**Hẹn giờ và Đăng ngay mặc định tắt; mỗi lần dùng phải bật.** Khi tắt, chọn hai ô này thì chỉ thấy câu giải thích, không có nút gửi: gửi **Nháp**, rồi hẹn giờ hay đăng bài trong trang quản trị WordPress.

Hai cách này đã thử trên website thật (từ 12/11 tới 20/11/2026):
- tài khoản Biên tập viên hẹn giờ, đăng được;
- website tự đăng đúng giờ, không cần ai mở trang;
- ghi SEO cùng lúc không làm kẹt bước hẹn giờ.

Lá Chắn cho dùng với bài thật từ 03/12/2026, sau khi bạn làm phần «Trước khi dùng thật» ngay dưới đây. Muốn bật thì:

1. Vào **Cài đặt → 📅 Hẹn giờ, đăng**.
2. Tick **Tôi hiểu: bài sẽ được hẹn giờ/đăng công khai thật trên website**, rồi bật **Bật Hẹn giờ và Đăng ngay**.
3. Công tắc **chỉ giữ trong tab trình duyệt đó, trong lần mở app đó**: tải lại trang (F5), tắt app, lần mở app sau đều tự tắt; bỏ tick «Tôi hiểu…» cũng tắt luôn. Công tắc không lưu vào file nào, nên mỗi lần muốn dùng phải bật lại.
4. **Mỗi tab trình duyệt có công tắc riêng**: bật ở tab này không bật tab khác (tab mới mở luôn tắt), và tắt ở tab khác **không** tắt tab này. Xong việc thì tắt ở chính tab đã bật, hoặc tải lại trang tab đó.

Công tắc bị tắt (ở Cài đặt của cùng tab, hay tải lại trang) thì bước Xuất bản chỉ còn gửi Nháp; một lần bấm gửi Hẹn giờ / Đăng ngay lỡ lọt sau lúc tắt cũng không gửi gì, app báo «Chưa gửi gì lên website: Hẹn giờ và Đăng ngay đang tắt…».

**Trước khi dùng thật** (làm một lần, trước bài hẹn giờ hay đăng ngay đầu tiên)

- **Đặt tên hiển thị cho tài khoản của app.**
  - Trang quản trị WordPress → **Người dùng → Tất cả người dùng** (Users → All Users) → tài khoản Biên tập viên của app.
  - Đặt **Biệt danh** (Nickname) và **Tên hiển thị công khai** (Display name publicly as), ví dụ «Pro-Metal».
  - Đặt mật khẩu **đăng nhập** của tài khoản này thật dài, ngẫu nhiên. App không dùng mật khẩu này, chỉ dùng mật khẩu ứng dụng.

  Lý do: bài công khai hiện tên tác giả. Chưa đặt tên hiển thị thì đó là tên đăng nhập của tài khoản; người lạ biết tên đăng nhập thì dễ dò mật khẩu hơn.
- **Đọc kỹ dòng «Hình thức»** ở màn hình xác nhận (hẹn giờ ngày nào, giờ nào) trước khi tick. Mở lại một bài nháp thì:
  - ô ngày, giờ hẹn quay về mặc định (ngày mai, giờ ở `default_time`, hay ngày giờ của dòng kế hoạch);
  - công tắc «Ghi SEO lên website» quay về tắt.

  Chỉnh lại nếu cần. Trong buổi thử, một bài suýt được hẹn đăng ngay trong ngày vì lý do này.
- Công tắc chỉ giữ trong tab đó, trong lần mở app đó (bước 3, 4 ở trên).
- **Bài thật đầu tiên mở từ dòng kế hoạch:** gửi xong, mở Google Sheet xem dòng đó đã ghi đúng trạng thái («Đã hẹn giờ» hay «Đã đăng») và Mã bài WordPress chưa (mục 14). Phần này chưa thử với Sheet thật. Sai thì báo Chỉ Huy; đừng sửa tay Sheet lúc app đang ghi.

**Gửi dạng Nháp**

1. Xem khung **Kiểm tra trước khi gửi**, trong đó có dòng «Chỗ cần ảnh đã có ảnh, alt đã duyệt: …». Ảnh nào chưa có alt hay chưa duyệt thì app báo tên mục và khóa nút gửi. Chỗ cần ảnh để trống thì bài gửi đi không có ảnh ở chỗ đó.
2. Chuyên mục: bấm **🔄 Tải chuyên mục từ website** rồi chọn ở ô **Chuyên mục**. Không chọn thì bài vào chuyên mục mặc định của website.
3. Bài có từ 2 ảnh: chọn ảnh ở ô **Ảnh đại diện** (mặc định là ảnh đầu tiên). Bài một ảnh thì ảnh đó là ảnh đại diện.
4. Nếu có khung vàng **«Có đoạn dạng shortcode»**: app liệt kê các đoạn dạng `[...]` trong tiêu đề, nội dung, alt, chú thích. Lúc gửi, app làm cho chúng không chạy; nhưng nếu sau đó bạn sửa và lưu bài trong trang quản trị WordPress thì WordPress sẽ chạy chúng. **Nên xóa** các đoạn đó rồi mới gửi (ở bước **Viết & kiểm tra**: nội dung bấm **✏️ Sửa** ở từng mục, alt và chú thích sửa ở khung ảnh). Đoạn nằm ở **tiêu đề bài** hay **tiêu đề mục** thì chưa sửa được ở bước này: gửi nháp xong, mở bài trong WordPress và xóa đoạn đó **trước khi** bấm Lưu hay Đăng. (Cách khác: sửa tiêu đề ở bước **Dàn ý** rồi duyệt lại để AI viết lại toàn bài; cách này mất phần đã sửa tay và phải chọn lại ảnh.)
5. Khung **Xem lại link, địa chỉ trong bài**: bảng mọi link và mọi địa chỉ web còn dạng chữ trong bài, cột «Dấu hiệu lạ» đứng đầu. Dòng nào bị **Chặn** thì nút gửi khóa.
6. Muốn app ghi luôn tiêu đề, mô tả SEO, từ khóa chính vào hộp SiteSEO của bài nháp: bật công tắc **Ghi SEO lên website** (mặc định tắt, xem mục 10).
7. Ngay trên nút, app nhắc ảnh xem được công khai (xem «Cần biết khi gửi» bên dưới). Bấm **📤 Gửi nháp**, rồi **đợi app báo kết quả** (xem «App nhớ việc đã gửi» bên dưới).

Gửi xong, app báo «Đã tạo bài nháp trên WordPress (mã …)», có nút **Mở bài nháp trong WordPress** và danh sách ảnh đã lên thư viện Media (tên file, địa chỉ ảnh). Bật **Ghi SEO lên website** thì có thêm một dòng kết quả SEO (bảng ở mục 10). Nút gửi khóa lại; muốn tạo thêm một bài nháp nữa từ bài này thì tick **Tạo thêm một bài nháp mới** (ảnh sẽ tải lên lần nữa).

**Hẹn giờ, Đăng ngay (khi công tắc đã bật)**

Làm như Nháp, thêm các phần sau:

- **Hẹn giờ:** ô **Ngày đăng** điền sẵn ngày mai; ô **Giờ đăng** điền sẵn giờ ghi ở dòng `default_time` của mục `[plan]` trong `config/content.toml` (đang là `"08:00"`; thiếu hay viết sai dạng như `"2 giờ chiều"`, `"25:00"` thì app dùng 08:00). Bài mở từ dòng kế hoạch có ngày, giờ đăng thì lấy theo dòng đó. Sửa được trước khi gửi. Dưới hai ô ghi «Hẹn đăng: …» kèm thứ, ngày, giờ Việt Nam. Giờ đã qua, chưa tới 10 phút nữa, hay xa hơn một năm thì không gửi được. Không bật «Ghi SEO lên website» thì app nhắc chép tiêu đề, mô tả vào SiteSEO trước giờ đăng. Bật mà tiêu đề hay mô tả SEO đang trống hoặc báo «Chặn» ở bước SEO thì app cảnh báo «Hẹn giờ mà … sẽ không ghi lên website…» (vẫn gửi được; sửa ở bước SEO, hoặc điền hộp SiteSEO trước giờ đăng).
- **Đăng ngay:** màn hình ghi «Hiện công khai ngay khi bấm». Phải bật **Ghi SEO lên website**; không bật thì có dòng Chặn «Đăng ngay mà SEO chưa ghi lên website…» và nút gửi khóa. Bật rồi mà **tiêu đề hay mô tả SEO đang trống hoặc báo «Chặn»** ở bước SEO thì cũng có dòng Chặn «Đăng ngay mà … sẽ không ghi lên website (đang trống hoặc báo «Chặn» ở bước SEO)…» và nút gửi khóa: sửa ở bước SEO trước (hoặc gửi Nháp / Hẹn giờ). Chỉ từ khóa chính có vấn đề thì không chặn.
- App hỏi website quyền đăng bài và múi giờ (nút **🔄 Kiểm tra lại quyền đăng bài, múi giờ website** để hỏi lại). Tài khoản không có quyền đăng bài thì không gửi được; tài khoản Biên tập viên ở mục 6 có quyền này. Múi giờ của website khác giờ Việt Nam thì app cảnh báo; bài vẫn lên đúng giờ đã chọn.
- **Màn hình xác nhận «Xem lại trước khi gửi»:** hình thức và giờ hẹn, tiêu đề bài, đường dẫn sẽ có, chuyên mục, tiêu đề SEO, mô tả SEO, từ khóa chính, SEO có ghi lên website không; kèm bảng mọi link, địa chỉ, ảnh (có GPS hay không), đoạn dạng shortcode. Đọc lại rồi tick **Tôi đã đọc lại toàn bài và danh sách trên** thì nút gửi mới bấm được.
- **Sửa gì sau khi tick thì phải tick lại.** Đổi chữ bài, ảnh, alt, giờ hẹn, chuyên mục hay công tắc «Ghi SEO lên website» thì app tự bỏ tick, báo «Bài đã thay đổi sau lần bạn tick «Tôi đã đọc lại…» nên app đã bỏ tick: xem lại rồi tick lại.»
- Thứ tự app làm: tải ảnh và tạo bài nháp, đặt ảnh đại diện, ghi SEO (nếu bật), rồi **cuối cùng** mới hẹn giờ hay đăng.

**Ảnh đại diện hay SEO chưa lên kịp**

- **Đăng ngay chỉ đăng khi đủ:** ảnh đại diện (bài có ảnh) và SEO (khi bật «Ghi SEO lên website») đã lên website. Thiếu phần nào thì app **không đăng**, bài vẫn là nháp, báo «Chưa đăng bài: … chưa lên website lúc gửi nên bài vẫn là nháp (mã …). Sửa phần đó trong trang quản trị WordPress, xem lại bài rồi bấm «Đăng» ở đó.» (chỗ «…» là phần còn thiếu).
- **Hẹn giờ thì vẫn hẹn khi phần thiếu chưa hề được ghi lên website**, kèm cảnh báo «Bài đã hẹn giờ nhưng … chưa lên website lúc gửi. Sửa phần đó trong trang quản trị WordPress trước giờ đăng, hoặc chuyển bài về nháp nếu chưa kịp.» Ví dụ: SiteSEO chưa cho ghi SEO, SiteSEO báo lỗi khi ghi SEO qua AI Abilities (cách website đang dùng), hay website báo lỗi ngay lúc app hỏi lại bài trước khi đặt ảnh đại diện. Lý do: bài hẹn giờ chưa công khai nên còn thời gian sửa (ít nhất 10 phút, thường là tới hôm sau). Còn lệnh đặt ảnh đại diện, hay lệnh ghi SEO bằng đường dự phòng (khi website chưa bật AI Abilities), **bị lỗi giữa chừng** (website báo lỗi máy chủ, mất mạng, hay trả lời lạ đúng lúc đang ghi) thì lệnh đó có thể đã ghi một phần, app không biết chắc bài nháp trên website đã đổi chưa nên **không hẹn giờ**: bài vẫn là nháp, báo «… Chưa hẹn giờ, chưa đăng: bài vẫn là nháp…» (xem «Bài bị sửa ngoài app» bên dưới).

**Kết quả hẹn giờ, đăng**

- Xong: «Đã hẹn giờ đăng bài: …» hoặc «Đã đăng bài công khai trên website.», kèm địa chỉ bài.
- **Bài bị sửa ngoài app:** ngay trước khi hẹn giờ, đăng, app hỏi lại website giờ sửa bài cuối cùng. Bài nháp đã bị sửa sau lần app ghi cuối (trong trang quản trị, do plugin hay người khác), hoặc app không biết chắc (ví dụ một lệnh ghi ảnh đại diện hay SEO vừa lỗi giữa chừng, xem trên), thì app **không hẹn giờ, không đăng**, bài vẫn là nháp, báo «Bài nháp trên website đã bị sửa sau lần phần mềm ghi cuối (…), hoặc phần mềm không biết chắc bài có bị sửa không. Chưa hẹn giờ, chưa đăng: bài vẫn là nháp. Mở trang quản trị WordPress xem lại bài rồi hẹn giờ hay đăng ở đó.» Cách làm tiếp, chọn một: (a) mở bài trong trang quản trị, xem lại rồi tự hẹn giờ hay bấm Đăng ở đó; (b) gửi lại từ app: tick ô gửi lại (sẽ tạo **thêm một bài mới**), rồi xóa bài nháp cũ trong trang quản trị để khỏi trùng.
- App hay website từ chối rõ ràng vì lý do khác (bài không còn là nháp, giờ không hợp lệ, đồng hồ máy lệch…): bài vẫn là nháp, câu báo nói lý do.
- **Chọn Hẹn giờ mà website đăng ngay:** app báo «KHẨN: website báo bài (mã …) đã ĐĂNG CÔNG KHAI NGAY…». Làm đúng như câu báo: chưa muốn đăng thì chuyển bài về **Bản nháp** trong trang quản trị, rồi báo Chỉ Huy.
- **Không rõ kết quả** (mất mạng hay website chậm đúng lúc hẹn giờ, đăng): app báo «Không biết chắc lệnh … đã chạy trên website chưa… Bài (mã …) có thể đã …» và **khóa gửi lại**. Mở lại bài sau đó vẫn thấy «Lần gửi trước (bài mã …) chưa biết chắc đã hẹn giờ/đăng hay chưa…»; phải kiểm trên trang quản trị rồi tick **Tôi đã kiểm tra trang quản trị, vẫn muốn gửi** mới gửi được. App không bao giờ tự gửi lại. Bài mở từ dòng kế hoạch thì lúc này app không ghi gì vào dòng đó, báo «Chưa ghi trạng thái vào dòng kế hoạch …»: kiểm xong thì tự sửa ô «Trạng thái» trên Google Sheet.

**Kiểm bài trên trang quản trị WordPress** (khi app báo không rõ kết quả hay khẩn)

1. Câu báo có **mã bài**. Dưới câu báo thường có dòng «Sửa bài trong trang quản trị: …»: chép địa chỉ đó dán vào trình duyệt để mở đúng bài. Hoặc vào **Bài viết → Tất cả bài viết** (Posts → All Posts), tìm theo tiêu đề.
2. Xem trạng thái bài: còn là **bản nháp** (Draft), đã **lên lịch** (Scheduled, kèm giờ đăng), hay đã **xuất bản** (Published).
3. Bài đã đúng như ý (đã hẹn giờ, đã đăng) thì **đừng gửi lại**: gửi lại sẽ tạo thêm một bài nữa. Bài vẫn là nháp thì tự hẹn giờ hay bấm Đăng trong trang quản trị; hoặc xóa bài đó rồi mới tick «Tôi đã kiểm tra trang quản trị, vẫn muốn gửi» để gửi lại từ app.

**Cần biết khi gửi**

- **Nháp không bao giờ tự đăng.** Khách chưa thấy bài nháp cho tới khi bạn tự bấm Đăng trong WordPress. Hẹn giờ, Đăng ngay chỉ có khi công tắc ở Cài đặt đang bật và bạn đã tick xác nhận. App không sửa bài có sẵn trên website: chỉ hẹn giờ, đăng đúng bài nháp vừa tạo trong lần bấm đó.
- **Ảnh xem được công khai qua đường dẫn trực tiếp ngay khi tải lên, kể cả khi bài còn là nháp**: ai có đường dẫn ảnh là mở được ảnh và đọc được vị trí GPS còn trong ảnh. App gắn ảnh vào bài nháp, nên ảnh không hiện trong danh sách Media công khai của website cho tới khi bài được đăng (gắn không được thì app báo sau khi gửi). App **không tự xóa** ảnh đã tải lên, kể cả khi bạn xóa bài nháp; muốn gỡ ảnh thì xóa trong **Media → Thư viện** của trang quản trị. Xóa chỉ gỡ ảnh khỏi website: ai đã tải ảnh về vẫn còn bản sao.
- Ảnh được nén WebP, cạnh dài tối đa 1600 px (cỡ và chất lượng đổi được ở mục `[images]` trong `config/content.toml`), giữ vị trí GPS. Tên file do app đặt từ thẻ (thiếu thẻ thì từ alt), không dấu, ví dụ `cong-inox-tan-phu-ct012.webp`; không lấy tên file, tên thư mục trên máy (có thể có tên khách).
- Bài gửi đi gồm: tiêu đề, các mục (tiêu đề mục, đoạn văn, giữ chữ đậm, danh sách), link nội bộ còn tick **Dùng** ở bước SEO, đường dẫn (slug), chuyên mục đã chọn, ảnh kèm alt, chú thích, ảnh đại diện. Thẻ (tag) và schema hỏi đáp chưa gửi. Tiêu đề, mô tả SEO và từ khóa chính chỉ lên website khi bạn bật **Ghi SEO lên website** (mục 10); không bật thì chép tay vào hộp SiteSEO.
- Bài có link nội bộ thì ngay trước khi gửi, app tải lại danh sách bài đã đăng để kiểm link. Tải không được thì app báo «Chưa tải được danh sách bài đã đăng để kiểm link nội bộ…» và chưa gửi gì: thử lại, hoặc bỏ tick «Dùng» các link nội bộ ở bước SEO.

**Khi có lỗi**

- Lỗi trước khi gửi (ảnh vừa đổi hay bị thay bằng ảnh khác cùng tên, ổ đĩa chậm, ảnh hỏng, chưa ghi được trạng thái gửi vào nháp…): app ghi «Chưa gửi gì lên website» kèm lý do. Sửa rồi bấm lại.
- Bài thay đổi đúng lúc bạn bấm (khác với màn hình bạn vừa xem): app báo «Bài vừa thay đổi sau khi bạn xem lại … Chưa gửi gì lên website…». Xem lại màn hình (Hẹn giờ, Đăng ngay: tick lại) rồi bấm lại.
- Lỗi giữa chừng: bài nháp và ảnh có thể **đã lên website**. App liệt kê ảnh đã lên thư viện Media và **không tự gửi lại**. Trước khi gửi lại, mở trang quản trị WordPress, kiểm tra **Bài viết → Nháp** và **Media → Thư viện**, xóa bài nháp, ảnh thừa nếu có. Khi app không chắc bài nháp đã có hay chưa, nút gửi khóa tới khi bạn tick **Tôi đã kiểm tra trang quản trị, vẫn muốn gửi**.

**App nhớ việc đã gửi**

App ghi «đang gửi» vào bài nháp trên máy ngay trước khi gửi, và ghi «đã gửi» kèm mã bài nháp khi website trả lời. Vì vậy tải lại trang (F5), đóng tab, mở bài khác rồi mở lại, hay hôm sau mở lại bài, app vẫn nhớ và không cho gửi trùng khi bạn chưa xác nhận:

- **Bài đã gửi:** app ghi «Bài này đã gửi lên WordPress (bài nháp mã …, lúc …).», hay «Bài này đã gửi và hẹn giờ đăng … (bài mã …).», «Bài này đã gửi và đăng công khai (bài mã …, lúc …).»; Đăng ngay bị giữ lại thì «… nhưng chưa hẹn giờ/đăng: hẹn giờ, đăng bài nháp đó trong trang quản trị WordPress.». Có nút **Mở bài nháp trong WordPress**. Nút gửi khóa tới khi bạn tick ô gửi lại; ô này nói đúng việc sẽ làm theo hình thức đang chọn: **Tạo thêm một bài nháp mới** (Nháp), **Tạo thêm một bài mới và hẹn giờ đăng bài mới đó** (Hẹn giờ), **Tạo thêm một bài mới và đăng công khai ngay bài mới đó** (Đăng ngay). Đổi hình thức thì ô bị bỏ tick, phải tick lại. Gửi lại luôn tải ảnh lên lần nữa.
- **Lần gửi trước chưa có kết quả** (tải lại trang, đóng tab hay mất mạng đúng lúc đang gửi, hoặc đang gửi ở cửa sổ khác): app nhắc «… **bài nháp có thể đã có trên website**», khóa nút tới khi bạn tick **Tôi đã kiểm tra trang quản trị, vẫn muốn gửi**. Kiểm **Bài viết → Nháp** và **Media → Thư viện** trước khi tick; đang gửi ở tab khác thì đợi tab đó xong rồi hãy xem.
- **Lỡ bấm nút khác, bấm đúp, hay sang trang khác rồi quay lại lúc đang gửi:** app không gửi thêm. Lần gửi chưa xong thì trang hiện ô «⏳ Lần gửi nháp vừa bấm vẫn đang chạy, đợi gửi xong rồi mới hiện kết quả…»; xong thì hiện kết quả (có thể kèm dòng «Lần gửi này bị ngắt giữa chừng…»). Nút gửi vẫn khóa, phải tick xác nhận mới gửi tiếp được. Website chậm quá 60 giây thì app báo «Lần gửi nháp trước vẫn đang chạy (website chậm?)…»: đợi thêm rồi bấm lại hoặc tải lại trang.
- **Cùng một bài mở ở hai tab (hay hai cửa sổ), bấm 📤 Gửi nháp ở cả hai:** chỉ ra **một** bài nháp. Tab bấm sau không gửi gì, báo «Chưa gửi gì lên website: trạng thái gửi của bài này vừa thay đổi (thường do bài vừa được gửi, hoặc đang gửi, ở một tab khác của app)…», và nút gửi khóa theo lời nhắc phía trên nút.
- **Đã tick xác nhận rồi gửi, mà lần gửi đó hỏng trước khi tạo được bài** (ví dụ mất mạng lúc tải ảnh): bài giữ nguyên khóa như trước lúc gửi (vẫn «chưa có kết quả», hay vẫn «đã gửi» bài cũ). Muốn gửi tiếp thì kiểm trang quản trị rồi tick lại.
- **File nháp bị cất sang một bên** (app báo «File nháp cũ bị hỏng nên đã được cất sang một bên…»; file cũ nằm trong thư mục `data`, tên dạng `drafts.hong-…sqlite`): dấu «đã gửi» của các bài gửi trước lúc đó nằm trong file cũ, app không đọc lại được. Chừng nào file đó còn trong thư mục `data`, trang **Bài viết** (cột «Đã gửi WordPress») luôn nhắc điều này, và ở bước **Xuất bản** mọi bài chưa có dấu «đã gửi» phải tick **Tôi đã xem trên WordPress: bài này chưa có trên website** mới gửi được. Trước khi tick, mở trang quản trị WordPress (**Bài viết**) xem bài đã có chưa. Đối chiếu xong mọi bài, muốn tắt lời nhắc thì tự dời file đó ra khỏi thư mục `data` (có nhiều file như vậy thì dời **cả** các file đó; hay xóa nếu không cần giữ): app không tự xóa.

**Lần gửi thật đầu tiên**

Thử **một bài, một ảnh, một tab**, chọn ảnh app báo «📍 Ảnh có vị trí GPS» **chụp ở nơi đã công khai** (xưởng, cửa hàng); đừng dùng ảnh nhà khách cho lần thử. Gửi xong, tải ảnh đó từ website về máy để kiểm GPS:

1. Trong danh sách ảnh đã lên thư viện Media, chép địa chỉ ảnh (dòng bắt đầu bằng `https://`), dán vào trình duyệt, chuột phải vào ảnh → **Save image as** để lưu về máy.
2. Trên Windows: chuột phải file vừa lưu → **Properties** → thẻ **Details**, kéo xuống phần **GPS**. Có **Latitude**, **Longitude** là ảnh còn GPS; không có phần đó thì báo Chỉ Huy. Trên Mac chưa thử cách kiểm này.
3. Kiểm xong thì xóa ngay bài nháp và ảnh thử trong trang quản trị (**Bài viết → Nháp**, **Media → Thư viện**).

## 12. Cập nhật phiên bản mới

- Với GitHub Desktop: mở dự án, bấm **Fetch origin**, rồi bấm **Pull origin** nếu có.
- Sau đó chạy `run.bat` / `run.command` như bình thường. Thư viện mới (nếu có) sẽ được cài tự động.
- Riêng công cụ `uv` **không** tự nâng. Bản mới của phần mềm đòi `uv` mới hơn thì cửa sổ báo `Required uv version …`: nâng `uv` như cuối mục 2 (Windows) hoặc cuối mục 3 (Mac).
- File `.env` của bạn không bị ghi đè.

## 13. Xử lý sự cố

| Hiện tượng | Cách xử lý |
|---|---|
| "Không cài được uv" | Kiểm tra mạng rồi chạy lại. Nếu vẫn lỗi, cài uv thủ công theo hướng dẫn ở https://docs.astral.sh/uv/getting-started/installation/ |
| Cửa sổ đen / Terminal báo `error: Required uv version … does not match the running version …`, rồi "Cài thư viện bị lỗi", app không mở | Công cụ `uv` trên máy cũ hơn bản phần mềm cần (từ 0.13.4, vì lỗi bảo mật chứng chỉ). Nâng `uv` theo cuối mục 2 (Windows) hoặc cuối mục 3 (Mac), rồi bấm đúp `run.bat` / `run.command` lại. Phần cuối câu báo (gợi ý cách sửa, bằng tiếng Anh) có thể khác nhau tùy bản `uv`; chỉ cần câu bắt đầu bằng `Required uv version`. `set_password.bat` / `set_password.command` cũng báo câu này khi `uv` cũ: nâng `uv` như trên. |
| "Cài thư viện bị lỗi" (không có dòng `Required uv version` phía trên) | Chụp màn hình cửa sổ và gửi người hỗ trợ. |
| Trình duyệt không tự mở | Tự mở trình duyệt và vào địa chỉ in trong cửa sổ đen (thường là `http://localhost:8501`). |
| Lỡ mở app hai lần | Lần thứ hai sẽ dùng cổng khác (8502…). Nên đóng bớt một cửa sổ. |
| Thẻ khóa AI báo «Khóa … đang được đặt trong biến môi trường của máy (được ưu tiên hơn file .env)…» | Máy có một biến môi trường (`GEMINI_API_KEY`, `ANTHROPIC_API_KEY` hay `OPENAI_API_KEY`) đặt ngoài file `.env`. App dùng biến này, khóa nhập trong app không có hiệu lực. Đúng là khóa đang dùng thì để nguyên. Muốn đổi khóa: bấm phím Windows, gõ `environment variables` (Windows tiếng Việt: «biến môi trường»), mở **Edit environment variables for your account**, chọn dòng tên khóa đó → **Delete** → **OK**. Đóng cửa sổ đen, bấm đúp `run.bat` lại, rồi nhập khóa mới trong app. |
| App báo "Múi giờ APP_TIMEZONE không hợp lệ" | Sửa dòng `APP_TIMEZONE` trong `.env` thành `Asia/Ho_Chi_Minh`. |

## 14. Kế hoạch và Google Sheets

Kế hoạch bài viết (từ khóa, ngày đăng dự kiến, trạng thái từng bài) nằm trên một **Google Sheet**, để hai máy luôn thấy giống nhau. Phần mềm đọc, ghi Sheet bằng một **tài khoản dịch vụ** (service account) của Google: một «tài khoản máy» chỉ làm việc được với Sheet bạn chia sẻ cho nó (và thuộc tính Search Console bạn thêm nó vào, mục 15), không vào được Gmail hay Drive của bạn.

**Tạo tài khoản dịch vụ (làm một lần)**

1. Vào https://console.cloud.google.com, tạo một **project riêng** cho phần mềm (ví dụ `seo-app`), đừng dùng chung project với việc khác.
2. Trong project đó, bật **Google Sheets API** (APIs & Services → Library, tìm «Google Sheets API» → Enable). Phần kế hoạch chỉ cần API này; phần theo dõi Google (mục 15) bật thêm Google Search Console API trong cùng project.
3. Vào **IAM & Admin → Service Accounts → Create service account**, đặt tên (ví dụ `seo-app-ke-hoach`). Ở bước cấp vai trò (role): **để trống, không chọn vai trò nào**. Tài khoản chỉ cần quyền trên đúng Sheet bạn chia sẻ ở bước sau.
4. Mở tài khoản vừa tạo → thẻ **Keys** → **Add key → Create new key → JSON**. Trình duyệt tải về một file `.json`: đây là **file khóa**, giữ như mật khẩu.

**Cất file khóa**

- Để file **ngoài thư mục phần mềm** và **ngoài thư mục ảnh**: app từ chối file nằm trong hai chỗ này. Cũng đừng để trong thư mục đồng bộ lên mây (Google Drive, OneDrive, Dropbox, iCloud): app sẽ cảnh báo. Ví dụ một thư mục `bi-mat` riêng trên ổ máy.
- Không gửi file qua email, Zalo. Máy thứ hai thì chép bằng USB, chép xong xóa khỏi USB.
- Mac: chỉ để mình bạn đọc được file. Mở Terminal, gõ `chmod 600 ` (có dấu cách ở cuối), kéo file khóa vào cửa sổ, nhấn Enter. Người khác trên máy đọc được file thì app cảnh báo.

**Khai báo trong app**

1. Mở `.env`, điền đường dẫn **đầy đủ** của file khóa vào dòng `GOOGLE_SERVICE_ACCOUNT_FILE` (ví dụ `C:/Users/ten-ban/bi-mat/khoa-google.json`). Dòng này chỉ sửa tay trong `.env`, app không ghi. Tắt app rồi mở lại.
2. Vào **Cài đặt → 📗 Google**. Khung **🔑 Tài khoản dịch vụ Google (file khóa)** hiện «✅ Đã khai báo», tên file và **email của tài khoản dịch vụ** (đuôi `.iam.gserviceaccount.com`). Thấy «⚠️ Đã khai báo nhưng chưa dùng được» thì đọc câu báo đỏ bên dưới (file nằm sai chỗ, không phải file khóa…).
3. Tạo (hoặc mở) Google Sheet kế hoạch, bấm **Chia sẻ** (Share), dán **email của tài khoản dịch vụ**, chọn quyền **Người chỉnh sửa** (Editor), rồi chia sẻ. **Chỉ chia sẻ đúng Sheet này** cho email đó, và **không** bật «Bất kỳ ai có đường liên kết» (Anyone with the link).
4. Chép link Sheet ở thanh địa chỉ trình duyệt, dán vào ô **Link Google Sheet kế hoạch**, bấm **Lưu**. App chỉ lấy mã Sheet trong link (ghi vào dòng `GOOGLE_SHEET_ID` của `.env`), không mở link. Muốn bỏ thì bấm **Bỏ Sheet** (Sheet trên Google vẫn còn).
5. Ở khung **🔎 Kiểm tra và chuẩn bị**, bấm **Kiểm tra kết nối**: thấy «Kết nối được Google Sheet «…». Trang tính «KeHoach»: …» là được.
6. Lần đầu (trang tính «KeHoach» chưa có): bấm **Chuẩn bị trang tính**. App tạo trang tính «KeHoach», ghi dòng tiêu đề cột, cố định dòng tiêu đề, định dạng cột ngày và danh sách chọn; không xóa, không dời cột có sẵn. Sheet cũ thiếu cột thì có thêm nút **Thêm cột còn thiếu**.

**Trang Kế hoạch**

- **Danh sách bài theo kế hoạch**: đọc từ trang tính «KeHoach». App giữ một bản lưu trên máy và dùng lại trong 5 phút; nút **🔄 Tải lại** đọc lại ngay từ Google. Không đọc được Google thì app hiện bản lưu kèm câu báo (dòng trên bảng ghi «bản lưu trên máy»).
- **📥 Cung cấp kế hoạch**: ba thẻ **Tải file** (CSV, TSV, TXT, MD; tối đa 1 MB), **Dán nội dung**, **Google Sheets** (link một Sheet khác đã chia sẻ cho tài khoản dịch vụ, có trang tính «KeHoach»). Bấm **🧠 Đọc kế hoạch và đề xuất cập nhật**. Bảng có cột «Từ khóa chính» thì app tự đọc; chữ tự do thì AI đọc (bấm **🤖 Gửi AI đọc**; gọi AI một lần, có tốn tiền). App hiện **Đề xuất thay đổi**: tick dòng muốn dùng rồi bấm **✅ Áp dụng thay đổi (…)** thì mới ghi lên Sheet. Từ khóa đưa sang từ trang **📈 Theo dõi** (mục 15) cũng thành đề xuất ở đây, nguồn «Search Console».
- **✍️ Viết bài**: chọn một dòng ở ô **Chọn bài để viết** rồi bấm. App mở **Soạn bài** điền sẵn từ khóa và các ô của dòng đó (số điện thoại, email trong ghi chú được che). Gửi bài xong, app ghi vào dòng: «Đã gửi nháp» (hay «Đã hẹn giờ», «Đã đăng»), Mã bài WordPress. Ghi Sheet lỗi (mất mạng) thì bài **không** bị gửi lại lên website; việc ghi còn nợ hiện ở trang này, có nút **Thử ghi lại**.
- **🌐 Cập nhật trạng thái từ website** (cần kết nối WordPress, mục 6): app hỏi website trạng thái các bài có «Mã bài WordPress», rồi hiện khung **🌐 Thay đổi trạng thái từ website**: bảng thay đổi, mỗi dòng một ô tick (không tick sẵn). Tick dòng muốn ghi (hay bấm **Chọn tất cả**), rồi bấm **✍️ Ghi … thay đổi vào Google Sheet**. App chỉ đổi ô Trạng thái, Ngày đăng thực tế, Cập nhật lúc của dòng đó, không đụng bài trên website. Lần kiểm đã quá 5 phút thì phải bấm kiểm lại mới ghi được. Cột «Trên website» ghi «Lỡ lịch» khi bài hẹn giờ đã quá giờ 15 phút mà chưa lên (thường do lịch chạy của WordPress chạy trễ): mở trang quản trị WordPress kiểm tra.

**Giữ an toàn**

- **Lộ file khóa** (gửi nhầm, mất máy, mất USB): vào Google Cloud → **IAM & Admin → Service Accounts** → tài khoản đó → **Keys**, **xóa khóa** cũ. Tạo khóa mới (bước 4 ở trên), sửa `GOOGLE_SERVICE_ACCOUNT_FILE` trên **cả hai máy**.
- Thỉnh thoảng mở nút **Chia sẻ** của Sheet xem: chỉ có bạn, người cùng làm và email tài khoản dịch vụ; không có «Bất kỳ ai có đường liên kết».
- Tải Sheet về máy (CSV, Excel) rồi mở bằng Excel: ô bắt đầu bằng `=`, `+`, `-`, `@` có thể bị Excel hiểu là công thức. Excel hỏi bật nội dung, cập nhật liên kết hay chạy macro thì chọn **không**.
- Hẹn giờ đăng: WordPress chỉ đăng bài hẹn giờ khi lịch chạy của nó chạy (thường lúc có người vào website), nên có thể trễ vài phút. Trong buổi thử 20/11/2026, website tự đăng đúng giờ, không cần ai mở trang. Đặt múi giờ của WordPress (**Cài đặt → Tổng quan → Múi giờ**) là «Hồ Chí Minh».

| App báo | Cách xử lý |
|---|---|
| "Tài khoản dịch vụ chưa có quyền mở Google Sheet này (mã 403)…" | Chia sẻ Sheet cho email tài khoản dịch vụ, quyền **Người chỉnh sửa** (bước 3); kiểm đã bật Google Sheets API (bước 2 phần tạo tài khoản). |
| "Không tìm thấy Google Sheet (mã 404)…" | Link sai hoặc Sheet đã bị xóa: dán lại link ở **Cài đặt → 📗 Google**. |
| "File khóa Google đang nằm trong thư mục phần mềm…" hoặc "…trong thư mục ảnh…" | Chuyển file ra ngoài, sửa `GOOGLE_SERVICE_ACCOUNT_FILE`, tắt app rồi mở lại. |
| "Đường dẫn file khóa Google phải là đường dẫn đầy đủ…" | Ghi đủ từ ổ đĩa (Windows `C:/…`, Mac `/Users/…`). |
| "File không phải khóa tài khoản dịch vụ Google…" | Tải khóa JSON của tài khoản dịch vụ (bước 4), không dùng file JSON khác. |
| "Google đang giới hạn số lần gọi (mã 429)…" | Đợi một phút rồi thử lại. |
| "Chưa kết nối Google Sheets nên chưa có kế hoạch để so và ghi…" | Làm phần «Khai báo trong app» ở trên. |

## 15. Theo dõi trên Google (Search Console)

Trang **📈 Theo dõi** (menu trên cùng, giữa Kế hoạch và Cài đặt) cho xem mỗi bài được Google hiển thị bao nhiêu lần, được bấm bao nhiêu lần, đứng vị trí trung bình nào và khách tìm bằng từ khóa gì. Số liệu lấy từ **Google Search Console**. Phần mềm **chỉ đọc** số liệu, không sửa gì trên Search Console, và dùng lại tài khoản dịch vụ, file khóa ở mục 14 (không cần khóa mới).

> **Đã so với Search Console ngày 18/11/2026: khớp từng bài** (17 bài, trang và 5 từ khóa, không lệch số nào). Lá Chắn cho dùng số trên trang này để quyết định việc.

**Trước khi bắt đầu**

- Đã có tài khoản dịch vụ và file khóa: làm xong phần «Tạo tài khoản dịch vụ», «Cất file khóa» và bước 1–2 của «Khai báo trong app» ở mục 14. Phần theo dõi không cần Google Sheet.
- Đăng nhập https://search.google.com/search-console bằng tài khoản Google là **chủ sở hữu** website trong Search Console (thường là tài khoản đã xác minh website). Chỉ chủ sở hữu mới thêm được người dùng ở bước 3.
- Search Console gọi website đã khai báo là **thuộc tính** (bản tiếng Việt có chỗ ghi «tài sản», tiếng Anh *property*).
- Bước 1–3 (phía Google) làm **một lần**, dùng cho cả hai máy. Bước 4–5 (trong app) làm trên **từng máy**, vì thuộc tính lưu trong file `.env` của máy đó.

**Bước 1. Bật Google Search Console API**

1. Vào https://console.cloud.google.com, chọn **đúng project** có tài khoản dịch vụ ở mục 14 (project đang dùng cho Google Sheets). Không tạo project mới.
2. **APIs & Services → Library**, tìm «Google Search Console API» → **Enable**.
3. Không cấp thêm vai trò (role) nào cho tài khoản dịch vụ trong project. Quyền xem số liệu cấp ở bước 3, ngay trong Search Console.

**Bước 2. Chép email của tài khoản dịch vụ**

Trong app: **Cài đặt → 📗 Google**, khung **🔑 Tài khoản dịch vụ Google (file khóa)**, chép email trong ô dưới dòng «Email của tài khoản dịch vụ…» (đuôi `.iam.gserviceaccount.com`). Đây cũng là email bạn chia sẻ Sheet. Dòng chú thích ghi «quyền Người chỉnh sửa» là nói về Sheet; ở Search Console chỉ cấp quyền **Hạn chế** (bước 3).

**Bước 3. Thêm email vào Search Console với quyền «Hạn chế»**

1. Ở ô chọn thuộc tính (góc trên bên trái Search Console), chọn thuộc tính của **website chính**. Có nhiều thuộc tính thì xem «Chọn thuộc tính nào» ngay dưới đây. Chỉ thêm email vào đúng thuộc tính của website này, không thêm vào thuộc tính của website khác của bạn: ai có file khóa cũng đọc được số liệu của mọi thuộc tính có email này.
2. Bấm **Cài đặt** (Settings) → **Người dùng và quyền** (Users and permissions) → **Thêm người dùng** (Add user).
3. Dán email tài khoản dịch vụ, chọn quyền **Hạn chế** (Restricted), bấm **Thêm** (Add).
   - **Không** chọn **Toàn quyền** (Full), **không** thêm làm chủ sở hữu (Owner). Phần mềm chỉ đọc danh sách thuộc tính và báo cáo Hiệu suất (lượt hiển thị, lượt bấm, vị trí, từ khóa). Theo trang trợ giúp của Google, quyền «Hạn chế» xem được báo cáo này, còn cài đặt của Search Console thì chỉ xem, không sửa được. Buổi thử 18/11/2026 xác nhận quyền «Hạn chế» là đủ.
   - Search Console không nhận email này, hoặc báo chỉ thêm được làm chủ sở hữu: dừng lại và báo Chỉ Huy, đừng thử cách khác.
4. Lỡ chọn quyền cao hơn: bấm biểu tượng trình đơn cạnh email → **Thay đổi quyền** → chọn **Hạn chế**.

**Chọn thuộc tính nào**

| Loại thuộc tính | Nhận ra trong Search Console | App lưu thành | Dùng với app |
|---|---|---|---|
| Tiền tố URL (URL prefix) | Tên bắt đầu bằng `https://`, ví dụ `https://ten-mien-cua-ban/` | `https://ten-mien-cua-ban/` | **Nên chọn** nếu có: tài khoản dịch vụ chỉ thấy đúng website. Tên miền phải giống hệt `WORDPRESS_URL` (có hay không có `www.` cũng phải giống), không có đường con (`https://ten-mien-cua-ban/blog/` bị từ chối) |
| Tên miền (Domain) | Chỉ có tên miền, ví dụ `ten-mien-cua-ban` | `sc-domain:ten-mien-cua-ban` | Dùng khi không có loại trên. Loại này gồm mọi địa chỉ của tên miền: `www.`, `http://`, tên miền con (thường có cả bản thử staging); app chỉ lấy số liệu của đúng địa chỉ trong `WORDPRESS_URL` |

- **Không dùng thuộc tính của bản thử website** (staging, địa chỉ thường có chữ `staging`): không thêm email vào thuộc tính đó. Chọn nhầm thì app từ chối, không lấy số.
- App không nhận thuộc tính `http://…` (website chạy `https://`), cũng không nhận thuộc tính tiền tố có đường con.

**Bước 4. Chọn thuộc tính trong app** (trên từng máy)

1. **Cài đặt → 📗 Google**, kéo xuống khung **📈 Search Console**, bấm **🔎 Tìm thuộc tính** (mất vài giây).
2. Bảng **Thuộc tính · Quyền · Dùng cho website** liệt kê các thuộc tính tài khoản dịch vụ thấy được. Chỉ dòng «✔ dùng được» mới chọn được. Dòng «✘ không phải website trong WORDPRESS_URL» (ví dụ staging), «✘ không đúng dạng (http://, đường con…)», «✘ chưa xác minh» thì không.
   - Có câu «Phần mềm chỉ cần quyền «Hạn chế»: nên hạ quyền…»: hạ quyền như bước 3 ý 4, rồi bấm **🔎 Tìm thuộc tính** lại.
   - Câu «Tài khoản dịch vụ chưa thấy thuộc tính nào…»: kiểm lại bước 3, đợi vài phút rồi bấm lại.
3. Ô **Thuộc tính dùng cho trang Theo dõi**: chọn thuộc tính (có cả hai loại thì chọn loại tiền tố), bấm **Lưu thuộc tính đã chọn**. Thấy «Đã lưu thuộc tính Search Console vào file .env.» là xong; không cần tắt app.
   - Thuộc tính **chỉ chọn qua nút «Tìm thuộc tính»**: app chỉ lưu thuộc tính vừa tìm thấy và dùng được, rồi tự ghi dòng `GSC_SITE_URL` trong `.env`. Đừng tự gõ dòng này.
   - Khung báo «Thuộc tính Search Console đang được đặt trong biến môi trường GSC_SITE_URL của máy…»: máy đang có một biến môi trường tên `GSC_SITE_URL`. Biến này được ưu tiên hơn file `.env`, **kể cả khi để trống**, nên thuộc tính vừa lưu không có hiệu lực. Nhờ người hỗ trợ gỡ biến đó khỏi máy, rồi tắt và mở lại phần mềm.

**Bước 5. Kiểm tra kết nối**

Bấm **✅ Kiểm tra** (cùng khung). Thấy «Tài khoản dịch vụ thấy thuộc tính này, quyền «Hạn chế».» và «Có số liệu đã chốt tới hết ngày … (ngày theo giờ Google).» là được.

- Thuộc tính tên miền có thêm một câu về phần lượt hiển thị nằm ngoài website (`www.`, staging…). App không tính phần đó.
  - Số phần trăm trong câu đó đếm 28 ngày tính tới hôm nay theo giờ Google, kể cả những ngày còn số tạm. Bảng Trang của Search Console thì bạn so tới ngày đã chốt, nên tự cộng từ bảng đó sẽ ra số hơi khác. Không phải lỗi: câu này chỉ để báo khi gần hết lượt hiển thị nằm ngoài website.
- Câu «Gần hết lượt hiển thị nằm ngoài địa chỉ trong WORDPRESS_URL…»: Google đang ghi số liệu cho một địa chỉ khác, thường là khác nhau ở `www.`. Kiểm lại `WORDPRESS_URL` (mục 6).

**Lấy số liệu**

- Trang **📈 Theo dõi** → nút **🔄 Lấy số liệu mới**.
  - Lần đầu lấy 16 tháng số liệu, **khoảng một phút**, hỏi Google **khoảng 18 lần**. Search Console API không tính tiền, Google chỉ giới hạn số lần hỏi.
  - Các lần sau chỉ lấy mấy ngày mới, nhanh hơn.
- **Mở trang không hỏi Google**: trang đọc bản lưu tạm trong máy. Chỉ nút **🔄 Lấy số liệu mới** gọi Google; ở Cài đặt chỉ có **🔎 Tìm thuộc tính** và **✅ Kiểm tra** gọi Google.
- Google cập nhật số liệu khoảng **một lần mỗi ngày**.
  - Bấm lại **trong 10 phút** sau lần lấy thì app báo «Vừa lấy số liệu lúc …; Google cập nhật khoảng một lần mỗi ngày nên chưa có gì mới…», không hỏi Google.
  - Trang hiện «Có thể đã có số liệu mới.» khi lần lấy cuối đã quá 24 giờ, hay ngày «Số liệu tới hết ngày …» đã cách hôm nay hơn 3 ngày.
- Hai tab cùng bấm: tab sau báo «Đang lấy số liệu Search Console ở tab khác…». Chờ tab kia xong.
- Khung vàng «Đã lưu số liệu tới hết ngày …; phần còn lại chưa lấy được, bấm lại để lấy tiếp.»: phần đã lấy được vẫn giữ. Bấm lại sau; câu báo có mã 429 thì đợi 15 phút.

**Đọc số**

- **Ngày theo giờ Google.** Mọi ngày trên trang là ngày của Search Console, tính theo giờ Thái Bình Dương của Mỹ, chậm hơn giờ Việt Nam 14–15 tiếng. Dưới nút có dòng «Số liệu tới hết ngày … (ngày theo giờ Google) · lấy lúc …»; giờ «lấy lúc» là giờ máy.
- **Trễ 2–3 ngày, chỉ tính số đã chốt.**
  - Google cần khoảng 2–3 ngày mới chốt xong số liệu của một ngày. Ngày chưa chốt là **số tạm**: Google còn đang cộng, số có thể còn đổi.
  - App **không hiện, không tính** số tạm. Câu «… ngày gần nhất còn là số tạm, chưa tính.» cho biết có mấy ngày như vậy.
  - Lần bấm sau, ngày nào Google đã chốt thì app tự lấy lại.
- **Khoảng và kỳ so sánh.**
  - Ô **Khoảng**: **7 ngày**, **28 ngày** (mặc định), **3 tháng**, cả ba kết thúc ở ngày «Số liệu tới hết ngày …». Hoặc **Tùy chọn**: hai ô ngày, chỉ trong phần số liệu đã lưu.
  - Ô **So với**: **Kỳ trước** (cùng số ngày, liền ngay trước) hay **Cùng kỳ năm trước** (lùi 52 tuần, giữ đúng thứ trong tuần; cần có số liệu đủ xa).
  - Ô **Chỉ bài trong kế hoạch** dùng được khi máy đã có kế hoạch: mở trang Kế hoạch một lần.
- **Bốn ô đầu trang.**
  - **Lượt click**.
  - **Lượt hiển thị**: số lần bài hiện trong kết quả tìm kiếm.
  - **CTR**: click chia cho lượt hiển thị.
  - **Vị trí trung bình**: số nhỏ là đứng cao, vị trí 1–10 là trang đầu.

  Dòng nhỏ xanh, đỏ bên dưới là chênh so với kỳ so sánh. Chênh CTR tính bằng **điểm** phần trăm: 4,0% lên 4,5% là «+0,5 điểm». Chênh CTR, vị trí là hiệu của hai số **đã làm tròn như trên màn hình**, để bạn tự trừ cũng ra đúng số đó: kỳ trước 4,8%, kỳ này 4,2% thì ghi «-0,6 điểm». Thấy «**ít dữ liệu**» nghĩa là một trong hai kỳ dưới 30 lượt hiển thị, nên app chưa so CTR, vị trí.
- **Tổng của app có thể cao hơn biểu đồ Search Console.**
  - App cộng theo từng trang, còn biểu đồ Search Console tính theo cả website. Ví dụ một lần tìm mà hai bài của bạn cùng hiện thì Search Console tính 1 lượt hiển thị, app tính 2.
  - Muốn so với Search Console thì so **từng bài** ở thẻ **Trang** của báo cáo Hiệu suất. Đặt khoảng ngày tùy chỉnh trùng khoảng của app; đừng dùng «28 ngày qua», vì ngày mới nhất của Search Console có thể là số sơ bộ.
- **Bảng bài, trang.**
  - Mỗi dòng là một bài hay trang đã đăng trên website, xếp theo click nhiều nhất.
  - Cột **Mã KH** là mã dòng kế hoạch. Bài nối với dòng kế hoạch qua ô «Mã bài WordPress» ở trang Kế hoạch.
  - Các cột «±» là chênh so với kỳ so sánh, ví dụ «+12 (+30%)», «lên 1,5 bậc», «giữ nguyên».
  - Địa chỉ có số liệu mà không phải bài, trang đã đăng (trang chủ, chuyên mục, thẻ, địa chỉ cũ trước khi đổi đường dẫn, trang tìm kiếm) nằm ở mục «Trang khác trên website…» cuối trang.
  - Câu «… dòng số liệu nằm ngoài địa chỉ website nên không tính.» là số liệu của `www.`, `http://`, staging. Bình thường.
  - «Chưa có danh sách bài đã đăng trên máy…»: kết nối WordPress (mục 6) rồi bấm lấy lại.
  - «… dòng kế hoạch «Đã đăng» chưa nối được với bài…»: kiểm ô «Mã bài WordPress» của dòng đó ở trang Kế hoạch.
- **Nhãn** (cột **Nhãn**, ô **Lọc theo nhãn**, dòng «Cần chú ý: …» trên bảng). App tự đặt theo ngưỡng cố định, so kỳ đang xem với kỳ so sánh. Chọn bài ở **Chi tiết một bài, trang** để xem lý do (có số) và gợi ý.

| Nhãn | Khi nào |
|---|---|
| 🔻 Tụt hạng | Cả hai kỳ có từ 30 lượt hiển thị, và vị trí trung bình kém đi từ 3 bậc trở lên, hay rơi khỏi trang đầu (vị trí 1–10) |
| 📉 Mất click | Kỳ trước có từ 10 click, kỳ này còn một nửa trở xuống |
| 👻 Chưa có lượt hiển thị | 0 lượt hiển thị trong kỳ đang xem và kỳ so sánh; với bài: đã đăng từ 14 ngày trở lên, hay chưa rõ ngày đăng. Có thể Google chưa lập chỉ mục bài. Kiểm bằng tay trong Search Console: ô **Kiểm tra URL** ở trên cùng, dán địa chỉ bài; chưa có thì bấm **Yêu cầu lập chỉ mục**. App không tự kiểm |
| 👀 Nhiều hiển thị, ít click | Từ 200 lượt hiển thị, vị trí trung bình trong trang đầu mà CTR dưới 1%: tiêu đề, mô tả SEO có thể chưa hấp dẫn. Sửa trong SiteSEO trên website (app không sửa bài đã đăng) |
| 🎯 Từ khóa chính chưa có | Bài có dòng kế hoạch, từ 100 lượt hiển thị, mà không từ khóa nào Google ghi trùng từ khóa chính của dòng kế hoạch. Chỉ xét khi có bảng từ khóa của kỳ đang xem (khoảng 28 ngày) |
| 🌱 Mới đăng | Bài đăng chưa tới 14 ngày, tính tới ngày cuối khoảng. Chờ thêm: Google cần vài ngày tới vài tuần |
| 🔺 Lên hạng | Ngược với «Tụt hạng»: tốt lên từ 3 bậc, hay vào trang đầu |

«Cần chú ý» chỉ đếm 5 nhãn đầu; «Mới đăng», «Lên hạng» chỉ để biết.

- **Chi tiết một bài, trang.** Chọn bài ở ô **Bài, trang**. Phần này hiện nhãn kèm lý do và gợi ý, rồi biểu đồ click, vị trí theo từng tuần (mỗi tuần 7 ngày, kết thúc ở ngày cuối khoảng; khoảng ngắn hơn một tuần thì không vẽ).
- **Từ khóa** (bảng «Từ khóa trên Google (…)»):
  - Mỗi lần bấm **🔄 Lấy số liệu mới**, app lấy từ khóa của **28 ngày gần nhất** và kỳ trước liền kề. Chọn khoảng khác thì bảng báo chưa có từ khóa cho khoảng đó.
  - **Google ẩn từ khóa hiếm** và từ khóa có thông tin cá nhân, nên cộng các dòng từ khóa luôn **ít hơn** tổng của bài. Không phải lỗi.
  - Cách gõ có dấu, không dấu, viết hoa của cùng một từ khóa gộp thành một dòng («gộp … cách gõ»). Bật **Xem từng cách gõ của từ khóa đã gộp** để xem riêng từng cách.
  - Cột «Ghi chú»: «từ khóa chính» là trùng từ khóa chính của dòng kế hoạch; «từ khóa mới» là có ở kỳ này, không có ở kỳ trước.
  - Bảng hiện 50 dòng đầu theo click; muốn xem tiếp thì bấm nút **Xem thêm … từ khóa**.
  - Từ khóa chỉ hiện ở trang này. Nó chỉ lên Google Sheets khi bạn tự chọn, bấm **➕ Đưa vào kế hoạch** rồi **Áp dụng** ở trang Kế hoạch (ngay dưới đây). Khi đó nó thành một dòng kế hoạch như mọi dòng khác; viết bài từ dòng đó thì từ khóa vào lời dặn cho AI như mọi từ khóa kế hoạch.
- **Đưa từ khóa vào kế hoạch** (ô chọn và nút **➕ Đưa vào kế hoạch** dưới bảng từ khóa của một bài):
  1. Ô **Chọn từ khóa đưa vào kế hoạch (tối đa 10)**: chọn từ khóa bạn muốn viết bài, **tối đa 10** mỗi lần.
     - Ô chỉ có từ khóa «sạch»: chữ tiếng Việt hoặc a–z, số, khoảng trắng, dấu «-», tối đa **80 ký tự**, không có số điện thoại (dạng bắt đầu bằng 0 hay 84), email, địa chỉ web.
     - Từ khóa khác vẫn xem được trong bảng nhưng không chọn được. Dòng «… từ khóa không có trong ô chọn…» chỉ báo số lượng.
     - Lý do lọc chặt: từ khóa là chữ người lạ gõ trên Google; câu dài, có dấu câu là chỗ dễ giấu «lệnh» cho AI khi viết bài.
  2. Bấm **➕ Đưa vào kế hoạch**. App mở trang **Kế hoạch**: mỗi từ khóa thành một đề xuất «Thêm» trong khung **Đề xuất thay đổi** (Mã bài mới, nguồn «Search Console», trạng thái «Chưa viết»).
     - App lọc lại lần nữa; từ khóa trùng nhau trong một lần đưa chỉ lấy một.
     - Dòng trùng kế hoạch hay trùng bài đã đăng có cảnh báo ⚠️ và không tick sẵn.
     - Cảnh báo trùng bài đã đăng chỉ so từ khóa với **đường dẫn, tiêu đề** bài, không so chủ đề. Từ khóa gần cùng ý với một bài cũ (chỉ chung vài từ) vẫn không có ⚠️, nên tự xem bài cũ cùng chủ đề trước khi viết bài mới.
     - Cột «Nguồn» là cột cuối của bảng đề xuất, thường nằm ngoài khung: cuộn ngang nếu không thấy.
     - Đề xuất đang chờ (từ file, chữ dán, AI) mà chưa áp dụng sẽ được thay bằng bộ đề xuất mới này.
  3. Tick dòng muốn giữ, bấm **✅ Áp dụng thay đổi (…)**: lúc này app mới ghi dòng mới lên Google Sheet. Bấm **Hủy** thì không ghi gì.

  Bước này không gọi AI. Cần Google Sheet kế hoạch đã nối (mục 14).

**Bản lưu tạm trên máy**

- Số liệu đã lấy được lưu tạm trong máy (thư mục `data` của phần mềm), để mở trang không phải hỏi Google. Mỗi máy có một bản riêng. Số liệu gốc nằm trên Google, nên hai máy bấm lấy là thấy như nhau.
- Đổi thuộc tính (bước 4) hay `WORDPRESS_URL` thì bản lưu tạm cũ tự bỏ; lần bấm sau lấy lại 16 tháng.
- **Xóa bản lưu tạm** chỉ khi app báo file lưu tạm bị lỗi hay không mở được, nhiều lần liền.
  - Cách xóa: trang **📈 Theo dõi** → khung **🧹 Bản lưu tạm số liệu trên máy** (cuối trang, hay ngay dưới câu báo lỗi) → **Xóa bản lưu tạm** → **Xóa**.
  - Lần bấm **🔄 Lấy số liệu mới** sau đó lấy lại 16 tháng (khoảng một phút).
  - Tab khác đang lấy số liệu thì app không xóa, báo «Đang lấy số liệu Search Console ở tab khác…».

**Khi app báo lỗi**

| App báo | Cách xử lý |
|---|---|
| "Chưa chọn thuộc tính Search Console. Vào Cài đặt → 📗 Google → Search Console…" | Làm bước 4. |
| "Chưa bật Google Search Console API trong Google Cloud (mã 403)…" | Làm bước 1, đúng project của tài khoản dịch vụ. |
| "Tài khoản dịch vụ chưa có quyền xem thuộc tính này (mã 403)…" | Kiểm lại bước 1 và bước 3: đúng thuộc tính, đúng email, quyền «Hạn chế». **Đừng nâng lên «Toàn quyền» hay chủ sở hữu** để thử: theo Google, «Hạn chế» là đủ. Làm đúng mà vẫn báo thì báo Chỉ Huy. |
| "Thuộc tính Search Console đã chọn không phải của website trong WORDPRESS_URL (ví dụ thuộc tính staging)…" | Chọn lại thuộc tính của website chính (bước 4). |
| "Thuộc tính Search Console chưa khai báo hoặc sai dạng…" | Chọn lại thuộc tính ở bước 4; hai dạng app nhận ở bảng «Chọn thuộc tính nào». |
| "Search Console đang giới hạn số lần lấy số liệu (mã 429)…" | Đợi 15 phút rồi bấm lại. |
| "Đã gửi đủ 20 lệnh tới Search Console cho lần bấm này…" | Bấm lại sau để lấy tiếp; phần đã lấy được vẫn giữ. |
| "Search Console báo số tạm ở đoạn ngày cũ…" | Để sau một ngày rồi bấm lại. |
| "Chưa đọc được kế hoạch nên chưa đưa từ khóa Google vào được…" | Kiểm kết nối Google Sheets (mục 14), rồi chọn lại từ khóa ở trang 📈 Theo dõi. |
| "Không mở được file lưu tạm số liệu Search Console…" lặp lại | Tắt chương trình khác có thể đang mở thư mục `data` (phần mềm sao lưu, diệt virus đang quét), rồi thử lại. Vẫn báo thì xóa bản lưu tạm (phần trên). |

**Giữ an toàn**

- Thỉnh thoảng mở **Người dùng và quyền** của thuộc tính: email tài khoản dịch vụ vẫn ở quyền «Hạn chế», không có ai lạ.
- **Lộ file khóa:** đổi khóa như phần «Giữ an toàn» của mục 14. Đổi khóa không đổi email của tài khoản dịch vụ, nên không phải thêm lại vào Search Console.
- **Không muốn phần mềm đọc số liệu nữa:** **Người dùng và quyền** → biểu tượng trình đơn cạnh email → **Xoá quyền truy cập**.

---

## Dành cho người phát triển

Cần có [uv](https://docs.astral.sh/uv/) từ bản 0.13.4 (`required-version` trong `pyproject.toml`; bản cũ hơn bị từ chối ở lệnh dự án như `uv sync`, `uv run`, nâng bằng `uv self update`). `required-version` không áp dụng cho `uvx`: kiểm `uv --version` trước khi dùng `uvx` (quy tắc ở `docs/team/security.md` mục 5).

```bash
uv sync                            # cài thư viện
uv run pytest                      # kiểm thử (không gọi API thật)
uv run ruff check .                # kiểm tra code
uv run ruff format .               # định dạng code
uv run streamlit run app/main.py   # chạy app
uv run python scripts/hash_password.py --print   # tạo mã băm mật khẩu, chỉ in ra
```

Cấu trúc thư mục:

```
app/          giao diện Streamlit: main.py (đăng nhập, menu), views/ (từng trang),
              assets/ (logo, style.css); dữ liệu mẫu demo nằm ở seo_app/demo.py
seo_app/      phần logic: config.py (đọc .env), auth.py (mật khẩu), text.py (xử lý chữ),
              wordpress/ (client REST API)
scripts/      script tiện ích (hash_password.py)
tests/        kiểm thử pytest
.streamlit/   cấu hình Streamlit (chỉ mở ở localhost, không thu thập số liệu)
.claude/      hook cài thư viện cho phiên Claude Code trên cloud; agents/ (hồ sơ đội agent)
docs/team/    quy tắc, chính sách bảo mật, phiếu giao việc, báo cáo của đội agent
AGENTS.md     điểm bắt đầu cho mọi AI làm tiếp dự án
```
