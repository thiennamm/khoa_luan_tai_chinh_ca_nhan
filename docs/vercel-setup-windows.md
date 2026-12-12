# Thao tác Windows

Mở PowerShell tại `D:\KHOA LUAN GITHUB`. Không dùng thư mục dự án cũ để thay thế.
Không chạy manage.py mặc định vào SQLite thật để chuẩn bị Preview.

```powershell
git status --short --branch
git log -1 --oneline
python --version
python -m pip check
# Sau khi kích hoạt môi trường Python 3.13 với đúng dependency:
python manage.py check --settings=config.vercel
```

Lệnh cuối chỉ chạy khi các environment bắt buộc đã được inject vào **process hiện tại**.
Django không tự đọc .env; không dán DATABASE_URL vào dòng lệnh/hội thoại.
Không chạy `neon init` mặc định vì có thể chọn branch production, tạo cấu hình Node và cài
thêm integration không cần cho Django. Project/branch đã được chọn trên Dashboard.

Vercel CLI 69.1.0 và npm được cài ngoài repository tại khu vực công cụ QA; npm archive từ
registry.npmjs.org đã kiểm SHA-512 integrity metadata. Không đổi Python/ML dependency.
Vercel login dùng device flow do chính người dùng xác thực; không copy token CLI vào Git.
`vercel link` có thể tạo .env.local chứa OIDC, phải giữ ignore và không đọc/in nội dung.

```powershell
vercel login
vercel link --project khoa-luan-tai-chinh-ca-nhan --scope thien-nam
# Push nhánh triển khai sau review; không push/merge main.
git push -u origin vercel-step22
# Biến riêng nhánh yêu cầu nhánh remote đã tồn tại.
# Dùng stdin/lời nhắc ẩn cho secret, KHÔNG --value '<SECRET>'.
vercel env add DATABASE_URL --environment preview --git-branch vercel-step22 --sensitive
vercel deploy --yes
```

Không `--prod`. Không đưa .vercel/.env.local/credentials hoặc cấu hình QA vào commit.
DB migration dùng direct URL qua process quản trị riêng đã xác minh; không lưu vào history.
Xem [database](vercel-database-migration.md) và [triển khai](vercel-deployment.md).

## Tự mở Preview QA

Mở URL Preview cuối trong [báo cáo](VERCEL_FINAL_REPORT.md). Đăng nhập Vercel có quyền
vào project nếu có Deployment Protection, rồi đăng nhập app bằng `qa_vercel_a` hoặc `qa_vercel_b`.
Sao chép mật khẩu QA vào clipboard trên máy; không gửi mật khẩu qua chat, Git hoặc ảnh:

```powershell
& 'D:\POSTGRESQL QA\vercel-step22-20261212\copy-qa-password.ps1' -Account a
# Đổi a thành b để dùng tài khoản thứ hai trong phiên riêng.
```

Helper, tài khoản và dữ liệu mô phỏng chỉ có trên máy/Neon QA, không phải tệp người đọc
GitHub tải được. Không dùng tài khoản thật trên Preview. Không đưa database QA này lên Production.
