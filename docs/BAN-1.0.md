# Bản 1.0 (03/12/2026)

Bản 1.0 là bản **làm tay từng bước**: bạn đi qua 5 bước của **Soạn bài**, xem và duyệt từng phần rồi mới gửi lên website. Mọi phần trong bản này đã qua kiểm thử (Soi Lỗi) và kiểm định bảo mật (Lá Chắn) trước khi vào bản chính.

- **Cách cài, cách chạy:** thư mục phần mềm và `run.bat` (Mac: `run.command`), tải và cập nhật bằng GitHub Desktop. Không có bộ cài `.exe`.
- **Cài trên máy mới:** làm theo phần «Cài trên máy mới (bản 1.0)» ở đầu [README](../README.md).
- **Chế độ tự động** để dành cho bản 1.1 (xem «Chưa có» bên dưới).

## Có gì

| Phần | Làm được | README |
|---|---|---|
| Đăng nhập | Mật khẩu riêng của app; file `.env` chỉ lưu mã băm, không lưu mật khẩu. | mục 2, 4 |
| Viết bài bằng AI | 5 bước: Chuẩn bị, Dàn ý, Viết & kiểm tra, SEO, Xuất bản. Viết lại từng phần và quay lại bản trước; AI kiểm tra văn phong, tô câu có vấn đề. | mục 7 |
| Ảnh | Chọn ảnh từ thư mục (USB, Google Drive for Desktop). App nén WebP, đặt tên không dấu, giữ vị trí GPS. Alt do AI gợi ý hay bạn tự gõ. Ảnh AI: app đưa sẵn prompt để bạn tạo ảnh ở công cụ khác. | mục 8, 9 |
| SEO | Tiêu đề, mô tả cho Google, đường dẫn, liên kết nội bộ tới bài đã đăng, kiểm trùng bài đã đăng. Khi bạn bật, app ghi tiêu đề, mô tả, từ khóa chính vào hộp SiteSEO. | mục 10 |
| Gửi lên WordPress | **Nháp** (mặc định). **Hẹn giờ**, **Đăng ngay** khi bạn bật công tắc, có màn hình xác nhận. App nhớ bài đã gửi để không gửi trùng. | mục 11 |
| Kế hoạch | Kế hoạch bài viết trên Google Sheets. Nhận kế hoạch từ file, chữ dán hay Sheet khác; AI đề xuất, bạn tick rồi app mới ghi. Gửi bài xong, app ghi trạng thái vào dòng kế hoạch. | mục 14 |
| Theo dõi | Trang **📈 Theo dõi**: lượt hiển thị, lượt click, CTR, vị trí từng bài lấy từ Search Console; nhãn «Tụt hạng», «Mất click»…; đưa từ khóa Google vào kế hoạch. | mục 15 |

**Đã thử trên website và Google thật, cùng bạn:**

- **Hẹn giờ, Đăng ngay** (từ 12/11 tới 20/11/2026): website tự đăng đúng giờ; ghi SEO cùng lúc không làm kẹt bước hẹn giờ (3/3 lần). Lá Chắn cho dùng với bài thật từ 03/12/2026, kèm một điều kiện (việc 1 ở «Việc bạn làm trên website»).
- **Google** (18/11/2026): số trên trang 📈 Theo dõi khớp Search Console từng bài (17 bài, trang và 5 từ khóa). «Đưa vào kế hoạch» chỉ ghi lên Sheet sau khi bấm Áp dụng, đúng một dòng.

## Giới hạn

### AI đang dùng Gemini Flash miễn phí

Từ 18/11/2026, mọi việc AI dùng mô hình `gemini-3.8-flash` với khóa Gemini gói miễn phí. Vì vậy:

- **Không tìm Google:** bước Chuẩn bị không đọc bài đối thủ, chỉ dựa vào hiểu biết chung của AI. Trang Soạn bài ghi «Đang tắt tìm Google: AI không đọc bài đối thủ».
- **Có lúc báo bận** (lỗi 503, máy chủ Google quá tải): đợi vài phút rồi bấm lại.
- **Hết hạn mức trong ngày:** app báo «Tài khoản Gemini đã hết tiền hoặc hết hạn mức (quota) trong ngày.». Đợi sang ngày mới.
- **Google có thể dùng chữ và ảnh gửi lên** để cải tiến sản phẩm (bạn đã chấp nhận ngày 18/11/2026). Ảnh có mặt người, số nhà, biển hiệu của khách thì tự gõ alt, đừng bấm **✨ AI viết alt**.

Muốn bài tốt hơn thì quay lại Claude, hay bật thanh toán cho khóa Gemini để dùng mô hình Pro và bật lại tìm Google (README mục 7).

### Chưa có

- **Chế độ tự động:** nhập từ khóa là app tự chạy hết các bước, bạn duyệt một lần ở bước cuối; nút «Viết các bài tới hạn» theo kế hoạch. Để dành cho bản 1.1.
- **Tạo ảnh AI ngay trong app** (miễn phí, bằng Cloudflare): bản 1.1. Ở bản 1.0, nút **🎨 Tạo ảnh** bị khóa. App đưa sẵn prompt, bạn tạo ảnh ở Gemini hay công cụ khác, rồi để ảnh vào thư mục có chữ «AI» trong tên (README mục 9).
- Thẻ (tag) và schema hỏi đáp (FAQ) **chưa gửi** lên website. Chưa có schema Service, LocalBusiness cho trang khu vực.
- App **không sửa bài đã có** trên website: chưa cập nhật bài cũ, gộp bài hay chuyển hướng 301.
- **Hủy hay đổi giờ hẹn** của bài đã gửi: làm trong trang quản trị WordPress, app chưa làm được.
- Chưa có Google Analytics 4. App chưa kiểm Google đã lập chỉ mục bài hay chưa: kiểm bằng tay ở Search Console (README mục 15, nhãn «Chưa có lượt hiển thị»).

