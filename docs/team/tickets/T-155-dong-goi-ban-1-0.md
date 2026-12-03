# T-155 · Đóng gói bản 1.0 (thư mục + run.bat): hướng dẫn cài máy mới, ghi chú bản, cài thử bản sạch

| Mục | Nội dung |
|---|---|
| Giao cho | Thư Ký (`thu-ky`); phần cài thử bản sạch: Soi Lỗi |
| Người giao | Chỉ Huy B |
| Ngày giao | 2026-12-03 |
| Giai đoạn | Bản 1.0 |
| Mức ưu tiên | Cao |
| Phụ thuộc | `main` hiện tại (T-137, T-138 đã gộp); T-154 (Lá Chắn đọc kết quả thử Hẹn giờ/Đăng ngay) — ghi chú bản ghi đúng kết luận đó |
| Trạng thái | Mới |

## Quyết định của chủ dự án (2026-12-03)

- **Đóng gói bản 1.0 ngay** với bản thủ công đã qua kiểm định; chế độ tự động (T-141, phiếu T-142 → T-153) vào **bản 1.1**.
- **Hình thức: thư mục + `run.bat`** (như hiện nay: tải bản mới bằng GitHub Desktop, bấm đúp `run.bat`), không làm bộ cài `.exe`.

## Việc

1. **README «Cài trên máy mới (bản 1.0)»**: đọc lại từ đầu tới cuối như một người chưa từng cài, theo đúng thứ tự: GitHub Desktop, tải kho, `run.bat` lần đầu (uv tự cài?), `.env` từ `.env.example` (từng biến, cái nào bắt buộc), `set_password.bat`, khóa AI (Gemini Flash miễn phí hiện tại), kết nối WordPress (tài khoản Biên tập viên, mật khẩu ứng dụng), Google (README 14–15), thư mục ảnh, công tắc Hẹn giờ/Đăng ngay. Sửa chỗ sai, thiếu, cũ (Claude → Gemini Flash; alt; tìm web tắt). Không đưa giá trị thật nào.
2. **`docs/BAN-1.0.md`** (ghi chú bản, lời thường cho chủ dự án): có gì; giới hạn (Gemini Flash miễn phí: 503, không tìm Google, hạn mức ngày; Mac chưa thử trên máy thật; HEIC tạm tắt; chưa có chế độ tự động — bản 1.1); việc chủ dự án nên làm trên website (bật lại Instant Indexing, đổi tên hiển thị tài khoản phần mềm, chặn liệt kê người dùng); cách cập nhật bản sau (Fetch/Pull rồi `run.bat`).
3. **Cài thử bản sạch trên máy này (Soi Lỗi):** clone `main` vào một thư mục tạm mới (không đụng `D:/ProMetal-ToolSEO/ProMetal-ToolSEO`), chạy đúng các bước README trên Windows tới khi app mở trang đăng nhập (`.env` thử: mật khẩu thử tự tạo, không khóa thật), chụp/ghi từng bước chạy được hay vướng; xóa thư mục tạm sau khi xong.
4. Đề xuất gắn nhãn `v1.0` cho commit đóng gói (Chỉ Huy gắn sau khi xong).

## Phạm vi

- **Được sửa:** `README.md`, `docs/BAN-1.0.md` (mới), `.env.example` (chỉ chú thích nếu sai). Không sửa mã.
- Không gọi AI, Google, website thật.

## Tiêu chí xong

- [ ] Việc 1–3; báo cáo `docs/team/reports/T-155-thu-ky.md` (Tóm tắt cho chủ dự án) và phần cài thử `docs/team/reports/T-155-soi-loi.md`; `detect-secrets` (`PYTHONUTF8=1`) sạch

## Kiểm thử và kiểm định

- Lá Chắn rút gọn đọc README/ghi chú bản (không lộ bí mật, hướng dẫn bảo mật đúng).

## Ghi chú của Chỉ Huy

- Lập 2026-12-03 theo quyết định của chủ dự án. Worktree `wt-T-155`, nhánh `team/T-155` từ `main`.
