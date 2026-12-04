# Biên bản bảo mật T-154 · Đọc kết quả buổi thử thật Hẹn giờ / Đăng ngay (kịch bản T-128), cho bật công tắc cho bài thật

> **Model:** Claude **Fable 5.1** (dòng «You are powered by» của lời nhắc hệ thống, kiểm trước khi viết theo luật 02/11 08:05).

| Mục | Nội dung |
|---|---|
| Người kiểm định | Lá Chắn (`la-chan`) · model: Fable 5.1 · dưới Chỉ Huy B |
| Phiếu được kiểm | [T-154](../tickets/T-154-la-chan-doc-thu-that-hen-gio.md) · đọc [kết quả buổi thử 12/11 → 20/11](T-154-thu-that-hen-gio.md) theo [kịch bản T-128](T-128-kich-ban-thu-that.md) mục 7, 8 |
| Phạm vi | <ul><li>**Chỉ đọc:** báo cáo buổi thử (Chỉ Huy B, Opus 5.5, cùng chủ dự án), kịch bản, biên bản Lá Chắn T-112 (bảng «trước khi bật»), T-115 (điều kiện 4), T-128 (LC-T128-1..3), T-134 (Giai đoạn 5), T-136 lượt 2 (ca R), T-137.</li><li>**Mã** trên `origin/main` `46f6050` (nhánh `team/T-154` tạo từ đó) để xét 3 ghi nhận giao diện: `app/views/write.py` (`schedule_picker`, `publish_panel`), `seo_app/publish/schedule.py`.</li><li>App trong buổi thử là `main` `ddcd23c`; từ đó tới `46f6050` chỉ thêm T-137 (cổng nhắc gửi trùng, chỉ **thêm** điều kiện khóa; Lá Chắn đầy đủ ĐẠT) và T-138 (cấu hình AI). Đường `release_draft`, màn hình xác nhận, công tắc không đổi.</li><li>Test liên quan chạy trong worktree `wt-T-154`; không gọi website thật.</li></ul> |
| Ngày | 2026-12-03 (10:07–10:50, giờ máy +07) |
| **Kết luận** | **CHO BẬT CÓ ĐIỀU KIỆN** công tắc Hẹn giờ / Đăng ngay cho bài thật. <ul><li>Mọi mục bắt buộc của bảng mục 7 đạt: (a)–(f), header `Date`, REST hẹn giờ, bài hiển thị thật, T-110 đk 3, `unfiltered_html`. **(b) KHÔNG ĐỔI 3/3** → không cần phiếu client, sổ rủi ro giữ nguyên. **(e) ĐẠT** → không cần lịch chạy của hosting.</li><li>Hai điều kiện của kịch bản mục 8 nay đủ: Lá Chắn đồng ý buổi thử này, và Giai đoạn 5 đã rà soát (T-134).</li><li>**Điều kiện trước bài thật đầu tiên** (chủ dự án, vài phút): đặt Tên hiển thị công khai cho tài khoản phần mềm (mục 3). Ngoài ra chỉ là khuyến nghị.</li><li>0 lỗi mới của phần mềm. 3 ghi nhận giao diện là mức Thấp, không chặn (mục 4).</li></ul> |

## Tóm tắt (cho chủ dự án)

- **Hẹn giờ và Đăng ngay dùng được cho bài thật.** Trên website thật: tài khoản phần mềm hẹn giờ và đăng được; giờ hẹn đúng giờ Việt Nam; website tự đăng đúng giờ (bài hẹn 11:15 lên lúc 11:15, không cần ai mở trang); ghi SEO cùng lúc không làm kẹt bước hẹn giờ (3/3 lần); bài công khai đúng tiêu đề, mô tả, ảnh, không có mã lạ.
- **Một việc anh làm trước khi hẹn giờ bài thật đầu tiên (khoảng 5 phút):** vào WordPress → Người dùng → tài khoản phần mềm, đặt **Biệt danh** và **Tên hiển thị công khai** (ví dụ «Pro-Metal»), và đặt mật khẩu đăng nhập của tài khoản này thật dài, ngẫu nhiên. Hiện tên tác giả trên bài đang là tên đăng nhập của tài khoản phần mềm.
- **Việc trên website nên làm sớm, không liên quan phần mềm:** trang `/wp-json/wp/v2/users` của website đang cho người lạ thấy tên đăng nhập của tài khoản quản trị (có từ trước, do WordPress mặc định). Nhờ người làm web chặn liệt kê người dùng, giữ mật khẩu quản trị mạnh và bật giới hạn đăng nhập sai. Bật lại Instant Indexing của SiteSEO nếu đã tắt trong buổi thử. Sáu ảnh thử còn mở được bằng địa chỉ trực tiếp: anh đã chọn giữ, xóa khi tiện.
- **Ba chỗ giao diện nên sửa, không chặn:** chưa có ô sửa tiêu đề bài sau khi AI viết; mở lại nháp thì ngày giờ hẹn và ô «Ghi SEO» về mặc định (suýt hẹn đăng trong ngày; phần mềm vẫn có màn hình xác nhận và ô tick, nên anh đọc kỹ dòng «Hình thức» trước khi tick); lỗi «ảnh chưa có alt» chặn gửi nhưng hiện màu vàng khó thấy.
- **Cách dùng:** mỗi lần muốn hẹn giờ hay đăng ngay, bật công tắc ở Cài đặt → 📅 Hẹn giờ, đăng; công tắc chỉ giữ trong tab đó, lần mở đó.