### Còn hạn chế

- **Mac chưa thử trên máy Mac thật.** Hướng dẫn cho Mac trong README viết theo thiết kế. Muốn dùng trên Mac thì báo Chỉ Huy để thử trước.
- **Tạm không nhận ảnh HEIC của iPhone:** thư viện đọc ảnh HEIC còn một lỗi có thể làm treo app, chưa có bản vá. Dùng ảnh JPEG.
- **Bài đang soạn dở chỉ nằm trên máy đang soạn** (thư mục `data`), máy kia không thấy. Bài đã gửi, kế hoạch, số liệu Google thì hai máy thấy như nhau.
- **Còn ba chỗ demo** (nhãn «🧪 Bản demo», sửa không có tác dụng):
  - khung «Đang viết» ở trang Bài viết;
  - thẻ ✍️ Văn phong ở Cài đặt;
  - hai ô «Phong cách chung cho ảnh AI», «Chất lượng nén WebP» ở thẻ 🖼️ Ảnh của Cài đặt.

  Văn phong, chất lượng ảnh thật thì đổi trong `config/content.toml` (README mục 4).
- **Ba chỗ giao diện nên sửa** (Lá Chắn 03/12/2026, mức Thấp, không chặn):
  - chưa sửa được tiêu đề bài sau khi AI viết; tiêu đề vẫn hiện ở màn hình xác nhận, muốn đổi thì sửa trong trang quản trị sau khi gửi nháp;
  - mở lại một bài nháp thì ngày giờ hẹn về mặc định và công tắc «Ghi SEO lên website» về tắt: **đọc kỹ dòng «Hình thức»** ở màn hình xác nhận trước khi tick;
  - lỗi «ảnh chưa có alt» khóa nút gửi nhưng chỉ hiện khung vàng, dễ tưởng là lời nhắc.
- **Ghi trạng thái vào Sheet sau khi gửi** chưa thử với Sheet thật. Bài thật đầu tiên mở từ dòng kế hoạch: gửi xong thì xem dòng đó trên Sheet (README mục 11, «Trước khi dùng thật»).
- **Vị trí GPS trong ảnh khi xem trên điện thoại** chưa kiểm. Mục này không còn then chốt: từ 18/11/2026 bạn chọn hạn chế ảnh thật, ưu tiên ảnh minh họa AI.

## Việc bạn làm trên website

**Bắt buộc trước bài hẹn giờ hay đăng ngay đầu tiên** (khoảng 5 phút; điều kiện Lá Chắn đặt khi cho bật công tắc):

1. Trang quản trị WordPress → **Người dùng → Tất cả người dùng** → tài khoản Biên tập viên của phần mềm:
   - đặt **Biệt danh** và **Tên hiển thị công khai** (ví dụ «Pro-Metal»);
   - đặt mật khẩu **đăng nhập** của tài khoản này thật dài, ngẫu nhiên (phần mềm không dùng mật khẩu này, chỉ dùng mật khẩu ứng dụng).

   Lý do: bài công khai hiện tên tác giả. Chưa đặt thì tên đó là tên đăng nhập của tài khoản phần mềm.

**Nên làm sớm** (nhờ người làm web; không liên quan phần mềm):

2. **Chặn liệt kê người dùng.** Trang `/wp-json/wp/v2/users` của website đang cho người lạ thấy tên đăng nhập của tài khoản quản trị (WordPress mặc định như vậy, có từ trước). Chặn bằng plugin bảo mật đang dùng, hay chặn đường `users` của REST API với khách chưa đăng nhập.
3. Giữ mật khẩu quản trị mạnh; bật giới hạn đăng nhập sai, hay xác thực hai bước.
4. Bật lại **Instant Indexing** của SiteSEO nếu còn tắt sau buổi thử 20/11/2026.
5. Buổi thử 12/11/2026 có tắt tạm pingback và plugin báo bài mới: xem lại, bật lại nếu vẫn cần.
6. Tài khoản quản trị còn hai mật khẩu ứng dụng cũ (từ 28/10/2026): thu hồi nếu không còn dùng. Đăng nhập tài khoản đó, vào **Người dùng → Hồ sơ**, mục **Application Passwords**, bấm **Thu hồi** (Revoke) ở dòng không dùng nữa (README mục 6). Đừng thu hồi mật khẩu ứng dụng trên tài khoản Biên tập viên mà phần mềm đang dùng.
7. Sáu ảnh thử còn mở được bằng địa chỉ trực tiếp, trong đó một ảnh là ảnh công trình thật. Bạn đã chọn giữ; khi tiện thì xóa trong **Media → Thư viện** (mã 1068, 1071, 1143, 1146, 1149, 1152).

## Cập nhật lên bản sau

1. Tắt app (đóng cửa sổ đen).
2. Mở GitHub Desktop, chọn dự án, bấm **Fetch origin**, rồi bấm **Pull origin** nếu có.
3. Bấm đúp `run.bat` (Mac: `run.command`). Thư viện mới (nếu có) được cài tự động.

- File `.env` (mật khẩu, khóa) và thư mục `data` (bài đang soạn, bản lưu tạm) **không** nằm trên GitHub, nên cập nhật không đụng tới.
- `run.bat` không tự nâng công cụ `uv`. Bản mới cần `uv` mới hơn thì cửa sổ đen báo `Required uv version …`: nâng theo cuối README mục 2.
- GitHub Desktop báo có thay đổi trên máy (thẻ **Changes** có file) và không Pull được: thường do đã sửa file trong thư mục `config/`. Đừng bấm **Discard**; báo Chỉ Huy.
