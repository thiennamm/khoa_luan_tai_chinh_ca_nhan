# Vercel — baseline ngày 12/12/2026

Repository làm việc: `D:\KHOA LUAN GITHUB`, nhánh `vercel-step22`.
HEAD/origin main lúc bắt đầu: `2d1f47c28b3afc567f657b758c37b633afcd4807`, working tree sạch.
Không tìm thấy AGENTS.md tại repository hoặc thư mục cha đã kiểm.
Không thao tác thư mục dự án cũ có thay đổi TASK22C/23B/UI chưa commit.

Dashboard Vercel: scope THIEN NAM **Hobby**, project `khoa-luan-tai-chinh-ca-nhan`,
ID `prj_Im8Y5nnCvRoGsVUlDTfHzBkJkntW`; Production ghi Ready tại cùng commit baseline.
Deployment baseline `cfJzy1jeMVUcfSEjpnRLBAvSnisu`. GET trang đăng nhập trên domain
hiện có trả HTTP 400; Ready không chứng minh ứng dụng hoạt động.
Không đổi Production. Người dùng chọn **chỉ Preview bằng dữ liệu QA**, nguồn thật chưa xác định.

Python QA đã có: 3.13.16 Windows; Django 5.2.18. Giữ nguyên requirements gốc và hash model.
Neon project người dùng tạo: `plain-mode-17471903`, Singapore, Free, PostgreSQL 18.
Branch mặc định `production` không được dùng để ghi QA.
Branch QA riêng: `qa-vercel-step22` / `br-frosty-poetry-bi6vli5w`, không tự hết hạn.

SQLite repository là tệp **0 byte**, chưa có schema. Backup API tạo snapshot rỗng hợp lệ
4096 byte: integrity ok, 0 lỗi FK; không được gọi đây là backup dữ liệu tài khoản.
Manifest riêng ngoài Git:
`D:\SAO LUU KHOA LUAN\vercel-step22-20261212T055056Z-185280b2\local-backup-manifest.json`.
SHA snapshot: `f5dd61c8245c993516893b6f3289842e3cb7d7f042a83d9004d7237c00c788d2`.
Nguồn vẫn 0 byte. Các PostgreSQL backup lịch sử không mặc nhiên là nguồn mới nhất.

Xem [QA](vercel-qa-report.md), [database](vercel-database-migration.md),
[triển khai](vercel-deployment.md) và [báo cáo trạng thái](VERCEL_FINAL_REPORT.md).
