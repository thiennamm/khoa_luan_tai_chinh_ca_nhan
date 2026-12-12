# Rollback Vercel và dữ liệu

Baseline main: `2d1f47c28b3afc567f657b758c37b633afcd4807`.
Deployment Vercel baseline: `cfJzy1jeMVUcfSEjpnRLBAvSnisu`; có status Ready nhưng login GET 400.
Không coi baseline là bản ổn định đã kiểm chức năng. Không xóa Render/config cũ.
Ứng viên ở nhánh `vercel-step22`; xem SHA/Preview cuối tại PR và biên bản QA.

Hiện chỉ Preview QA, Production chưa đổi. Nếu Preview lỗi: giữ Production, đọc mã lỗi đã lọc,
chọn deployment Preview trước nếu nó đã được kiểm; không promote bản lỗi hoặc xóa dữ liệu QA.
Không thay SECRET_KEY mỗi deploy vì sẽ vô hiệu session và receipt ký hiện có.

Sau cutover thật (cần duyệt riêng): bật bảo trì, dừng nguồn ghi, ghi thời điểm và giữ backup.
Rollback mã chỉ an toàn nếu code cũ tương thích schema/data hiện tại. Không reverse migration
0015/16/17 để tránh mất lịch sử ví/nhóm/thông báo. Không tự restore đè database đang có dữ liệu.
Khi cần khôi phục dữ liệu, xin quyết định người dùng, tạo database mới từ backup đã restore thử,
đối chiếu đầy đủ rồi đổi kết nối có kiểm soát. Dữ liệu phát sinh sau backup có nguy cơ mất,
phải đánh giá/đối chiếu trước. Không cho Render và Vercel cùng ghi hai nguồn độc lập.
