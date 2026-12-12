# QA Vercel — kết quả local, PostgreSQL và Preview

Ngày 12/12/2026, code nhánh vercel-step22 từ baseline 2d1f47c.
Chỉ QA mô phỏng; không chuyển dữ liệu thật, không đổi Production.
Bằng chứng riêng ngoài Git: `D:\POSTGRESQL QA\vercel-step22-20261212`.
Đường dẫn D: trong tài liệu là tham chiếu local, không phải tài nguyên GitHub công khai.

## Kết quả tự động đã có

| Lượt | Kết quả | Ghi chú |
|---|---|---|
| SQLite full finance | 573 bài: 564 đạt, 9 skip, 248,116 giây | Cùng tập với PostgreSQL, không cộng thành 1146 bài duy nhất |
| PostgreSQL 18.6 full finance | 573 bài: 570 đạt, 3 skip, 317,026 giây | DB test riêng; includes wallet/group/savings concurrency |
| Snapshot safety bổ sung | 5/5 đạt | Nhóm mới ngoài 573, kiểm từ chối sai đích/passfile cleanup |
| JavaScript | 44/44 đạt | 7 tệp, lần lượt 3/6/3/5/2/10/15; không cộng với lượt cũ |
| pip check | Đạt | Giữ pin ML; thêm certifi dành cho TLS deployment |
| PostgreSQL migrate rỗng | Đạt 0001–0017 | Cluster QA mới, loopback 55432 |
| Neon QA migrate | Đạt đến 0017 | TLS client verify-full, branch QA riêng |
| system check / makemigrations | Đạt / No changes detected | QA; không migration mới |
| Vercel profile check --deploy / collectstatic | Đạt, 2 warning HSTS | W005/W021 có chủ ý, không silenced |
| Model preflight | EN/VI đạt hash/runtime/Pipeline | Không fit; ví dụ thực xem tài liệu ML |

SQLite bỏ qua 6 bài khóa hàng PostgreSQL và 3 bài khóa file do TEST mặc định in-memory.
PostgreSQL chỉ bỏ qua 3 bài GroupSQLiteConcurrencyTests dành riêng file SQLite.
Các bài nhóm/số tiền/idempotency/quyền/CSRF/rollback còn lại chạy theo vendor.
Lượt kiểm triển khai sau tinh chỉnh temp directory là tập con phần lớn của 573, ghi riêng kết quả
khi xong; không cộng trùng các bài đó thành tổng duy nhất mới.
Lượt cuối triển khai/Render/Demo/snapshot safety: **41/41 đạt**, 16,409 giây;
36 bài thuộc tập 573, 5 bài snapshot là nhóm mới đã nêu riêng.
Sau sửa collectstatic wrapper và CA: **44/44 đạt**, 21,008 giây: 36 bài đã có trong 573,
2 guard wrapper mới và 6 bài snapshot (5 cũ + 1 CA mới). Không cộng 41/44/6 thành tổng mới.
Ba GroupSQLiteConcurrencyTests chạy bổ sung trên TEST database file QA: **3/3 đạt**, 1,335 giây.
Đây là ba bài trong 573 từng skip vì in-memory, không phải ba định nghĩa test mới.

## Lỗi tìm được

1. Demo dùng RAM cache qua POST→redirect GET không đảm bảo đa process: Vercel dùng DB session
   cho kết quả mô phỏng, fingerprint/thuật toán giữ nguyên; GET không tính.
2. SessionMiddleware không save 503: xóa kết quả Demo cũ và lưu session rõ ràng khi tính lỗi.
3. `/tmp` không tồn tại trên Windows offline check: dùng OS tempdir (/tmp trên Vercel Linux).
4. Vercel không cho branch env trước khi remote branch tồn tại: phải push nhánh đã review trước,
   không chuyển sang env Production để chữa lỗi.
5. Native collectstatic sinh `_vercel_collectstatic_settings`; guard ban đầu chặn nó. Chỉ cho module
   này khi argv là collectstatic và VERCEL=1; WSGI/migrate/check/runserver vẫn từ chối wrapper.
6. Preview đầu Ready nhưng login POST 500: libpq certificate verify failed trước auth/session.
   Dùng certifi CA bundle, giữ verify-full; không bật DEBUG hoặc bỏ CSRF/auth.
7. Helper CSV kỳ vọng sai HTTP 200 cho POST xác nhận lặp. Ứng dụng đúng hợp đồng trả **409**,
   không nhập trùng. Đã kiểm receipt/count/preview/thông báo; không sửa mã CSV.
