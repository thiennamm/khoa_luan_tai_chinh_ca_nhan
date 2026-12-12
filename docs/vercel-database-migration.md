# Database và chuyển dữ liệu

Ngày 12/12/2026 người dùng chọn **chỉ Preview bằng dữ liệu QA**. Nguồn dữ liệu thật chưa chốt.
Không import SQLite rỗng và không tự chọn PostgreSQL backup cũ theo số dòng.
Không sửa Render/Neon production hoặc database local thật.

## Môi trường đã chuẩn bị

- PostgreSQL 18.6 QA mới, cluster riêng ngoài Git, chỉ listen 127.0.0.1:55432.
- Neon Free project có sẵn ở Singapore, PostgreSQL 18; branch `qa-vercel-step22` riêng.
- Direct URL cho quản trị/migrate; pooled URL chỉ cho runtime Preview. URL nhập ẩn, lưu DPAPI ngoài Git.
- Migration 0001–0017 giữ nguyên. Upgrade rỗng đến 0017 và makemigrations check đã đạt trên QA.
  0008 dùng guard SQLite, 0009 cài trigger PostgreSQL; không bỏ trigger để nhập dữ liệu.
  0015 thêm wallet nullable nên không biến giao dịch cũ thành thu nhập; 0016/17 giữ FK/unique/check.
  Schema/ràng buộc/nghiệp vụ được kiểm thêm bằng hồi quy PostgreSQL; không coi compile SQL là chạy DB.
- Thời điểm kiểm TLS Neon dùng libpq ssl_in_use và verify-full; pg_stat_ssl backend có thể false
  do proxy. Không tắt TLS/certificate validation để vượt kiểm.

## Công cụ

`scripts/backup_postgresql.ps1` giữ nguyên hợp đồng Render, chỉ dùng với đúng Render URL.
`scripts/postgresql_snapshot.py` bổ sung nguồn PostgreSQL direct nói chung:

```powershell
# Các tên/host dưới đây là placeholder không bí mật. URL chỉ nhập tại lời nhắc ẩn.
python scripts/postgresql_snapshot.py --mode dry-run --expected-host '<EXACT_DIRECT_HOST>' --expected-database '<DB_NAME>' --pg-bin '<POSTGRESQL_18_BIN>' --output-directory '<NEW_PRIVATE_DIRECTORY_OUTSIDE_REPO>'
python scripts/postgresql_snapshot.py --mode backup --expected-host '<EXACT_DIRECT_HOST>' --expected-database '<DB_NAME>' --pg-bin '<POSTGRESQL_18_BIN>' --output-directory '<NEW_PRIVATE_BACKUP_DIRECTORY>'
python scripts/postgresql_snapshot.py --mode restore-qa --expected-host 127.0.0.1 --expected-database qa_restore --pg-bin '<POSTGRESQL_18_BIN>' --manifest '<BACKUP_DIRECTORY>\manifest.json' --output-directory '<NEW_PRIVATE_RESTORE_RECEIPT_DIRECTORY>'
```

Tạo database QA **mới/rỗng** trước, kiểm đúng cluster/port. Restore chỉ cho loopback và tên qa_*;
không có chế độ restore cloud/production trong công cụ. Dừng nếu đích có bất kỳ bảng người dùng.
Dump dùng exported repeatable-read snapshot; archive custom, pg_restore --list và SHA-256.
Passfile tạm ngoài Git được xóa trong finally, không đưa URL/password vào argv hay log.
Chỉ archive đã kiểm mới đổi từ .partial thành database.dump. Lỗi không tự retry POST/restore.
Restore --single-transaction --exit-on-error --no-owner --no-privileges, không --clean/--create.
So sánh counts và HMAC toàn bộ hàng từng bảng (ID/FK/password hash/timestamp/Decimal/Unicode);
manifest/key riêng tư không đưa Git. Archive đọc được **không đồng nghĩa** restore thành công.
Sequence/constraint/trigger và bất biến tổng tiền/số dư cần đối chiếu riêng sau restore.

### Diễn tập thực tế với dữ liệu mô phỏng Neon QA

