# MASTER TASK 23 — rà phát hành và bàn giao khóa luận

Ngày 12/12/2026. **Chưa phát hành Production mới.** Báo cáo này ghi trạng thái chuẩn bị,
không phải xác nhận đã hoàn thành cutover. Mục 23.22 yêu cầu chủ dữ liệu chọn nguồn/đích và
cho phép migration/import, merge PR, deploy trước các thao tác đó.

## 1. Baseline và ứng viên

- Workspace `D:\KHOA LUAN GITHUB`, nhánh `vercel-step22`, HEAD lúc bắt đầu
  `45d84c49f82b2d9f670f8f67cdbef4eadd9bc167`; working tree sạch, khớp remote.
- Mã ứng dụng Preview `ef9516c6934f0801b43f48e85eb372c6ed88892d`;
  HEAD chỉ bổ sung tài liệu. [Draft PR #1](https://github.com/thiennamm/khoa_luan_tai_chinh_ca_nhan/pull/1) chưa merge.
- Main/Production vẫn `2d1f47c28b3afc567f657b758c37b633afcd4807`;
  Dashboard Production deployment `dpl_cfJzy1jeMVUcfSEjpnRLBAvSnisu`.
- [Domain Production mục tiêu](https://khoa-luan-tai-chinh-ca-nhan.vercel.app),
  [Preview đã kiểm](https://khoa-luan-tai-chinh-ca-nhan-pdhd7gs2u-thien-nam.vercel.app),
  deployment Preview `dpl_81SoUTGZgTHmeRdUhmibW8MmNhYG`.
  Ready bản Production cũ không có nghĩa ứng dụng ổn định: login đã từng trả400.
  GET chỉ đọc mới trongTASK23: `/tai-khoan/dang-nhap/` và `/vi/` vẫn400; chưa thay cấu hình
  để chữa bản cũ khi chưa chốt nguồn/đích. Đây không phải kết quả smoke ứng viên mới.
- Django 5.2.18; Windows QA Python 3.13.16, Linux Preview 3.13.18; giữ pin/artifact ML.
  Không đổi schema, code ứng dụng, model hoặc dependency trong lượt rà TASK 23 này.

## 2. Quyết định nguồn dữ liệu — chưa được chọn

| Phương án | Bằng chứng chỉ đọc hiện có | Rủi ro/điều kiện trước thực hiện |
|---|---|---|
| A — Render cũ hoặc backup xác minh | Backup 17/11/2026 03:47 UTC, 169.303 byte, SHA256 `f84cf462f898419b3c9e9674dc49c4ae557775d26a8c8cb4d42f4589d416b2e1` khớp. Manifest PostgreSQL 18.6, restore_into_qa=NOT_PERFORMED cho archive này. Hash/list từng đạt TASK 22 | Chưa kiểm nguồn Render trực tiếp/độ mới; chưa restore/đếm bảng và bản ghi của archive này trong TASK 23. Không chọn tự động, cần xác nhận nguồn có thẩm quyền và backup mới nếu nguồn còn sống |
| B — SQLite dự án cũ | `D:\KHÓA LUẬN TỐT NGHIỆP\db.sqlite3`, 495.616 byte; sửa cuối 24/11/2026 10:27 UTC; 30 bảng, 2 tài khoản, 0 giao dịch/0 danh mục/0 ví/0 ngân sách, migration finance đến 0015; integrity/FK đạt; hash trước/sau chỉ đọc khớp | Không có giao dịch tài chính để chuyển. Có tài khoản thật; giữ hash mật khẩu/ID khi chuyển nếu được duyệt. Chưa diễn tập SQLite→PostgreSQL, không loaddata tùy tiện |
| C — Production mới | Neon project hiện có `plain-mode-17471903`, branch `production`/`br-hidden-breeze-biwv7nve`, database `neondb`, compute `ep-cool-fog-bicrzuca`. SQL Editor chạy BEGIN TRANSACTION READ ONLY: server180007, transaction_read_only=on, public_table_count=0, không có django_migrations | Chỉ khởi tạo0001–0017 sau duyệt. Kiểm lại mọi schema người dùng/đúng endpoint trước ghi. Không copy Neon QA, tài khoản QA hoặc dữ liệu mô phỏng; giữ tất cả nguồn/backup cũ |

SQLite trong repository mới vẫn 0 byte, không phải nguồn tài khoản. Không so số dòng để tự chọn nguồn.
Không đọc/in tên tài khoản, mô tả hoặc nội dung hàng dữ liệu thật trong lượt rà.
Các đường dẫn D: là tham chiếu local ngoài Git, người đọc GitHub không truy cập được.

## 3. Dịch vụ và giới hạn

Dashboard xác nhận Vercel **Hobby**, Production cũ giữ nguyên. Trang Usage mở được nhưng
đọc phần quota Functions còn timeout công cụ; **chưa xác minh số quota Vercel còn lại**.
Không nâng gói, không thay Deployment Protection để kiểm.

Neon Dashboard: Free, $0/tháng, 1 GB storage/project, 100 compute hours, tối đa 2 CU, 10 branches.
Overview ghi 0,06 CU-giờ compute, 32,01 MB storage, 6,63 MB history, 0 kB transfer tại lúc xem;
history retention 6 giờ, hai branch. Đây là số Dashboard ở thời điểm kiểm, không bảo đảm cập nhật tức thì.
Quota QA và Production dùng chung project, không phải mỗi branch một hạn mức độc lập.
[Neon plans](https://neon.com/docs/introduction/plans) còn nêu 5 GB public transfer/project và
scale-to-zero sau 5 phút; retention ngắn không thay backup độc lập.

[Vercel Functions limits](https://vercel.com/docs/functions/limitations): Python bundle tối đa
500 MB giải nén, Hobby memory2 GB / 1 vCPU; request mặc định 4,5 MB, response không streaming 4,5 MB.
Ứng viên tự đặt maxDuration 60 giây; không dùng giới hạn plan 300 giây thay số cấu hình thực tế.
Build đã đo 278,44 MB trước tối ưu; output Lambda 61.709.942 byte là số đo khác.
CSV upload giới hạn 2 MiB / 5000 dòng trong app. Export dùng StreamingHttpResponse/iterator và bộ lọc
([csv_export.py](../finance/csv_export.py)); chưa kiểm streaming qua Vercel với dữ liệu lớn.
Không khẳng định export lớn hoặc báo cáo nhiều dữ liệu luôn dưới giới hạn platform.

## 4. Review và bằng chứng QA kế thừa

Đã rà diff settings/WSGI/middleware/build/ML downloader/snapshot/Demo/tests/docs:
PostgreSQL bắt buộc; TLS verify-full + certifi; secret tách scope; DEBUG False; CSRF/auth giữ nguyên;
schemeHTTPS chỉ ở entrypoint dành Vercel; exact hostname; dynamic no-store; static/inference tách biệt;
build không migrate, không fit classifier; ZIP/model hash khóa. Không có lỗi Production mới được
tái hiện để sửa code trong TASK 23. Đây là review có phạm vi, không chứng nhận/pentest toàn diện.

- Cùng 573định nghĩa Django: SQLite 564 pass / 9 skip; PostgreSQL 570 pass / 3 skip.
  Ba file SQLite concurrency chạy bổ sung 3/3. JS 44/44. Không cộng hai DB/tập con thành tổng mới.
- Nhóm 44 deploy/snapshot và 14 Demo cuối là các nhóm đã ghi, không chạy lại vì code không đổi.
- Preview login A/B, CSRF403, IDOR404, escapeHTML, private cache; group ownership/wallet ownership,
  idempotency/transaction/rollback đã có bằng chứng suite + HTTP/DB tại [biên bản22](vercel-qa-report.md).
- SQL dùng ORM và bind parameters/Identifier trong công cụ; không dựng SQL từ chuỗi nhập tùy ý.
  Chưa có lượt kiểm SQL injection end-to-end mới hoặc chứng nhận an toàn mọi điểm nhập.
- Preview đã kiểm thu–chi, ví/chuyển, nhóm300k chia150k, hoàn40k còn110k; không tính trùng.
- Mẫu 154 invocation đã có: cold/hot/prewarmed, peak 682 MB, duration tối đa 1503 ms. Dùng lại bằng chứng;
  chưa đo tải đồng thời cloud mới, tải lớn hoặc SLA. Các bài khóa hàng PG không thay load test cloud.
- UI cloud 1280×900/390×844 có đo overflow, menu mobile và ảnh; Tab một bước có bằng chứng.
  Shift+Tab/Enter/Back bị timeout công cụ, tắtJS/điện thoại thật/toàn bộ trang vẫn chưa xác minh.
  Không dùng launcher khác hoặc sửa CSS để bù lỗi công cụ.
- W005/W021 giữ có chủ ý: chưa xác nhận mọi subdomain/TLS/preload; không bật chỉ để hết warning.

Lượt mới thử đăng ký Preview bằng HTTP dừng ở Deployment Protection (HTTP200 nhưng không có
form password1): **chưa tới ứng dụng, không có tài khoản mới được tạo**. Không tạo automation bypass
mới. AuthenticationTests trong 573 đã kiểm password hash/yếu, đăng ký→login rõ ràng, không auto
tạo danh mục/giao dịch. Còn cần kiểm đăng ký hợp lệ/trùng/yếu và tài khoản mới trên Preview thật.

## 5. Environment và trình tự phát hành sau phê duyệt

| Biến thực tế | Production dự kiến |
|---|---|
| DJANGO_SETTINGS_MODULE | config.vercel |
| DJANGO_SECRET_KEY | Secret Production riêng tạo/nhập ẩn, không dùng QA, giữ ổn định qua deploy |
| DJANGO_ALLOWED_HOSTS | khoa-luan-tai-chinh-ca-nhan.vercel.app |
| DJANGO_CSRF_TRUSTED_ORIGINS | https://khoa-luan-tai-chinh-ca-nhan.vercel.app |
| DATABASE_URL | Pooled Production đã đối chiếu đúng branch/database, không phải qa-vercel-step22 |
| DJANGO_MODEL_RELEASE_TAG | inference-vi-en-v1 |
| DJANGO_MODEL_BUNDLE_SHA256 | 08884ddf9a7b90ed8ebd23cc96f0121dfde3c0342f300ce7e19e7d8e46f17eeb |
| DJANGO_MAINTENANCE_MODE | 1 trong kiểm tra bảo trì; sau đạt mới0 |
| DJANGO_MAINTENANCE_BYPASS_TOKEN | Khóa operator tạm hợp lệ nếu dùng cổng bảo trì hiện có |

Chưa tạo/đổi Production environment. Runtime Preview vẫn pooledQA; migration/backup dùng direct
đúng môi trường. URL/password chỉ nhập ẩn, không env pull/log/argv/Git. Không dùng Preview→Promote
đang trỏQA. Direct Production cần nhập riêng sau khi nguồn và quyền được xác nhận.

1. Chốt nguồn A/B/C, đích và các quyền tại mục 23.22. Đọc lại PR/HEAD/main/Live trước thao tác.
2. Kiểm quota và đăng ký Preview còn thiếu. Ngừng nguồn ghi nếu giữ dữ liệu cũ; backup mới nhất
   và restoreQA **mới/rỗng**, đối chiếu toàn hàng/counts/tổng thu–chi/ví/công nợ/ID/FK/hash/timestamp.
3. Nếu C: kiểm lại đích không có bảng người dùng; chạy plan, migrate0001–0017 một lần qua direct.
   Nếu A/B: diễn tập chuyển đổi đầy đủ rồi import đích mới/rỗng theo phương án riêng đã duyệt.
   Không `--fake`, không bỏ trigger/constraint, không reverse ledger migrations.
4. Environment Production riêng; migrate không nằm trong build/request. Kiểm system check,
   migrate --check, makemigrations --check --dry-run, constraints/sequence và model preflight.
5. Sau duyệt merge PR, deploy Production build mới đúngSHA/env (không promoteQA), giữ bảo trì.
   Xác minh Live/SHA/deploymentID/build/start, không migration chờ, CSS/JS hash và model không public.
6. Tài khoản Production kiểm thử **riêng được phép**, không chỉnh dữ liệu thật: login/quyền,
   Tổng quan, giao dịch/ví/chuyển/nhóm/CSV/thống kê, EN/VI ApplySave, forecast/demo/history/persistence.
   Dữ liệu giả phải phân biệt; tình huống cần dữ liệu giữ bằng chứngQA nếu không được phép tạo.
7. Sau đạt mới mode0/deploy, kiểm HTTPS/login khách200 và trang riêng đòi login. Theo dõi lỗi/quota;
   không mở ghi nếu đối chiếu hoặc kiểm quan trọng chưa đạt.

Các lệnh chuẩn bị (chỉ chạy trong process quản trị đã kiểm đích và được duyệt, không dán secret):

```powershell
python scripts/postgresql_snapshot.py --mode dry-run --expected-host '<PRODUCTION_DIRECT_HOST>' --expected-database '<DB_NAME>' --pg-bin '<PG18_7_BIN>' --ssl-root-cert '<TRUSTED_CA_FILE>' --output-directory '<NEW_PRIVATE_RECEIPT_DIRECTORY>'
# Nếu nguồn có dữ liệu: dùng --mode backup với thư mục mới, rồi --mode restore-qa theo tài liệu database.
# Inject VERCEL=1 / config.vercel / direct URL đã xác minh vào riêng process quản trị trước lệnh Django.
python manage.py migrate --plan --settings=config.vercel
python manage.py migrate --noinput --settings=config.vercel
python manage.py migrate --check --settings=config.vercel
python manage.py check --deploy --settings=config.vercel
```

Đây là hướng dẫn chưa thực thi Production. Không nhập directURL Production cho Vercel runtime.

## 6. Backup/rollback và credential

QA archive đã restore39 bảng vẫn giữ ngoài Git, xem [database](vercel-database-migration.md).
Backup Render17/11 giữ nguyên; chỉ đọc/hash, chưa chọn làm nguồn. Không xóa SQLite/model/archive.
Baseline cũ không được gọi là ổn định; rollback code phải tương thích schema mới.
Restore dữ liệu cần quyết định riêng, vào database mới rồi đối chiếu; dữ liệu sau snapshot có thể mất.
Không reverse0015/0016/0017 hoặc restore đè database đang ghi.

Inventory chỉ tên/metadata, không mở giá trị:

| Tệp local ngoài Git | Phân loại/quyết định |
|---|---|
| D:\POSTGRESQL QA\vercel-step22-20261212\vercel-qa-cookie.tmp | Cookie HTTP tạm cũ, không còn dùng; hướng dẫn dọn tay |
| D:\POSTGRESQL QA\vercel-step22-20261212\protected-login.tmp | HTML/lượt thử tạm, không còn dùng; dọn tay |
| D:\POSTGRESQL QA\vercel-step22-20261212\neon-preview-secrets.xml | DPAPI QA, còn cần để thử Preview; giữ riêng, không dùng Production |
| D:\POSTGRESQL QA\vercel-step22-20261212\qa-private.json | Credential cluster local ngoài Git, còn cần nếu mở lại QA; giữ ACL riêng, chưa xóa |
| D:\KHOA LUAN GITHUB\.env.local | CLI sinh, có thể chứa OIDC; giữ ignore, không đọc/in/đưa build; dọn sau khi hết nhu cầu CLI |
| Các database.dump/manifest/log/biên nhận trong thư mục backup/QA đã dẫn | Giữ backup/bằng chứng; manifest HMAC key là tệp riêng tư, không public |

Khóa automation cũ đã có biên nhận thu hồi, Authentication/Production giữ nguyên.
GET metadata mới trongTASK23: automation_bypass_count=0, khóa task22 không còn;
Vercel Authentication vẫn được cấu hình. Không sinh khóa thay thế để kiểm Preview.
Lệnh dọn tệp trước bị công cụ chặn; TASK 23 không lặp cách xóa khác để vượt chặn.
Người dùng có thể kiểm đúng hai tệp hết dùng rồi tự xóa từng tệp bằng Explorer hoặc:

```powershell
Get-Item -LiteralPath 'D:\POSTGRESQL QA\vercel-step22-20261212\vercel-qa-cookie.tmp','D:\POSTGRESQL QA\vercel-step22-20261212\protected-login.tmp' | Select-Object FullName,Length
# Chỉ sau khi tự xác nhận đúng hai tệp, không xóa cả thư mục:
Remove-Item -LiteralPath 'D:\POSTGRESQL QA\vercel-step22-20261212\vercel-qa-cookie.tmp','D:\POSTGRESQL QA\vercel-step22-20261212\protected-login.tmp'
```

Không coi credential cleanup là hoàn tất. QA PostgreSQL local đã dừng từTASK 22; Neon Preview vẫn chạy.

## 7. Trạng thái từng TASK 23

| Task | Trạng thái | Phạm vi |
|---|---|---|
| 23.01 | PASS | Git/remote/Live baseline khớp, sạch lúc bắt đầu |
| 23.02 | PASS | Review diff trong phạm vi; không phát hiện lỗi mới cần sửa code |
| 23.03 | PASS | Rà giới hạn, giữ phần thiếu bằng chứng; không tuyên bố mọi QA đạt |
| 23.04 | BLOCKED | Neon Free/usage đã xem; Vercel Hobby đạt, quota Functions còn lại chưa đọc được do timeout |
| 23.05 | PASS | Inventory và phân loại, không đọc giá trị; dọn tệp vẫn chưa xong |
| 23.06 | BLOCKED | SQLite/backup kiểm chỉ đọc; chưa chọn nguồn, Render trực tiếp chưa kiểm |
| 23.07 | PASS | Ba phương án và rủi ro, không tự chọn |
| 23.08 | PASS | Neon production public 0 bảng, chỉ đọc; chưa khởi tạo |
| 23.09 | PASS | Kế hoạch/lệnh C đã chuẩn bị; chưa chạy khi chưa duyệt |
| 23.10 | PASS | Kế hoạch A/B có backup/restore/đối chiếu; chưa import |
| 23.11 | PASS | Tách pooled/direct/QA/Production theo kế hoạch; chưa nhập ProductionURL |
| 23.12 | PASS | Đúng tên biến, kế hoạch secret riêng; chưa cấu hình Production |
| 23.13 | PASS | Profile/domain được rà; kiểm domain sau deploy còn chưa chạy |
| 23.14 | BLOCKED | EN/VI Preview đạt, chưa có Production build mới |
| 23.15 | PASS | Baseline/ứng viên/backup/scope/rollback đã ghi |
| 23.16 | BLOCKED | Đăng ký Preview mới gặp Deployment Protection; backend đã có bằng chứng |
| 23.17 | BLOCKED | Dùng UI mẫu đã có, toàn hệ thống/new empty states chưa kiểm hết |
| 23.18 | BLOCKED | Tab một bước có bằng chứng; phần bàn phím/JS/thiết bị thật còn thiếu |
| 23.19 | PASS | Review + bằng chứng cô lập/CSRF/escape/IDOR/session/cache đã có, không pentest toàn diện |
| 23.20 | PASS | Dùng mẫu request đã đo còn phù hợp; không loadtest/cam kết SLA |
| 23.21 | BLOCKED | Còn quyết định dữ liệu/quyền/các mục Preview cần khép |
| 23.22 | BLOCKED | Đang chờ một xác nhận gộp về nguồn/đích/migration/merge/deploy |
| 23.23 | NOT RUN | Chưa migrate/import Production |
| 23.24 | NOT RUN | Chưa merge/promote/deploy Production |
| 23.25 | NOT RUN | Chưa smoke bản Production mới |
| 23.26 | PASS | Kịch bản chuẩn bị, không tự nhận đã bấm giờ/tập dượt mới |
| 23.27 | PASS | Liên kết hồ sơ khoa học và giới hạn, không tái huấn luyện |
| 23.28 | PASS | Phần kiến trúc Vercel bổ sung, tách hiện trạngPreview/Production |
| 23.29 | BLOCKED | Key đã thu hồi, tệp tạm cần người dùng dọn; không xóa backup/dữ liệu |
| 23.30 | PASS | Báo cáo trạng thái hiện tại, chưa phải kết luận phát hành xong |

MASTER TASK 22: các mục Production BLOCKED/NOT RUN giữ nguyên, chưa có hành động để nâng trạng thái.
Chưa chạy lại suite vì code không đổi. Tài liệu kiến trúc/demo/ML được cập nhật theo đúng bằng chứng.

## 8. Điều cần chủ dữ liệu xác nhận một lần

Chọn A (chỉ rõ nguồn Render hoặc backup17/11), B (SQLite cũ2 tài khoản/0 giao dịch), hoặc C
(Production mới, không nhập cũ); xác nhận đích Neon branchproduction/neondb và quyền
migration/import theo phương án đã chọn, merge PR#1 sau kiểm cuối, deploy đúng bản được duyệt
vào domain hiện có. Không cần gửi URL/password/token trong câu trả lời. Sau quyết định này,
chỉ yêu cầu thao tác nhập ẩn/xác thực khi công cụ thực sự cần.