## 1. Đọc bảng mục 7

| Mã | Kết quả buổi thử | Lá Chắn đối chiếu |
|---|---|---|
| (a) quyền đăng | Đạt | Vai editor có `publish_posts`; T-112 B4 (a) đóng |
| (b) ghi SEO qua Abilities có đổi `modified_gmt` không | **KHÔNG ĐỔI**, 3/3 lần qua (1147, 1150, 1153), có đối chứng ca 2 | Đúng luật đọc LC-T128-1 (≥ 3 lần). Hệ quả theo kịch bản mục 8: **không cần** phiếu client đọc lại giờ sửa sau lệnh SEO; **khe 2** của sổ rủi ro (T-128, 04/11) **giữ nguyên**. T-115 điều kiện 4 đóng |
| (c) múi giờ | Đạt | UTC+7; trang quản trị hiện đúng giờ đã chọn; không cảnh báo múi giờ |
| (d) trình soạn | Khối | Khe 3 của sổ rủi ro (sửa meta bằng trình soạn cổ điển) càng hẹp; giữ dòng sổ |
| (e) WP-Cron | **Đạt** | Tự đăng đúng giờ trước khi có người mở trang → **không cần** cron hệ thống của hosting (ghi nhận N4 đóng) |
| (f) câu báo | Đạt | Câu cố định kèm mã bài; không lộ đường dẫn, file khóa, lời máy chủ |
| (g)-1 `srcset`, GPS | Chưa làm phần GPS | `srcset="…webp 1x"` **đã thấy** trên trang công khai ca 5 (Chỉ Huy `curl`) → phần mã của T-059 đk 2 đóng. GPS trên điện thoại chưa kiểm; chủ dự án 18/11 chọn hạn chế ảnh thật, ưu tiên ảnh AI, nên GPS không còn là mục then chốt. Không chặn |
| (g)-2 «<» trong SiteSEO | Đạt phần hộp SiteSEO, ô xem trước | T-091 điều kiện 4 đóng. `&lt;` trong `<title>` nguồn trang chưa xem với tiêu đề có «<» (bài công khai dùng tiêu đề khác). Lớp escape là của WordPress; mức Thấp, không chặn |
| Header `Date` | Đạt | Có; ca 2 không bị chặn |
| REST hẹn giờ | Đạt | Biên tập viên hẹn giờ được qua REST |
| Bài hiển thị thật | Đạt | `<title>`, mô tả đúng; 12 H2; 0 `<iframe`, 0 `<script` trong `<article>`; link chỉ của theme; ảnh đại diện bản thu nhỏ do theme in (đã chấp nhận 27/10). LC-T094-44 đóng |
| Tác giả công khai | **Có lộ** | Mục 3: điều kiện 1 |
| T-110 đk 3 | Đạt | Ảnh của nháp không hiện ở `/wp-json/wp/v2/media` ẩn danh; `/media/{id}` 401 |
| Sheet bản sao, T-097 đk 5, ca S | Chưa làm | Google đã thử ở buổi 18/11 (T-139): Sheet thật đã nối, «Đưa vào kế hoạch» ghi đúng 1 dòng. Riêng **ca S** (app ghi trạng thái dòng kế hoạch sau khi gửi) chưa thử thật; lõi T-100, T-109 có test với Sheet giả và Lá Chắn riêng. Không chặn: kiểm ở bài thật đầu tiên mở từ dòng kế hoạch (mục 5) |
| Ca R | Chưa làm | App trong buổi chưa có T-137. T-137 đã gộp `main` (Lá Chắn đầy đủ ĐẠT, thử bằng WordPress giả và probe). Trên website thật ca R chỉ thêm rủi ro bấm nhầm (T-136 lượt 2 đã nói bỏ phần bật công tắc). Không chặn |
| Dọn | Một phần, chủ dự án quyết dừng | Bài công khai: thùng rác, 404; bài hẹn giờ: về nháp. 6 ảnh thử vẫn mở được bằng địa chỉ trực tiếp (ảnh gắn bài nháp/thùng rác, REST 401). Mức Thấp: ảnh thử, GPS không rõ. Khuyến nghị xóa khi tiện (mục 5). Instant Indexing: bật lại, chưa xác nhận |
| `unfiltered_html` | Không cảnh báo | Tài khoản có quyền này (sổ rủi ro 28/10, đã chấp nhận) |

