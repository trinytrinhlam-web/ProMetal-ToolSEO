# T-154 · Lá Chắn đọc kết quả buổi thử thật Hẹn giờ / Đăng ngay (T-128), cho bật công tắc cho bài thật

| Mục | Nội dung |
|---|---|
| Giao cho | Lá Chắn (`la-chan`) |
| Người giao | Chỉ Huy B |
| Ngày giao | 2026-12-03 |
| Giai đoạn | Giai đoạn 5 (điều kiện còn lại: buổi thử thật Hẹn giờ/Đăng ngay) |
| Mức ưu tiên | Cao (cần trước bản 1.0) |
| Phụ thuộc | Buổi thử 12/11 → 20/11 xong; báo cáo `docs/team/reports/T-154-thu-that-hen-gio.md`; T-137 đã gộp `main` |
| Trạng thái | Chờ Lá Chắn |

## Mục tiêu

Theo kịch bản T-128 mục 8: đọc bảng mục 7, kết luận **có cho dùng Hẹn giờ / Đăng ngay cho bài thật không** (Lá Chắn T-112, T-115, LC-T094-41; điều kiện «trước khi bật công tắc» ở Lá Chắn T-136 lượt 2 / T-137 đã xong).

## Việc

1. Đọc báo cáo, nhất là (b) KHÔNG ĐỔI (3/3), (e) ĐẠT, «Tác giả công khai: có lộ», phát hiện REST liệt kê người dùng lộ slug tài khoản quản trị (có từ trước), các dòng «Chưa làm» ((g)-1 GPS, Sheet bản sao, T-097 đk 5, ca R), «Dọn» một phần (chủ dự án dừng, ảnh thử còn file).
2. Ghi nhận giao diện từ buổi thử: không sửa được tiêu đề bài sau khi viết; ngày giờ hẹn + ô Ghi SEO về mặc định khi mở lại nháp; lỗi ảnh chưa có alt chặn gửi nhưng hiện vàng ngoài khung xem lại — xét mức, có chặn bật công tắc không.
3. Kết luận: **cho bật** / **cho bật có điều kiện** / **chưa cho bật**; đề xuất phiếu (giao diện, sổ rủi ro, việc chủ dự án làm trên website).

## Phạm vi

- Chỉ đọc; chạy test liên quan **trong worktree**. Không gọi website thật.

## Tiêu chí xong

- [ ] Biên bản `docs/team/reports/T-154-la-chan.md` có «Tóm tắt (cho chủ dự án)», ghi rõ model; `detect-secrets` (`PYTHONUTF8=1`) sạch

## Ghi chú của Chỉ Huy

- Lập 2026-12-03 từ ghi chép buổi thử của Chỉ Huy B.
