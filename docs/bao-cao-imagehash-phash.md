# Báo cáo tìm hiểu ImageHash và lý do chọn pHash

## 1. ImageHash là gì?

ImageHash là thư viện Python hỗ trợ tạo mã băm tri giác (*perceptual hash*) cho hình ảnh. Thư viện cung cấp nhiều thuật toán, trong đó có aHash, dHash và pHash. Các mã này được thiết kế để hỗ trợ so sánh mức độ tương đồng về hình ảnh. [Tài liệu ImageHash](https://github.com/JohannesBuchner/imagehash)

Khác với mã băm tri giác, SHA-256 dùng nội dung byte của tệp để tạo mã băm. Vì vậy, khi cùng một ảnh được nén hoặc lưu lại thành tệp có nội dung byte khác, SHA-256 thường thay đổi, dù hai ảnh vẫn nhìn rất giống nhau. Trong PoC, nhóm dùng SHA-256 để tìm các tệp giống hệt nhau và dùng pHash để tìm các ảnh có khả năng gần trùng về nội dung.

Với pHash, nhóm so sánh hai mã bằng **khoảng cách Hamming**, tức số bit khác nhau giữa hai mã. Khoảng cách càng nhỏ cho thấy hai mã càng giống nhau; nhóm dùng một ngưỡng để xác định các cặp cần xem là gần trùng. Tuy nhiên, khoảng cách nhỏ không bảo đảm hai ảnh là cùng một khung hình, nên kết quả cần được kiểm chứng.

## 2. Vì sao nhóm chọn pHash?

1. **Dựa trên cấu trúc tổng thể của ảnh.** pHash sử dụng biến đổi cosine rời rạc (DCT) và các thành phần tần số thấp để tạo mã. Với cấu hình mặc định của ImageHash, vùng 8 × 8 hệ số được dùng để tạo mã 64 bit.
2. **Phù hợp để tìm một số dạng ảnh gần trùng.** Phương pháp có thể nhận diện ảnh sau những thay đổi như đổi kích thước hoặc nén lại. Mức độ ổn định cần được kiểm tra trên chính dữ liệu và các biến đổi của nhóm.
3. **Gọn và dễ so sánh.** Mã băm ngắn, có thể so sánh bằng khoảng cách Hamming, phù hợp với phạm vi khoảng 80–120 ảnh và môi trường Python chạy trên CPU của PoC.
4. **Bổ sung cho SHA-256.** SHA-256 tìm các tệp giống hệt nhau, còn pHash giúp tìm thêm các ảnh có nội dung gần giống dù tệp đã thay đổi.

Không nên khẳng định pHash luôn tốt nhất, luôn giữ nguyên mã sau chỉnh sửa hoặc luôn giảm mạnh số trường hợp báo nhầm so với các thuật toán khác. Hiệu quả phụ thuộc vào dữ liệu, loại biến đổi và ngưỡng lựa chọn. Một nghiên cứu so sánh các phương pháp cũng cho thấy kết quả thay đổi theo điều kiện thử nghiệm. [Nghiên cứu so sánh các phương pháp](https://www.mdpi.com/2079-9292/15/7/1493)

## 3. Cách kiểm chứng trong PoC

- Chuẩn bị khoảng 12 cặp để chọn ngưỡng và 24–36 cặp để kiểm tra, gồm cặp trùng, gần trùng và khác ảnh nhưng giống cảnh. Giữ ảnh gốc cùng các phiên bản của nó trong cùng một phần chia.
- Thử các ngưỡng Hamming 4, 8 và 12 trên tập chọn ngưỡng. Chọn ngưỡng có F1 cao nhất; nếu bằng nhau thì chọn ngưỡng nhỏ hơn. Cố định ngưỡng trước khi đánh giá tập kiểm tra.
- Trên cùng tập kiểm tra, báo số cặp tìm đúng, báo nhầm, bỏ sót, precision và recall của SHA-256 và pHash; kèm số cặp của mỗi nhóm nhãn.
- Xem trực tiếp ít nhất một trường hợp lỗi và kiểm tra các nhóm có nhãn cảnh mâu thuẫn. Kết luận trong phạm vi kho ảnh đã lấy mẫu.

## 4. Lời trình bày ngắn

> Nhóm chọn pHash vì phương pháp này dùng biến đổi DCT để tạo mã dựa trên cấu trúc tổng thể của ảnh. Nhờ đó, pHash có thể phát hiện các ảnh gần trùng ngay cả khi chúng được đổi kích thước hoặc nén lại. Mã băm nhỏ và có thể so sánh nhanh bằng khoảng cách Hamming, phù hợp với PoC chạy trên CPU. Nhóm sẽ chọn ngưỡng và đánh giá các trường hợp gộp nhầm, bỏ sót trên tập ảnh kiểm chứng.