**Hai điều kiện của kịch bản mục 8 để bật công tắc:** Lá Chắn đồng ý buổi thử này (biên bản này) **và** Lá Chắn đã rà soát Giai đoạn 5 (T-134, 10/11). **Đủ cả hai.**

## 2. Đối chiếu bảng «trước khi bật» của T-112 và các điều kiện sau đó

| Mục | Nay |
|---|---|
| T-112 B1 (SL-T112-1), B2 (README), B5 (sổ rủi ro `modified_gmt`), B6 (T-118) | Đã đóng trước buổi thử (T-112 lượt 3, Thư Ký lượt 4, T-128) |
| T-112 B4: buổi thử (a)–(g) | **Đóng** (mục 1), trừ GPS của (g)-1 (không bắt buộc) |
| T-112 B3: ghi dấu «SEO chưa lên» (`seo_missing`) | Khuyến nghị, chưa làm; không chặn (Đăng ngay vẫn bị Chặn khi SEO chưa lên, SL-T112-1) |
| T-115 điều kiện 4 | Đóng: (b) KHÔNG ĐỔI; trình soạn khối |
| LC-T128-2: chủ dự án quyết tên tác giả trước khi dùng thật | **Mở → điều kiện 1** (mục 3) |
| T-134: buổi thử trước khi bật công tắc | Đóng bằng biên bản này |
| T-136 lượt 2 (SL-T136-1 trước khi bật) | Đóng ở T-137 (gộp 20/11) |

## 3. Điều kiện và việc chủ dự án làm trên website

**Điều kiện 1 (chủ dự án, trước bài thật đầu tiên):** đặt **Biệt danh** và **Tên hiển thị công khai** của tài khoản phần mềm (Người dùng → Tất cả người dùng → tài khoản phần mềm), ví dụ «Pro-Metal»; đặt mật khẩu **đăng nhập** của tài khoản này dài, ngẫu nhiên (app chỉ dùng mật khẩu ứng dụng). Lý do: bài công khai hiện tên tác giả bằng tên đăng nhập; mỗi bài thật đăng thêm là thêm chỗ lộ, và trang tác giả `/author/…/` còn giữ tên đăng nhập. Mức Thấp, sửa 5 phút, nên làm trước thay vì sau.

**Khuyến nghị cho website (không chặn, nhờ người làm web):**
1. `/wp-json/wp/v2/users` không đăng nhập đang liệt kê tài khoản quản trị với slug dạng **tên đăng nhập** (có từ trước, mặc định WordPress với tài khoản có bài công khai). Chặn liệt kê người dùng (plugin bảo mật đang dùng, hay chặn đường `users` của REST cho khách), giữ mật khẩu quản trị mạnh, bật giới hạn đăng nhập sai / xác thực hai bước. Không chép tên trong biên bản.
2. Bật lại **Instant Indexing** của SiteSEO nếu đã tắt trong buổi thử (ảnh hưởng SEO, không phải bảo mật).
3. Xóa 6 ảnh thử trong Media (1068, 1071, 1143, 1146, 1149, 1152) khi tiện: còn mở được bằng địa chỉ trực tiếp dù REST trả 401; một ảnh là ảnh công trình thật, GPS chưa kiểm.
4. Hai mật khẩu ứng dụng cũ trên tài khoản quản trị (28/10, chủ dự án để nguyên): nhắc lại, vì nay bài đăng thật đi qua website này.

## 4. Ba ghi nhận giao diện (việc 2)