8. Hướng dẫn Demo còn nói cache RAM dù Vercel đã lưu DB session. Đã sửa theo cấu hình,
   giữ cách lưu RAM của môi trường khác. Sau sửa: **14/14 bài forecast_demo PostgreSQL đạt**,
   9,371 giây; system check, makemigrations --check --dry-run và pip check đạt.
   Đây là tập con đã có, không cộng vào tổng bài duy nhất.

## Preview đã chạy thật

URL: https://khoa-luan-tai-chinh-ca-nhan-iy0zi8z88-thien-nam.vercel.app

Deployment `dpl_brWoju5FnXJcbU3PxW8tLWb1yraw`, SHA **0e7e1ef9de0a82a7a1c659537d715e83bc38f8a6**,
READY. Vercel Authentication bật; HTTP QA dùng khóa automation riêng do CLI cấp, không làm public.
Main và Production còn **2d1f47c28b3afc567f657b758c37b633afcd4807**.

| Kịch bản HTTP thật + database QA | Kết quả thực tế |
|---|---|
| Login mới A/B, session secure, logout | Đạt cả hai; không dùng tài khoản thật |
| 14 trang chính | 200, private/no-store; CSS có hash 3/3 tải được |
| Nhập nhanh | Phân tích 45k không tạo giao dịch; hai số tiền bị từ chối |
| VI/EN → Apply → Save | Education/Groceries, danh mục cá nhân; 2 giao dịch/2 feedback |
| Gợi ý/Apply chưa Save | Count giao dịch/feedback giữ nguyên; revoke receipt nháp sau kiểm |
| Dự báo cá nhân QA 3 tháng | 6.233.333 VND; ngân sách 7.000.000; thấp hơn 766.667 VND |
| Demo 48 tháng | 7.802.124 VND, mean3; redirect GET đọc session, không history cá nhân |
| Thiếu lịch sử B / kết quả A lỗi thời | Cảnh báo đúng; không hiện kết quả/phần so sánh cũ |
| Tạo ví / chuyển nội bộ gửi lặp | Opening không thành thu; chuyển 30.000 một lần; tổng thu/chi/version dự báo giữ nguyên |
| Nhóm qua form HTTP | Mời B → thông báo → join; preview 300.000/2=150.000; chưa accept chưa thành nợ/chi |
| Mỗi người accept riêng | Mỗi bên thêm chi 150.000; B nợ A 150.000 |
| Hoàn 40.000 / A xác nhận | Giữ chỗ đúng; còn nợ 110.000; không cộng thêm thu–chi |
| Gắn ví / gửi lặp | Bill/pay/receive đúng chủ ví; receive lặp không cộng lại |
| Quyền thông báo/transaction/wallet | Sai tài khoản 404; mở thông báo không tự accept |
| Tạo/sửa/tương tự | HTML escape; GET không tạo; POST cùng receipt tạo một ID mới; nguồn giữ nguyên, không feedback tự sinh |
| CSV | Preview chưa tạo; confirm thêm 1; lặp 409 không thêm; cùng SHA bị chặn; B xem lô A 404 |
| CSRF/khách | POST thiếu CSRF 403; route riêng chuyển login |
| Persistence | GET lại, logout/login, phiên HTTP mới vẫn đọc dữ liệu Neon QA |

Biên nhận ngoài Git: preview-http-qa.json, preview-financial-qa.json,
preview-csv-draft-qa.json (giữ lượt helper fail), preview-csv-resume-qa.json (kết quả cuối).
Không coi các nhóm smoke là bài Django mới hoặc thay kiểm UI thật. Không xóa dữ liệu QA đã tạo.

Build Linux Python **3.13.18**, pin ML đúng, inference preflight thật. Bundle **278,44 MB trước tối ưu**;
metadata output Lambda **61.709.942 byte**, memory 2048 MB, maxDuration 60 giây.
Mẫu 154 invocation lúc đo: cold/hot/prewarmed, peak tối đa **682 MB**, duration tối đa **1503 ms**.
Đây là mẫu QA, không benchmark tải lớn hoặc SLA. Hai phép đo size thuộc các bước khác nhau.
Backup/restore mô phỏng: 39 bảng khớp HMAC, 17 finance migrations, 435 constraint, 2 trigger,
33 sequence hợp lệ, 0 FK chưa validate. Xem [database](vercel-database-migration.md).

## Trình duyệt Preview sau đăng nhập

