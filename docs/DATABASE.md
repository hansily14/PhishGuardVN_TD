# Cơ sở dữ liệu và cấu hình

SQLite đi kèm Python, không cần cài máy chủ CSDL. Khi create_app chạy, phishguard/api.py gọi initialize(path) trong phishguard/database.py, tạo thư mục cha, bảng và chỉ mục. Mặc định: instance/phishguard.db. Schema chính thức nằm trong biến SCHEMA của database.py.

| Bảng | Nội dung |
|---|---|
| users | Tài khoản, mật khẩu băm, vai trò, trạng thái |
| sessions | Phiên, CSRF, thời hạn |
| reports | Báo cáo phone/url/bank_account, trạng thái duyệt |
| checks | Lịch sử kiểm tra, JSON kết quả |
| audit | Nhật ký thao tác |

Có thể khởi tạo DB trống thủ công:
```powershell
.\.venv312\Scripts\python.exe -c "from phishguard.database import initialize; initialize('instance/phishguard.db')"
```
Biến môi trường PHISHGUARD_DB cho phép đổi vị trí DB của API. Không cần cung cấp CSDL thật; tạo tài khoản demo bằng phishguard.create_admin và đăng ký User trên giao diện (mặc định dùng DB chuẩn).

Không đưa DB thật, file WAL/SHM, thông tin đăng nhập hoặc dữ liệu cá nhân lên repo. Cấu hình mô hình: models/manifest.json; thư viện: requirements.txt, requirements_xlmr.txt. Hướng dẫn chạy xem README chính.
