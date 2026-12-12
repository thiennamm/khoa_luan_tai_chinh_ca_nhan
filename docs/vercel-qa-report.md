# QA Vercel — biên bản đang cập nhật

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
| pip check | Đạt | Không đổi pin |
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

## Lỗi tìm được

1. Demo dùng RAM cache qua POST→redirect GET không đảm bảo đa process: Vercel dùng DB session
   cho kết quả mô phỏng, fingerprint/thuật toán giữ nguyên; GET không tính.
2. SessionMiddleware không save 503: xóa kết quả Demo cũ và lưu session rõ ràng khi tính lỗi.
3. `/tmp` không tồn tại trên Windows offline check: dùng OS tempdir (/tmp trên Vercel Linux).
4. Vercel không cho branch env trước khi remote branch tồn tại: phải push nhánh đã review trước,
   không chuyển sang env Production để chữa lỗi.

## Chưa được coi là đạt

Chưa có Preview mới được kiểm HTTP/UI, bundle function Linux thật, inference/dự báo qua Preview,
persistence/cold start/redeploy. Chưa kiểm Production; không dùng Ready hoặc unit test thay bằng chứng này.
Chưa xác định nguồn dữ liệu thật/đối chiếu sau import thật. Chưa thử thiết bị vật lý/tải lớn.
