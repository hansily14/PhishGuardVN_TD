# Dữ liệu nghiên cứu

## URL
Nguồn: [PhiUSIIL Phishing URL Dataset, UCI](https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset).
Tải ZIP gốc, lưu với tên `phiusiil+phishing+url+dataset.zip` trong thư mục `upload/` tại root. ZIP phải chứa `PhiUSIIL_Phishing_URL_Dataset.csv` ở root.
Nhãn gốc: 0 phishing, 1 legitimate; nội bộ 1 phishing. Manifest phân chia đã lưu tại `data/url_split_manifest.csv.gz`.

## SMS
Bộ Quality-Assured Vietnamese SMS Phishing Dataset, giấy phép được ghi trong tài liệu nguồn là CC BY 4.0. Xem [tác giả, mô tả và trích dẫn](SMS_SOURCE_README.md). Bản CSV dùng trong repo: `data/raw/full_dataset.csv` (Git LFS). Nhãn nguồn 0 hợp lệ, 1 spam/scam. Chưa xác minh URL Hugging Face gốc; tác giả cần bổ sung URL hoặc cung cấp ZIP gốc nếu cần tái lập từ nguồn.
Manifest chia tập: `data/sms_split_manifest.csv`.
Pipeline train_all yêu cầu `upload/vietnamese_sms_dataset.zip` chứa member `vietnamese_sms_dataset/full_dataset.csv`. Để tái lập đúng checksum, dùng ZIP gốc, không coi ZIP tự đóng gói là bản gốc.

## Gán nhãn bổ sung
- `data/social_engineering_700_v2.csv`: dữ liệu SE nhãn quy tắc.
- `data/reviewed/se_gold_labeled.csv`: dữ liệu SE đã rà soát theo tên tệp.
- `data/reviewed/text_3class_labeled.csv`: dữ liệu văn bản ba lớp.
- `data/reviewed/fusion_validation_candidates_NOT_GOLD.csv`: ứng viên ghép cặp, không coi là gold.
- `data/review_queue/`: tài liệu rà soát, không mặc nhiên coi là nhãn chuẩn.

## Tái lập
Kiểm tra quyền phân phối và ẩn danh dữ liệu trước khi chia sẻ. Không mở URL nghi vấn.
```powershell
git lfs pull
Get-FileHash .\upload\*.zip -Algorithm SHA256
```
So sánh với SHA256 trong models/manifest.json.
Để huấn luyện lại pipeline cơ sở trên bản sao (không ghi đè artifact nộp):
```powershell
.\.venv312\Scripts\python.exe -m phishguard.training --input-dir upload --output-dir reproduction_output
```
Notebook URL tuần 5 dùng upload/ mặc định; chỉ bật RUN_TRAINING khi muốn huấn luyện. Có thể đặt biến môi trường PHISHGUARD_DATA_DIR sang thư mục chứa hai ZIP. Không dùng Test để chọn mô hình, ngưỡng hay alpha.