Archive cuối: `D:\POSTGRESQL QA\vercel-step22-20261212\neon-qa-snapshot-pg187\database.dump`,
**164.226 byte**, SHA-256 `40406a9b3e8ca0324f41ba9dd8086a7ac5631cda81c0511cdf5487753fc90b61`.
Manifest/HMAC key và chứng cứ riêng ngoài Git. Không phải backup dữ liệu thật/Production.
Restore vào database mới `qa_neon_restore_step22c`, cluster loopback QA đã xác minh.
**39 bảng khớp toàn bộ hàng**, 17 finance migrations, 435 constraint, 2 trigger người dùng,
0 FK chưa validate; 33 sequence kiểm tra, không sequence nào cấp ID tiếp theo <= MAX(id).
HMAC bao gồm ID/FK/hash mật khẩu QA/timestamps/Decimal/Unicode; không in hàng dữ liệu.
Các thao tác thử tiếp trên Preview xảy ra **sau** snapshot: không mong database QA hiện tại còn
khớp snapshot theo số dòng. Archive giữ nguyên.

Lỗi đã xử lý trong diễn tập:

- Windows libpq cần CA bundle rõ ràng: công cụ có `--ssl-root-cert '<TRUSTED_CA_FILE>'`,
  vẫn verify-full. Không đưa mật khẩu/URL vào tham số.
- pg_dump 18.6 cũ xuất metadata nội bộ `pg_attver` từ server đã vá, khiến restore vào 18.6
  thất bại, transaction rollback về 0 bảng. Không sửa archive hoặc loại constraint.
  Dùng **pg_dump/pg_restore 18.7** tạo archive mới đã restore đạt; giữ archive cũ/lượt lỗi.
  [PostgreSQL 18.7 release notes](https://www.postgresql.org/docs/18/release-18-7.html)
  và [pg_attribute](https://www.postgresql.org/docs/current/catalog-pg-attribute.html) mô tả
  attribute versioning. Client cũ cùng major vẫn có thể chưa tương thích bản vá mới.
- So sánh ban đầu dùng biểu diễn timestamp theo timezone server: local +07 khác Neon UTC.
  Đã chuẩn hóa session đọc sang UTC; đối chiếu lại bản restore có sẵn bằng SELECT,
  không restore đè, sau đó 39 bảng khớp. Không đổi timestamp trong dữ liệu.

Client portable 18.7-4 tải từ [EDB chính thức](https://www.enterprisedb.com/download-postgresql-binaries),
SHA ZIP khớp [checksum nhà phát hành](https://get.enterprisedb.com/postgresql/postgresql-18.7-4-windows-x64-binaries.zip.sha256)
`c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347`;
pg_dump.exe Authenticode **Valid**, EnterpriseDB Corporation. Không tạo Windows service,
không thay cluster/server 18.6 đang dùng. Binary/cert/log/cluster không đưa Git.
Backup Render lịch sử 17/11 cũng đã kiểm SHA đã ghi và pg_restore --list exit 0;
không restore/import nó hoặc chọn làm nguồn dữ liệu thật hiện tại.

## Cutover thật — chưa thực hiện

1. Chủ dữ liệu xác nhận nguồn duy nhất và đích mới. Đánh giá dữ liệu phân kỳ trước merge/import.
2. Dừng nguồn ghi; backup nhất quán sát giờ chuyển, giữ bản cũ, SHA + restore QA đối chiếu.
3. Nếu nguồn PostgreSQL: ưu tiên backup/restore vào đích rỗng, giữ PK/FK/hash/timestamp/sequence.
4. Nếu nguồn SQLite có dữ liệu: cần diễn tập riêng serialization natural keys contenttypes/permissions,
   raw fixture không chạy signal thay đổi coverage/forecast; từ chối đích không rỗng. **Chưa có bằng chứng
   nguồn SQLite này có dữ liệu, chưa chạy chuyển đổi và không dùng loaddata tùy tiện.**
5. Xác minh toàn bộ bảng, migration, constraints, sequences, tổng thu/chi, ví, chuyển tiền/công nợ.
6. Deploy và mở một nguồn ghi. Rollback mã khác restore dữ liệu; không reverse 0015/16/17 để cứu dữ liệu.

Gói Free có quota/restore window hữu hạn. Xem [Neon plans](https://neon.com/docs/introduction/plans)
và kiểm Dashboard trước cutover; không coi retention 6 giờ là backup độc lập lâu dài.
