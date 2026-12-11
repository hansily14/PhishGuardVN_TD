# Checklist bàn giao

- [x] Repository public, có README, mã nguồn, tài liệu.
- [x] Có schema SQLite trong database.py, tự khởi tạo.
- [x] Có danh sách thư viện và hướng dẫn cài đặt.
- [x] Có nguồn URL và bản CSV SMS; cần bổ sung URL nguồn SMS/ZIP gốc nếu tái lập đầy đủ.
- [ ] Xác minh các trọng số nghiên cứu còn thiếu, quyền truy cập Google Drive, hạn mức LFS.
- [ ] Clone sạch, git lfs pull và git lfs fsck thành công.
- [ ] Cài Python 3.12 và requirements thành công.
- [ ] Chạy python -m pytest -q và lưu log thực tế.
- [ ] Khởi động API, đăng ký User, tạo Admin, kiểm tra SMS/URL và báo cáo.
- [ ] Kiểm tra quyền User/Admin, tra cứu và lịch sử.
- [ ] So khớp báo cáo với mô hình thực sự triển khai và kết quả nghiên cứu riêng.

Chỉ đánh dấu hoàn thành khi có minh chứng mới. Không dùng log cũ để xác nhận bản clone hiện tại. Không chạy lại huấn luyện trên artifact nộp; giữ bản gốc để đối chiếu.
