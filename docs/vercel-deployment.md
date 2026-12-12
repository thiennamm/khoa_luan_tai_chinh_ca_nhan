# Triển khai native Django trên Vercel

Chỉ Preview QA được cho phép tại mốc này; chưa cutover dữ liệu thật hoặc merge main.
Giữ toàn bộ cấu hình Render làm tham chiếu, không chạy render-start trên Vercel.

Theo [hướng dẫn Django chính thức](https://vercel.com/docs/frameworks/full-stack/django),
Vercel nhận `manage.py`, hỗ trợ entrypoint và build hook trong pyproject, tự chạy
collectstatic và phục vụ static từ CDN. Không dùng legacy builder/api/index.py/rewrite catch-all.
CLI đang dùng 69.1.0, cài ngoài repository từ npm chính thức.

## Cấu hình

- `pyproject.toml`: Python >=3.13,<3.14; giữ 14 pin artifact gốc, thêm đúng ba pin PostgreSQL đã có.
- Entrypoint `config.vercel_wsgi:application`, settings `config.vercel`, bắt buộc VERCEL=1.
- Build `python scripts/build_vercel.py`: tải release, kiểm ZIP/manifest/model/runtime, system check.
  Không connect database, không migrate, không fit phân loại; native collectstatic chạy tiếp.
- `vercel.json`: framework django, Singapore sin1, maxDuration 60 giây. Cần đo bundle thật trước khi chốt.
- PostgreSQL pooled cho runtime: CONN_MAX_AGE=0, health check, connect timeout 10,
  disable server-side cursors và prepared statements; TLS verify-full/system CA.
- HTTPS được gán ở WSGI dành riêng cho Vercel HTTPS edge; không tin X-Forwarded-* của client.
  Không dùng entrypoint này để public HTTP trực tiếp. Local và Render giữ entrypoint riêng.
- Dynamic responses private/no-store, cả Vercel-CDN-Cache-Control. Session lưu database.
- Static `.vercel-static`; inference `.vercel-private/inference`, không public.
  CSV preview/receipt/phản hồi/idempotency đã nằm trong database; upload tạm OS temp (/tmp Linux).
- Demo dự báo trên Vercel lưu kết quả mô phỏng trong DB session qua POST, không dựa cache RAM qua redirect.
  GET không tính lại; không thêm forecast history cá nhân. Config fingerprint vẫn làm hết hiệu lực.

## Environment — không lưu giá trị bí mật trong Git

| Tên chính xác | Giá trị/nguồn |
|---|---|
| DJANGO_SETTINGS_MODULE | `config.vercel` |
| DJANGO_SECRET_KEY | `<RANDOM_SECRET_FOR_THIS_ENVIRONMENT>` |
| DJANGO_ALLOWED_HOSTS | Các hostname cụ thể của project, phân cách dấu phẩy |
| DJANGO_CSRF_TRUSTED_ORIGINS | Các HTTPS origin khớp hostname |
| DATABASE_URL | `<NEON_QA_POOLED_URL>` cho Preview, database production riêng sau khi duyệt |
| DJANGO_MODEL_RELEASE_TAG | `inference-vi-en-v1` |
| DJANGO_MODEL_BUNDLE_SHA256 | `08884ddf9a7b90ed8ebd23cc96f0121dfde3c0342f300ce7e19e7d8e46f17eeb` |
| GITHUB_ARTIFACT_TOKEN | Không cần với public Release; private chỉ token đọc Contents đúng repo |
| DJANGO_MAINTENANCE_MODE | `0` bình thường; `1` khi đã cấu hình khóa bảo trì hợp lệ |
| DJANGO_MAINTENANCE_BYPASS_TOKEN | `<TEMPORARY_OPERATOR_SECRET>` chỉ khi bảo trì |

VERCEL/VERCEL_ENV/VERCEL_URL/VERCEL_BRANCH_URL do nền tảng cấp, không lấy từ request.
Chỉ thêm host Preview chính xác có dạng hostname.vercel.app; không wildcard.
Required explicit hosts/origins vẫn được kiểm trước. Không dùng `vercel env pull` để đưa bí mật vào tài liệu.
Preview branch `vercel-step22` phải có env riêng; không dùng DATABASE_URL Production.
Migration chạy thủ công một lần qua direct QA URL đã xác minh trước deploy; không chạy khi import WSGI/build.

## Trình tự phát hành sau QA

1. Chốt nguồn/đích thật, ngừng nguồn ghi, backup mới và restore QA đối chiếu trước cutover.
2. Duyệt PR/commit. Tách env Preview/Production, kiểm hostname/CSRF/TLS và migrations.
3. Deploy Preview đúng nhánh; kiểm login/static/ML/dự báo/nghiệp vụ và persistence.
4. Chỉ Production sau xác nhận mới của chủ dữ liệu; không tự merge main hoặc dual-write.
5. Kiểm status, đăng nhập, quyền, số liệu, manifest model và logs đã lọc. Ready không phải QA PASS.

Hai warning `security.W005/W021` giữ có chủ ý: chưa xác nhận quyền/TLS tất cả subdomain
và chưa đăng ký preload; không bật includeSubdomains/preload chỉ để xóa warning.
[Giới hạn Functions](https://vercel.com/docs/functions/limitations): dung lượng/thời gian/quota
cần đối chiếu plan hiện tại; request/response lớn, đặc biệt xuất CSV/báo cáo, phải được kiểm thực tế.
Không tự mua Pro hoặc bỏ model để giảm dung lượng.
