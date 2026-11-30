# Chạy so sánh ảnh

Từ thư mục dự án, dùng Python 3.11 trở lên:

```powershell
python -m pip install -r requirements.txt
python so_sanh_anh.py
```

Mặc định chương trình đọc `data/images` và `data_manifest.csv`, ghi CSV vào `ket_qua`. Có thể thay đổi đường dẫn và ngưỡng:

```powershell
python so_sanh_anh.py --input data/images --manifest data_manifest.csv --output ket_qua --threshold 8
```

Chương trình nối ảnh với `sample_id` bằng checksum SHA-256 trong manifest, chỉ chọn dòng có `rights_status=allowed` và `role` khác `excluded`. Chương trình dừng nếu không tìm thấy ảnh được chọn hoặc checksum/mã mẫu bị trùng trong các dòng được chọn; cách nối theo checksum hiện yêu cầu mỗi checksum ứng với một mẫu và một tệp. Cần bổ sung đường dẫn tệp rõ ràng trong manifest và sửa cách nối nếu bộ dữ liệu sau này có các bản sao byte giống hệt nhau.

`anh_va_nhom.csv` chứa mã mẫu, đường dẫn tương đối, hai mã băm, nhóm và ảnh đại diện. `so_sanh_cap.csv` chứa toàn bộ cặp, khoảng cách Hamming và kết quả so sánh. Các tệp kết quả sẽ bị ghi đè khi chạy lại cùng thư mục đầu ra; ảnh gốc không bị sửa.

Ảnh được duyệt theo `sample_id`. pHash đưa ảnh vào nhóm có ảnh đại diện gần nhất trong ngưỡng, nếu hòa chọn nhóm tạo trước; không có nhóm phù hợp thì tạo nhóm mới. Việc một cặp nằm trong ngưỡng khác với việc cặp đó cùng nhóm vì thuật toán so từng ảnh với đại diện. Nhóm chỉ là ước lượng, không mặc định là cảnh độc lập.

Ngưỡng 8 là ngưỡng thử, cần chọn bằng tập hiệu chỉnh và đánh giá trên tập kiểm tra riêng. Chương trình chưa tính precision, recall, F1 hoặc độ phủ theo cảnh vì cần nhãn chuẩn và thông tin cảnh được xác minh.

## Kiểm chứng các cặp

Sau khi chạy so sánh, chạy `python kiem_chung.py prepare` để tạo `ket_qua/cap_kiem_chung.csv`. Mở từng cặp theo `path_1`, `path_2` trong `data/images`, điền `near_duplicate` là `true` nếu cùng ảnh hoặc gần như cùng khung hình; điền `false` nếu khác ảnh. Có thể ghi giải thích vào `note`. Tập được chọn theo các khoảng khoảng cách Hamming, không phải mẫu ngẫu nhiên đại diện; giữ nguyên cột `split`. Các nhóm chuyến theo manifest được chia tách giữa hai tập, nhưng vẫn cần kiểm tra các ảnh liên quan không bị lọt qua nhóm khác.

Sau khi gán đủ 36 nhãn, chạy:

```powershell
python kiem_chung.py evaluate
```

Chương trình thử ngưỡng 4, 8, 12 trên 12 cặp hiệu chỉnh, chọn F1 cao nhất (nếu bằng nhau chọn ngưỡng nhỏ hơn) và đánh giá SHA-256 cùng pHash trên 24 cặp kiểm tra. Kết quả lưu tại `ket_qua/danh_gia.csv`. Khi không có cặp dự đoán dương hoặc cặp dương thực tế, chương trình quy ước chỉ số tương ứng bằng 0; mỗi tập vẫn phải chứa cả hai nhãn.

Sau đó chạy lại `python so_sanh_anh.py --threshold NGUONG_DA_CHON`, thay `NGUONG_DA_CHON` bằng số được in ra, để cập nhật các nhóm theo ngưỡng đã chọn. Lệnh này ghi đè hai CSV so sánh và nhóm, không ghi đè danh sách cặp hoặc bảng đánh giá.

Nếu cần tạo lại danh sách, trước tiên tự lưu hoặc đổi tên file cặp hiện có, sau đó chạy `python kiem_chung.py prepare`. Lệnh sẽ không ghi đè file cặp đã tồn tại.
