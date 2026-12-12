# Triển khai native Django trên Vercel

Chỉ Preview QA được cho phép tại mốc này; chưa cutover dữ liệu thật hoặc merge main.
Giữ toàn bộ cấu hình Render làm tham chiếu, không chạy render-start trên Vercel.

Theo [hướng dẫn Django chính thức](https://vercel.com/docs/frameworks/full-stack/django),
Vercel nhận `manage.py`, hỗ trợ entrypoint và build hook trong pyproject, tự chạy
collectstatic và phục vụ static từ CDN. Không dùng legacy builder/api/index.py/rewrite catch-all.
CLI đang dùng 69.1.0, cài ngoài repository từ npm chính thức.

## Cấu hình

- `pyproject.toml`: Python >=3.13,<3.14; giữ 14 pin artifact gốc, thêm ba pin PostgreSQL đã có
  và `certifi==2026.11.20` cung cấp CA tin cậy riêng cho libpq. Không đổi requirements gốc.
- Entrypoint `config.vercel_wsgi:application`, settings `config.vercel`, bắt buộc VERCEL=1.
- Build `python scripts/build_vercel.py`: tải release, kiểm ZIP/manifest/model/runtime, system check.
  Không connect database, không migrate, không fit phân loại; native collectstatic chạy tiếp.
- `vercel.json`: framework django, Singapore sin1, maxDuration 60 giây. Build đã đo bundle thật;
  xem hai loại số đo và giới hạn trong biên bản QA.
- PostgreSQL pooled cho runtime: CONN_MAX_AGE=0, health check, connect timeout 10,
  disable server-side cursors và prepared statements; TLS verify-full với `certifi.where()`.
  System CA của libpq trên function đã gây certificate verify failed; không chữa bằng sslmode=require.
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

## Preview đã kiểm

[Preview QA](https://khoa-luan-tai-chinh-ca-nhan-iy0zi8z88-thien-nam.vercel.app),
[deployment](https://vercel.com/thien-nam/khoa-luan-tai-chinh-ca-nhan/brWoju5FnXJcbU3PxW8tLWb1yraw).
SHA ứng dụng `0e7e1ef9de0a82a7a1c659537d715e83bc38f8a6`, READY, môi trường Preview.
Đăng nhập HTTP hai tài khoản, CSS, giao dịch, ví/chuyển nội bộ, nhóm/hoàn trả/thông báo,
CSV, EN/VI và dự báo đã kiểm bằng dữ liệu QA. Đã xem UI cloud desktop/mobile;
phạm vi bàn phím/tắt JavaScript và các giới hạn vẫn ghi riêng trong biên bản.
Preview có Vercel Authentication: người xem cần đăng nhập Vercel có quyền, sau đó đăng nhập app QA.
Không tắt Deployment Protection để làm public. Không dùng link Preview như domain Production.
Vercel curl đã tự tạo một automation bypass phục vụ HTTP QA; phải thu hồi đúng khóa tạm sau kiểm,
giữ Vercel Authentication và không đụng các phương thức bảo vệ khác.

Bản cuối sửa hướng dẫn Demo: **ef9516c6934f0801b43f48e85eb372c6ed88892d**, READY tại
[Preview cuối](https://khoa-luan-tai-chinh-ca-nhan-pdhd7gs2u-thien-nam.vercel.app),
[deployment cuối](https://vercel.com/thien-nam/khoa-luan-tai-chinh-ca-nhan/81SoUTGZgTHmeRdUhmibW8MmNhYG).
Đã đăng nhập lại hai tài khoản, kiểm route/CSS/Demo và đối chiếu toàn bộ hàng finance giữ nguyên
qua redeploy. Khóa automation tạm đã thu hồi, Vercel Authentication giữ nguyên.
Nhánh có [draft PR #1](https://github.com/thiennamm/khoa_luan_tai_chinh_ca_nhan/pull/1), chưa merge.