| Ghi nhận | Mã hiện tại (`46f6050`) | Mức | Chặn bật? |
|---|---|---|---|
| Không sửa được tiêu đề bài sau khi AI viết | Tiêu đề gửi đi là `article_title` AI đặt; ô «Tiêu đề bài (H1)» ở bước 2 không đổi bài đã viết. Người dùng vẫn thấy tiêu đề ở màn hình xác nhận | Thấp (tiện dụng) | Không. Phiếu Họa Sĩ; T-141 (nút «Sửa» quay về đúng bước) có thể gộp |
| Mở lại nháp thì ngày giờ hẹn và ô «Ghi SEO» về mặc định; suýt hẹn đăng trong ngày | `schedule_picker`: ngày mặc định là **ngày mai** (`today + 1`), giờ theo `[plan].default_time` (08:00); mở từ dòng kế hoạch thì lấy ngày giờ của dòng (`write.py:815-818`). `check_schedule` chặn giờ hẹn dưới 10 phút và quá một năm. Màn hình xác nhận ghi «Hình thức: hẹn giờ đăng Thứ…, ngày… lúc…», phải tick ô gắn mã băm mới gửi. Ô «Ghi SEO» tắt mặc định: Đăng ngay bị Chặn khi SEO chưa lên (SL-T112-1), Hẹn giờ chỉ cảnh báo | Thấp (tiện dụng, có chốt) | Không. Phiếu Họa Sĩ: giữ ngày giờ, «Ghi SEO» đã chọn trong nháp; dòng nhắc đậm ngay cạnh ô tick khi giờ hẹn trong 24 giờ tới («Bài sẽ lên sau N giờ») |
| Lỗi «ảnh chưa có alt» chặn gửi nhưng hiện vàng ngoài khung xem lại | `publish_panel`: `blocked` làm `allowed = False` (đúng), nhưng hiện bằng `st.warning` đầu panel, không nói đó là lý do nút mờ | Thấp (tiện dụng) | Không. Phiếu Họa Sĩ: `st.error`, câu «Nút gửi đang khóa vì…» cạnh nút |

Ba mục không mở đường gửi nào, không nới chốt (công tắc, màn hình xác nhận, ô tick, khóa gửi trùng); đều là cách hiện. Gom một phiếu giao diện (Thấp), Lá Chắn rút gọn.

## 5. Khuyến nghị khác (không chặn)

- **Bài thật đầu tiên mở từ dòng kế hoạch:** sau khi gửi, xem Sheet có ghi đúng 4 ô trạng thái (thay ca S). Nếu sai thì báo Chỉ Huy, không sửa tay Sheet trong lúc app đang ghi.
- **Ca R** (file nháp bị cất, T-137): làm nhẹ bước 1–5 của kịch bản khi tiện, không bật công tắc.
- **Thư Ký, README mục 11:** thêm mục «Trước khi dùng thật» (tên hiển thị tài khoản phần mềm; đọc kỹ dòng «Hình thức» ở màn hình xác nhận trước khi tick; công tắc chỉ giữ trong tab), ghi kết quả buổi thử (website tự đăng đúng giờ; ghi SEO không làm kẹt hẹn giờ), và gỡ chữ «vẫn tắt tới buổi thử thật» ở Lộ trình `CLAUDE.md` dòng Giai đoạn 5 (Chỉ Huy).
- **Sổ rủi ro:** không thêm dòng. Ba dòng `modified_gmt` (04/11) giữ nguyên vì (b) KHÔNG ĐỔI.

## 6. Công cụ, test

| Công cụ | Kết quả |
|---|---|
| pytest (worktree `wt-T-154`, `main` `46f6050`) | 12 file đường gửi/đăng (`release_draft`, luật T-112, `modified_gmt` T-115, gói gửi T-102, giờ hẹn, công tắc, khóa gửi trùng T-130, nhắc T-137): **644 qua, 0 hỏng**; 20 phút 21. Móc kiểm `sys.addaudithook`: 0 kết nối ra ngoài máy, 0 lần mở `.env` thật |
| detect-secrets (`PYTHONUTF8=1`) | Bản chép biên bản này, báo cáo buổi thử, kịch bản T-128, đứng tại thư mục chép, `--all-files`: **0**; file mồi (2 khóa giả) bị bắt |
| pip-audit, bandit | Không chạy lại: phiếu chỉ đọc, không đổi mã hay thư viện |

**Danh sách kiểm tra** (vùng gửi/đăng): như T-134, không đổi; buổi thử xác nhận bằng website thật W1 (một đường tới `future`/`publish`, có xác nhận, công tắc), W2 (không sửa bài có sẵn; so `modified_gmt`), W3 (0 `<script`, 0 `<iframe`, shortcode vô hiệu), S2 (câu báo không lộ gì), U2. D3: lô test không kết nối ra ngoài máy.
