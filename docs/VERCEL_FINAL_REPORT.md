# MASTER TASK 22 — bàn giao Preview và chuẩn bị Production

Ngày 12/12/2026. **Preview hoạt động; chưa phát hành Production hoặc chuyển dữ liệu thật.**
Chủ dữ liệu đã chọn chỉ chuẩn bị Preview QA vì nguồn thật chưa xác định.

## A. Môi trường và phiên bản

- Repository `D:\KHOA LUAN GITHUB`, nhánh `vercel-step22`; không sửa dự án cũ.
- Mã ứng dụng đã kiểm: **ef9516c6934f0801b43f48e85eb372c6ed88892d**.
  Commit tài liệu sau đó không thay ứng dụng; SHA nhánh cuối xem [draft PR #1](https://github.com/thiennamm/khoa_luan_tai_chinh_ca_nhan/pull/1).
- Main/Production giữ **2d1f47c28b3afc567f657b758c37b633afcd4807**.
- Windows QA Python 3.13.16; Linux Preview **Python 3.13.18, Django 5.2.18, sklearn 1.9.1,
  NumPy 2.5.4, SciPy 1.18.1**. Giữ pin ML, thêm certifi cho TLS libpq.
- Vercel Hobby Singapore; Neon Free PostgreSQL 18 Singapore, branch **qa-vercel-step22** riêng.
  Pooled runtime/direct quản trị QA, TLS verify-full. Không ghi Neon branch production.
- [Preview cuối](https://khoa-luan-tai-chinh-ca-nhan-pdhd7gs2u-thien-nam.vercel.app),
  [deployment](https://vercel.com/thien-nam/khoa-luan-tai-chinh-ca-nhan/81SoUTGZgTHmeRdUhmibW8MmNhYG),
  ID `dpl_81SoUTGZgTHmeRdUhmibW8MmNhYG`, READY, Preview.
- [Domain hiện có](https://khoa-luan-tai-chinh-ca-nhan.vercel.app) chưa promote; login baseline
  từng trả400. Không gọi đây là Production mới đã đạt.

## B. Đủ 60 hạng mục

PASS chỉ trong phạm vi cột cuối; không phải 60/60 Production PASS.

| Task | Hạng mục | Trạng thái | Phạm vi/điều kiện |
|---|---|---|---|
| 22.01 | Kiểm tra môi trường làm việc | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.02 | Kiểm tra Git và nhánh hiện tại | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.03 | Đọc cấu trúc mã nguồn | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.04 | Kiểm tra bằng chứng triển khai cũ | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.05 | Lập baseline và blocker | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.06 | Xác định nguồn dữ liệu chính | BLOCKED | Nguồn thật chưa được chủ dữ liệu chọn; chỉ Preview QA |
| 22.07 | Backup SQLite an toàn | PASS | SQLite nguồn 0 byte; backup API rỗng hợp lệ, không phải dữ liệu tài khoản |
| 22.08 | Kiểm tra PostgreSQL backup | PASS | Archive lịch sử hash/list đạt; Neon QA backup đã restore đối chiếu |
| 22.09 | Lập đối chiếu dữ liệu | PASS | 39 bảng mô phỏng khớp HMAC toàn hàng, không phải dữ liệu thật |
| 22.10 | Kiểm tra bảo mật repository | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.11 | Xác minh Vercel Django support | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.12 | Tạo settings riêng cho Vercel | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.13 | Cấu hình WSGI entrypoint | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.14 | Cấu hình bảo mật deployment | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.15 | Kiểm tra serverless compatibility | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.16 | Kiểm tra dịch vụ PostgreSQL | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.17 | Chuẩn bị PostgreSQL environments | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.18 | Cấu hình Django database | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.19 | Kiểm tra migration PostgreSQL | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.20 | Diễn tập migration | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.21 | Thiết kế migration dữ liệu | PASS | Kế hoạch PostgreSQL; SQLite có dữ liệu cần diễn tập riêng trước cutover |
| 22.22 | Tạo script migration an toàn | PASS | postgresql_snapshot.py mặc định dry-run; chỉ restore empty localhost qa_* |
| 22.23 | Diễn tập import | PASS | Archive Neon mô phỏng → database QA mới trong một transaction |
| 22.24 | Đối chiếu sau import | PASS | 39 bảng, 435 constraint, 2 trigger, 33 sequence; timestamps UTC |
| 22.25 | Chuẩn bị production cutover | BLOCKED | Chưa duyệt nguồn/đích và cửa sổ cutover thật; chỉ lập kế hoạch |
| 22.26 | Kiểm tra model EN/VI | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.27 | Tích hợp GitHub Release với Vercel | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.28 | Đóng gói artifact inference | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.29 | Kiểm tra dependency Linux | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.30 | Kiểm thử inference EN/VI | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.31 | Kiểm tra dự báo chi tiêu | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.32 | Kiểm tra điều kiện dự báo | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.33 | Kiểm tra bundle size | PASS | Build278,44 MB trước tối ưu; Lambda output61.709.942 byte là số đo khác |
| 22.34 | Tối ưu cold start | PASS | Giới hạn thread/lazy inference; mẫu cold/hot, không SLA |
| 22.35 | Kiểm tra tài nguyên và phương án dự phòng | PASS | 154 invocation peak682 MB, tối đa1503 ms; tải lớn chưa kiểm |
| 22.36 | Cấu hình static files | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.37 | Tạo build pipeline | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.38 | Cấu hình Vercel project | PASS | Project Hobby hiện có, chỉ environment Preview theo nhánh |
| 22.39 | Chuẩn bị environment variables | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.40 | Viết hướng dẫn PowerShell | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.41 | Chạy kiểm thử local baseline | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.42 | Kiểm thử Vercel settings | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.43 | Chạy kiểm thử PostgreSQL | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.44 | Kiểm tra xác thực và phân quyền | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.45 | Kiểm thử regression toàn hệ thống | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.46 | Kiểm tra quyền triển khai | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.47 | Chuẩn bị Git changes | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.48 | Deploy preview | PASS | ef9516c Ready, deployment/link cuối bên trên |
| 22.49 | Preview smoke test | PASS | HTTP+DB và UI mẫu390×844/1280×900; giới hạn bàn phím/JS ghi riêng |
| 22.50 | Production deployment | BLOCKED | Chưa được phép đổi Production/dữ liệu thật ở lượt này |
| 22.51 | Kiểm tra giao diện website thật | NOT RUN | Chỉ UI Preview; không suy ra Production |
| 22.52 | Kiểm tra nghiệp vụ tài chính | NOT RUN | Nghiệp vụ đầy đủ trên QA, không ghi giao dịch thật |
| 22.53 | Kiểm tra Machine Learning production | NOT RUN | Hai model thật đã chạy Preview, chưa promote |
| 22.54 | Kiểm tra dự báo production | NOT RUN | Forecast QA tính thật; Production chưa đổi |
| 22.55 | Kiểm tra persistence & deployment stability | PASS | Neon QA giữ nguyên hàng tài chính qua redeploy; dài hạn/tải lớn chưa kiểm |
| 22.56 | Viết tài liệu triển khai | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.57 | Chuẩn bị rollback | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.58 | Kiểm tra bảo toàn hệ thống | PASS | Local/QA/Preview hoặc chuẩn bị; xem biên bản QA và tài liệu liên quan |
| 22.59 | Chuẩn bị bàn giao GitHub | PASS | Nhánh remote + draft PR #1; không merge main |
| 22.60 | Báo cáo tổng kết cuối cùng | PASS | Báo cáo này; không tuyên bố Production hoàn tất |

## C. Dữ liệu và backup

Nguồn thật **chưa xác định**. Preview A/B và toàn bộ nghiệp vụ thử đều mô phỏng.
Không nhập dữ liệu từ Render hoặc SQLite cá nhân. SQLite repository 0 byte giữ nguyên;
backup API 4096 byte hợp lệ và manifest riêng xem [baseline](vercel-baseline.md).

Archive QA đã restore: `D:\POSTGRESQL QA\vercel-step22-20261212\neon-qa-snapshot-pg187\database.dump`,
SHA256 `40406a9b3e8ca0324f41ba9dd8086a7ac5631cda81c0511cdf5487753fc90b61`.
39 bảng khớp,17 finance migrations,435 constraint,2 trigger,33 sequence hợp lệ.
Lần pg_dump 18.6 lỗi metadata pg_attver đã rollback; giữ archive cũ. Client 18.7 chính thức
checksum/chữ ký đạt tạo archive mới restore thành công, không loại constraint.
Archive đọc được và restore đối chiếu là hai mức kiểm khác nhau; lần cuối đạt cả hai.

Neon lưu tài khoản/giao dịch/session/CSV receipt/ví/nhóm/lịch sử; function filesystem chỉ tạm.
Sau redeploy cuối, toàn bộ hàng finance giữ nguyên: A tháng12 thu0/chi528.000,
B thu0/chi150.000 VND, session mới vẫn đọc được. Đây không phải kiểm độ bền nhiều tháng.
Quota/restore window Free hữu hạn, không thay backup độc lập; kiểm Dashboard trước cutover.

## D. Chức năng

| Chức năng | Local SQLite | PostgreSQL QA | Preview thật | Production mới |
|---|---|---|---|---|
| Đăng nhập/quyền | Suite | Suite | A/B login/logout, CSRF403, foreign ID404 | Chưa chạy |
| Tổng quan/thống kê | Suite | Suite | Tổng/cơ cấu/báo cáo khớp; UI mẫu | Chưa chạy |
| Giao dịch/danh mục | Suite | Suite | Tạo/sửa/tương tự, escape, receipt, CSV đạt | Chưa chạy |
| Ví/chuyển tiền | Suite | Khóa hàng | Opening không là thu; chuyển lặp một hiệu ứng | Chưa chạy |
| Nhóm/hoàn trả | Suite + file lock | Khóa hàng | 300k chia150k; hoàn40k còn110k; không tính trùng | Chưa chạy |
| ML VI | Model thật | Service tests | Education → Giáo dục, Apply/Save/feedback | Chưa chạy |
| ML EN | Model thật | Service tests | Groceries → Đi chợ & siêu thị, Apply/Save | Chưa chạy |
| Dự báo/coverage | Suite | Suite | Mean3 6.233.333; budget7m; stale/missing đúng | Chưa chạy |
| Demo | Tính thật | 14/14 cuối | 7.802.124, mean3, MAE313.374 VND | Chưa chạy |
| Lịch sử dự báo | Suite | Suite | Trang mở, snapshot cá nhân tách Demo | Chưa chạy |
| Persistence | QA file | Restore đối chiếu | Session mới/redeploy giữ nguyên dữ liệu | Chưa chạy |

Không thử xóa dữ liệu Preview; suite DB test riêng đã kiểm xóa/rollback.
LinearSVC không xuất xác suất hiệu chỉnh. Có ví dụ phân loại sai; không suy ra ML luôn đúng,
Ridge luôn thắng baseline, hoặc MAE validation là sai số thực tế tương lai.

## E. Thực thi, số kiểm và giới hạn

- Cùng **573 định nghĩa**: SQLite 564 pass / 9 skip; PostgreSQL 570 pass / 3 skip.
  Ba file SQLite concurrency từng skip chạy bổ sung 3/3; không cộng thành 1146 bài.
- JavaScript 44/44. Nhóm deploy/snapshot cuối 44/44 gồm 36 bài thuộc 573,
  2 guard mới và6 snapshot. Nhóm Demo cuối 14/14 thuộc tập trước, không cộng thêm.
- `manage.py check`, `makemigrations --check --dry-run`, `pip check`, migrate QA,
  collectstatic đạt. Check --deploy còn W005/W021 có chủ ý, không silenced.
- Login500 đã truy đúng libpq CA verify-failed: sửa CA certifi, giữ verify-full/DEBUG False/CSRF.
  Sửa guard collectstatic riêng native wrapper và mô tả lưu Demo theo cấu hình thực tế.
- Bundle 278,44 MB trước tối ưu; output Lambda 61.709.942 byte là loại metadata khác.
  Mẫu 154 invocation peak 682 MB / duration tối đa1503 ms; không loadtest hoặc SLA.
- Biên nhận ngoài Git: `D:\POSTGRESQL QA\vercel-step22-20261212` gồm
  preview-http-qa.json, preview-financial-qa.json, preview-csv-resume-qa.json,
  preview-final-readonly.json, preview-final-redeploy.json, backup-restore-qa-final.json.
  Các đường dẫn D: là tham chiếu local, không phải liên kết người đọc GitHub truy cập được.
- UI có ảnh cloud và đo 390×844 / 1280×900; menu mobile mở/đóng, card/form đọc được.
  Tab một bước đạt; Shift+Tab/Enter/Back còn timeout công cụ, không coi là lỗi app.
  Chưa kiểm tắt JavaScript, điện thoại vật lý, mọi trang, cuộn bảng bằng bàn phím, in PDF hoặc tải lớn.
- Code cũ/migrations/model/requirements được đối chiếu diff/hash; không thêm migration.
  Thay đổi thuộc settings/WSGI/middleware Vercel, build/downloader, snapshot/tests,
  Demo session/view/template/tests, pyproject/vercel/ignore và8docs+README.

Chi tiết [QA](vercel-qa-report.md), [ML](vercel-ml-inference.md),
[database](vercel-database-migration.md), [deployment](vercel-deployment.md),
[Windows](vercel-setup-windows.md), [rollback](vercel-rollback.md).

## F. Bước chủ dữ liệu cần quyết định trước Production

1. Duyệt draft PR; xác nhận **nguồn thật có thẩm quyền**, không dùng dữ liệu QA làm dữ liệu thật.
2. Xác nhận đích Production và cửa sổ ngừng ghi. Backup mới sát cutover, restore QA mới,
   đối chiếu trước chuyển dữ liệu thật. SQLite có dữ liệu cần diễn tập chuyển đổi riêng.
3. Nhập Production secrets qua lời nhắc ẩn/Dashboard, không gửi chat; giữ Preview tách biệt.
   Kiểm quota/hostname/CSRF/TLS và đủ cả hai artifact.
4. Chỉ sau phê duyệt riêng mới merge/deploy đúng SHA vào domain hiện có; không dual-write.
   Kiểm login, dữ liệu cũ, CSS, quyền, ML/dự báo trước mở ghi.
5. Nếu lỗi giữ bảo trì, đánh giá rollback mã/schema; phục hồi dữ liệu cần quyết định riêng.
   Không reverse ledger migrations hoặc restore đè database đang có dữ liệu.

Tập ngay trên Preview theo [hướng dẫn Windows](vercel-setup-windows.md).
Không yêu cầu chạy lại những bước QA đã đạt; các điều kiện thiếu vẫn công bố rõ.

Cluster PostgreSQL QA riêng đã dừng, localhost55432 đóng. Automation bypass tạm đã thu hồi;
Vercel Authentication giữ nguyên. Tệp cookie/HTML và credential trong khu vực QA riêng còn giữ:
lệnh dọn tệp bị công cụ chặn; không coi việc dọn credential tạm là đã hoàn tất.
