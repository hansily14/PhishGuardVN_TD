# Danh mục mô hình

## Mô hình triển khai
Engine sử dụng models/manifest.json, url_model.json, text_model.joblib, se_models.joblib và url_background.joblib. url_model.joblib là artifact bổ sung. Cần tải đối tượng Git LFS thực tế trước khi chạy; file pointer không phải trọng số.

## Nhánh nghiên cứu
- models/text_comparison/xlmr_binary/: XLM-RoBERTa nhị phân.
- models/text_comparison/trainer_runs/checkpoint-430/: checkpoint; [optimizer tải riêng](../models/text_comparison/trainer_runs/checkpoint-430/README.md). Cần kiểm tra các file cấu hình, tokenizer và trainer_state nếu tiếp tục huấn luyện.
- research_completion/text_3class/model/: mô hình ba lớp.
- research_completion_weighted/text_3class/model/: mô hình ba lớp weighted.
- research_completion_se/se_multilabel/model/: mô hình SE đa nhãn.

Ba thư mục research_completion hiện chưa xác nhận có trọng số model.safetensors tải được. Tác giả cần bổ sung trọng số thật từ máy gốc qua Git LFS hoặc cung cấp đường dẫn tải có quyền truy cập. Không thay bằng mô hình khác. Các checkpoint trung gian và optimizer lớn có thể lưu riêng, kèm hướng dẫn vị trí. Không cần cho engine hiện tại.

Kết quả nghiên cứu lưu trong research_completion*/reports/. Báo cáo weighted ba lớp ghi nhận Test macro-F1 0.5863, Recall phishing/scam 0 trên 3 mẫu; SE Test micro-F1 0.4818, macro-F1 0.1799. Đây là kết quả lưu, không phải kiểm thử mới. Không diễn giải là mô hình đã tích hợp web.

Kiểm tra Git LFS: git lfs ls-files; git lfs pull; git lfs fsck. Kiểm tra hạn mức trước khi upload/download.
