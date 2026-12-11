# PhishGuardVN — Hệ thống kiểm tra và báo cáo lừa đảo

Đồ án tốt nghiệp: prototype hỗ trợ kiểm tra SMS, URL khả nghi, báo cáo số điện thoại/URL/tài khoản ngân hàng, tra cứu báo cáo, lịch sử kiểm tra và quản trị người dùng, duyệt báo cáo, thống kê.

## Công nghệ và môi trường
Windows, Python 3.12, FastAPI, SQLite, scikit-learn, XGBoost, SHAP, HTML/CSS/JavaScript. Cài các thư viện theo requirements.txt; các nhánh nghiên cứu XLM-RoBERTa cần requirements_xlmr.txt và PyTorch phù hợp CPU/CUDA. Không cần MySQL hay môi trường ảo của tác giả.

## Tải và chạy trên Windows (PowerShell)
Cài Git, Git LFS và Python 3.12 trước khi thực hiện:
```powershell
git lfs install
git clone https://github.com/hansily14/PhishGuardVN_TD.git
cd PhishGuardVN_TD
git lfs pull
git lfs fsck
py -3.12 -m venv .venv312
.\.venv312\Scripts\python.exe -m pip install -r requirements.txt
.\.venv312\Scripts\python.exe -m uvicorn phishguard.api:app --host 127.0.0.1 --port 8000
```
Mở http://127.0.0.1:8000. Không dùng bản ZIP GitHub thay cho clone nếu chưa xác nhận các đối tượng LFS đã được tải. Nếu Git LFS báo lỗi dung lượng/băng thông, liên hệ tác giả để lấy tài nguyên được phép phân phối.

## Tài khoản và cơ sở dữ liệu
SQLite tự tạo instance/phishguard.db khi ứng dụng khởi tạo. Đăng ký User qua giao diện. Tạo Admin trong terminal khác tại thư mục gốc:
```powershell
.\.venv312\Scripts\python.exe -m phishguard.create_admin
```
Mật khẩu tối thiểu 10 ký tự; không công bố tài khoản mặc định. Xem [cơ sở dữ liệu và cấu hình](docs/DATABASE.md).

## Cấu trúc
| Đường dẫn | Nội dung |
|---|---|
| phishguard/ | API, engine, đặc trưng, xác thực, SQLite, huấn luyện |
| web/ | HTML, CSS, JavaScript |
| models/ | Mô hình triển khai, manifest và nhánh so sánh văn bản |
| data/ | SMS, manifest chia tập, dữ liệu gán nhãn |
| notebooks/ | Notebook huấn luyện và đánh giá |
| scripts/ | Kiểm tra, huấn luyện, xuất minh chứng |
| research_completion*/ | Nhánh nghiên cứu bổ sung |
| reports/ | Kết quả thực nghiệm đã lưu |
| tests/ | Kiểm thử |
| docs/ | Kiến trúc, API, dữ liệu và bàn giao |

## Dữ liệu và mô hình
- [Nguồn dữ liệu, vị trí và tái lập](docs/DATASET.md).
- [Danh mục mô hình và tài nguyên còn thiếu](docs/MODELS.md).
- [Checkpoint 430: tải optimizer.pt](models/text_comparison/trainer_runs/checkpoint-430/README.md).
- [API](docs/API.md), [kiến trúc](docs/KIEN_TRUC.md).

Engine web dùng TF-IDF + Logistic Regression nhị phân (Legitimate/Spam–Scam), XGBoost URL và các mô hình SE nhãn yếu. Các nhánh XLM-RoBERTa ba lớp và SE đa nhãn là nghiên cứu riêng, chưa tích hợp vào engine. Fusion hiện là proxy, alpha=1.0 trong manifest, không phải xác suất phishing đã được hiệu chuẩn trên tập ghép cặp gold. Không tuyên bố kết quả nghiên cứu ba lớp là kết quả của website.

## Huấn luyện và kiểm thử
Notebook chạy từ thư mục gốc hoặc notebooks/. Chỉ bật huấn luyện khi có dữ liệu gốc và đã sao lưu artifact; không chọn tham số trên Test. Xem DATASET.md.
```powershell
.\.venv312\Scripts\python.exe -m pip install -r requirements_xlmr.txt
```
Cài torch theo https://pytorch.org/get-started/locally/ nếu chạy nhánh XLM-RoBERTa. Các lệnh nghiên cứu tham khảo CHAY_1_KIEM_TRA.ps1, CHAY_2_HUAN_LUYEN.ps1, CHAY_3_TEST_SAU_KHI_CHOT.ps1. Lệnh huấn luyện có thể ghi đè kết quả nếu dùng cùng thư mục output; chỉ chạy trên bản sao.

```powershell
.\.venv312\Scripts\python.exe -m pytest -q
```
Xem [checklist bàn giao](docs/SUBMISSION.md). Kết quả cũ trong reports/ là minh chứng lưu trữ, không phải xác nhận bản clone hiện tại đã chạy thành công. Chỉ công bố trạng thái hoàn tất sau khi kiểm tra thực tế.

## Bảo mật
Prototype chạy localhost. Không commit mật khẩu, phiên đăng nhập, CSDL thật hoặc dữ liệu định danh cá nhân. Các URL mẫu có thể độc hại; không truy cập chúng bằng trình duyệt.