Người dùng đăng nhập thành công bản `iy0zi8z88`; sau đó công cụ mở trang thật, đọc DOM
và chụp riêng desktop/mobile trong chat. Không dùng ảnh local cũ thay bằng chứng cloud.

| Trang/thao tác | Bằng chứng quan sát |
|---|---|
| Tổng quan | 1280×900: clientWidth=scrollWidth=1265; 390×844: clientWidth=scrollWidth=375. Số liệu 7 giao dịch, chi 528.000 VND; coverage chưa xác nhận; đọc được card mobile |
| Menu mobile | Mở và đóng được; các nhóm menu một cột. Tab từ summary tới Thêm giao dịch có outline solid |
| Ví / chi tiết ví | Mở từ menu, số dư tổng 847.000; ví A 710.000 VND; chi tiết 390×844, clientWidth=scrollWidth=375. Chuyển tiền/hoàn trả ghi rõ không phải thu–chi lần nữa |
| Sổ nhóm | A được hoàn 110.000; phần chia 150.000 đã nhận; hoàn trả 40.000 đã xác nhận. Mobile 390×844 không tràn; desktop đo 1280×900, clientWidth=scrollWidth=1265 |
| Form giao dịch | Ảnh desktop và mobile đọc được Nhập nhanh, label và nút; mobile đo 390×844 không tràn. Không gửi thêm giao dịch qua lượt UI này |
| Dự báo cá nhân | Trang báo kết quả cũ hết hiệu lực, ẩn kết quả/phần so sánh cũ; không tự tính khi GET |
| Demo | Bấm thực sự trên trình duyệt: mean3 7.802.124 VND; MAE validation 313.374; Ridge alpha 0,1/1/10 lần lượt 384.149/382.519/386.393 VND, không được chọn. Mobile 390×844 không tràn |
| Báo cáo | Đọc tổng/cơ cấu/A-B trên trang thật; 1280×900 không tràn (1265/1265); 390×844 cũng đo 375/375. Liên kết danh mục có đúng tháng/loại/A-B trong DOM; lượt click cuối timeout công cụ, chưa xác minh điều hướng bằng trình duyệt |

Phím press vào span và Shift+Tab/body có timeout CDP; không coi là lỗi ứng dụng đã tái hiện.
Chỉ Tab một bước có bằng chứng; chưa đánh dấu toàn bộ Tab/Shift+Tab/Enter/Back đạt.
Sau lượt kiểm đã reset viewport. Không thử launcher khác hoặc vượt chặn.
Thay đổi cuối `ef9516c` chỉ thêm câu mô tả đúng cách lưu Demo và kiểm hồi quy;
không đổi CSS/layout so với các ảnh `0e7e1ef`; câu Demo đã được đọc lại đúng trên bản cuối qua HTTP.

## Preview cuối và persistence qua redeploy

SHA ứng dụng **ef9516c6934f0801b43f48e85eb372c6ed88892d**, deployment
`dpl_81SoUTGZgTHmeRdUhmibW8MmNhYG`, READY:
[Preview cuối](https://khoa-luan-tai-chinh-ca-nhan-pdhd7gs2u-thien-nam.vercel.app).
Đã kiểm lại đúng bản này: login A/B, 8 route riêng mỗi bên, no-store, CSS hashed,
Demo POST→GET **7.802.124 VND / MAE313.374**, câu lưu DB session đúng, GET lại không mất kết quả.
Toàn bộ hàng finance trước/sau lượt kiểm giữ nguyên; tổng từng tài khoản khớp mốc trước redeploy
(A chi528.000, B chi150.000 tháng12). Chỉ session đăng nhập/Demo thay đổi.
Biên nhận: `preview-final-redeploy.json`, không ghi dữ liệu cá nhân hoặc secret vào Git.

Đã thu hồi đúng automation bypass do CLI tạo cho task; GET xác nhận các khóa khác,
Vercel Authentication và target Production giữ nguyên. Cookie/HTML tạm và credential
vẫn trong khu vực QA riêng ngoài Git: lệnh dọn gộp bị công cụ chặn, không tự thử vượt chặn.
Không xóa tài khoản hoặc dữ liệu mô phỏng. Đã dừng đúng cluster riêng của task bằng pg_ctl;
kiểm cổng localhost55432 không còn LISTEN. Không dừng các server QA của dự án khác.

## Giới hạn còn lại

Chưa kiểm browser tắt JavaScript, thiết bị vật lý, tải lớn hoặc CSV export vượt response limit.
Chưa kiểm Production/cutover dữ liệu thật; nguồn thật chưa xác định. Giữ các mục này chưa xác minh.
