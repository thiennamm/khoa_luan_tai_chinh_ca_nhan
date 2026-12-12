# ML inference trên Vercel

Không huấn luyện hoặc thay model/split/seed. Hai pipeline TF-IDF char_wb + LinearSVC
được tải bằng joblib sau khi kiểm byte/hash; decision score không phải xác suất.

Release nguồn: [inference-vi-en-v1](https://github.com/thiennamm/khoa_luan_tai_chinh_ca_nhan/releases/tag/inference-vi-en-v1).
Asset `inference-vi-en-v1.zip`, 4.081.000 byte; SHA ZIP đã khóa trong tài liệu triển khai.

| Artifact | SHA-256 |
|---|---|
| EN | `362328789e3c35923896ae8c639da2a40065a01950b67edf36e02e2c5174e345` |
| VI | `19709b38d0dfc0ffc4ced3ae94c7e27e3a7ec77bac8a781dd497a70e34a26f55` |

ZIP chỉ có en/model.joblib, en/metadata.json, vi/model.joblib, vi/metadata.json,
vi/artifact-manifest.json, requirements.txt, bundle-manifest.json. Không dataset/SQLite/token.
Build tải public asset qua GitHub API, chọn đúng tag/name/state/size; không tin URL tùy ý từ metadata.
Giữ chống redirect lạ, token không đi sang CDN, zip slip/symlink/duplicate/size limit và hash manifest.
Render vẫn yêu cầu token như hợp đồng cũ; Vercel adapter cho phép anonymous rõ ràng.
Không tải model mỗi HTTP request; loader cache process nhưng vẫn kiểm hash trước sử dụng.

Linux CPython 3.13 wheels tải đủ đúng pin. 19 wheels (gồm cả Waitress/WhiteNoise của kiểm Render)
giải nén 287.001.993 byte. Đây **không phải** số đo function bundle.
Build Vercel chạy EN/VI preflight thật trên Linux Python **3.13.18**, đúng các pin artifact.
Log đo **278,44 MB trước tối ưu tự động**; output Lambda triển khai được API báo
**61.709.942 byte**. Hai số thuộc hai bước đo khác nhau; không gọi wheel size là function size.
Không tự xóa thư viện ML hoặc model để giảm dung lượng. pyproject không yêu cầu Waitress/WhiteNoise;
bổ sung certifi chỉ phục vụ CA TLS, không thuộc manifest huấn luyện gốc.

Preflight Windows Python 3.13.16 đã tải đúng cả EN/VI, không fit. Ví dụ thật:

| VI | Nhãn | EN | Nhãn |
|---|---|---|---|
| Ăn sáng | Restaurants | Grocery shopping | Groceries |
| Đổ xăng | Healthcare | Uber ride | Restaurants |
| Mua thuốc | Healthcare | Coffee | Restaurants |
| Thanh toán tiền điện | Utilities | Electricity bill | Transportation |
| Mua quần áo | Shopping | Pharmacy | Healthcare |

Kết quả chưa phù hợp nghĩa ở một số câu được giữ nguyên, không đổi hash hoặc ép nhãn.
Người dùng kiểm, Apply rồi Lưu; phản hồi phản ánh lựa chọn, không là ground truth.
Đo warm inference trên Windows khoảng 5–22 ms, cold load theo process khoảng 0,8–7,6 giây
trong môi trường đang chạy test song song; không đại diện latency Vercel.

Demo 48 tháng: mean3, 7.802.124 VND; MAE validation mean3 khoảng 313.373,83 VND.
Ridge được chạy/so sánh nhưng không được chọn. Dữ liệu mô phỏng, không phải kết quả người dùng
hoặc MAE đối chiếu thực tế. Thuật toán/config chọn phương pháp giữ nguyên.

Trên Preview SHA 0e7e1ef: VI `[Mô phỏng QA] Đóng học phí` → **Education** → Giáo dục;
EN `Grocery shopping` → **Groceries** → Đi chợ & siêu thị. Đã Apply rồi Lưu riêng từng câu.
Một lượt kiểm trực tiếp count database xác minh yêu cầu gợi ý và Apply chưa tạo giao dịch/phản hồi;
chỉ Save mới tạo. Receipt nháp được revoke sau kiểm. Đây không phải đánh giá model mới.
Demo POST→redirect GET trên Preview: **7.802.124 VND**, mean3; lượt HTTP gồm redirect khoảng
1,782 giây, không phải benchmark cold start. Dự báo cá nhân QA 3 tháng: **6.233.333 VND**.
