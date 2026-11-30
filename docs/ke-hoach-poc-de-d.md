# Kế hoạch PoC đề D · Độ phủ và ảnh trùng

**Thời lượng** 120 phút · **Nhóm** 4 người · **Phạm vi** khoảng 80–120 ảnh · **Môi trường** Python chạy trên CPU.

## Mục tiêu

Trả lời hai câu hỏi trên cùng một kho ảnh. Có bao nhiêu ảnh trùng tệp hoặc gần trùng về nội dung? Những nhóm cảnh nào có ít hoặc không có ảnh đại diện sau khi gộp trùng?

Dùng **SHA-256** làm đối chứng để nhận diện các tệp giống hệt nhau. Dùng **pHash** để nhận diện cả những ảnh có thể đã được đổi kích thước hoặc nén lại. Khoảng cách Hamming đếm số bit khác nhau giữa hai mã pHash. Đây là cơ sở để đặt ngưỡng tìm cặp gần trùng và kiểm tra các trường hợp gộp nhầm. [Tài liệu ImageHash](https://github.com/JohannesBuchner/imagehash), [hướng dẫn tìm ảnh trùng của imagededup](https://github.com/idealo/imagededup/blob/master/mkdocs/docs/user_guide/finding_duplicates.md)

## Phân công

| Thành viên | Phụ trách | Bàn giao |
|---|---|---|
| **Nguyễn Văn Bảo (@baobao201 · 2A202603104) · Dữ liệu** | Chọn một kho ảnh hợp lệ đã có từ buổi trước. Lập danh sách ảnh, ghi nguồn và điều khoản sử dụng. Chốt tiêu chí gán nhãn cảnh với người 4. | Đến phút 30 có danh sách ảnh và nhãn cảnh sơ bộ. Bàn giao `manifest.csv` với `image_id`, `path`, `scenario`, `source` và `license`, kèm cách lấy mẫu và giới hạn. |
| **Hồ Trung Kiên (@TrungKien0905 · 2A202603090) · Triển khai** | Đọc tài liệu ImageHash. Viết mã tính SHA-256, pHash và khoảng cách Hamming. Tạo nhóm ảnh cho từng phương pháp và xuất mã ảnh đại diện. | Đến phút 30 chạy thử trên vài ảnh. Đến phút 70 bàn giao script, hướng dẫn chạy và CSV chứa kết quả so cặp, khoảng cách Hamming, mã nhóm và mã ảnh đại diện. |
| **Nguyễn Tuấn Điệp (@diepnguyentuan · 2A202603057) · Kiểm chứng** | Lập cặp ảnh có nhãn đúng/sai cùng người 1, chia tập chọn ngưỡng và tập kiểm tra. Tính precision, recall và rà ví dụ lỗi. | Đến phút 45 bàn giao `pairs.csv` với ID hai ảnh, nhãn chuẩn và phần chia dữ liệu. Đến phút 95 bàn giao bảng đối chứng và ảnh minh họa lỗi. |
| **Vũ Duy Khanh (@o0DzeroK0o · 2A202603142) · Độ phủ và demo** | Chốt danh mục cảnh, viết phần tổng hợp số ảnh theo cảnh trước và sau gộp. Tích hợp kết quả với người 2, chạy lại PoC và chuẩn bị demo. | Đến phút 95 có bảng độ phủ. Đến phút 110 ghép bảng đối chứng, bảng độ phủ và kết luận vào báo cáo. |

## Lịch chạy 120 phút

| Phút | Việc cần đạt |
|---|---|
| **0–15** | Chốt nguồn, câu hỏi, nhãn cảnh và phần việc. Người 2 tóm tắt vì sao chọn pHash. Ưu tiên kho ảnh đã tải và có quyền sử dụng. |
| **15–45** | Người 1 chốt danh sách ảnh. Người 2 triển khai so cặp và tạo nhóm. Người 3 lập tập cặp kiểm chứng. Người 4 chuẩn bị bảng đếm theo cảnh dựa trên danh sách ảnh. |
| **45–70** | Người 2 và 3 chọn ngưỡng trên tập hiệu chỉnh rồi chốt ngưỡng. Chạy hai phương pháp trên kho ảnh và chuyển danh sách ảnh đại diện cho người 4. |
| **70–95** | Đánh giá trên tập kiểm tra. Hoàn thành bảng độ phủ và xem lại các cặp gộp nhầm, bị bỏ sót hoặc có nhãn cảnh mâu thuẫn. |
| **95–110** | Người 4 chạy lại từ đầu theo hướng dẫn. Cả nhóm đối chiếu số dòng, mẫu số và ví dụ trong báo cáo với các tệp kết quả. |
| **110–120** | Demo một lượt chạy, trình bày bảng so sánh, một ví dụ lỗi và cảnh nên thu thập thêm nếu kết quả cho thấy thiếu. |

## Dữ liệu và quy tắc đếm

- Nếu dùng ảnh giao thông, có thể chọn trục ánh sáng với các nhãn **ban ngày**, **chạng vạng**, **ban đêm** và **không rõ**. Chốt nhóm cảnh mục tiêu trước khi chạy. Ghi riêng số ảnh không rõ. Nếu dùng COCO làm nguồn dự phòng, chọn một tập nhỏ và kiểm tra điều khoản của từng ảnh được dùng. [Điều khoản COCO](https://cocodataset.org/dataset/termsofuse.htm)
- Một cặp gần trùng là **cùng một ảnh hoặc gần như cùng một khung hình**, kể cả khi đổi kích thước hay nén lại. Hai ảnh khác nhau cùng chụp một loại cảnh được gán nhãn cặp là **khác ảnh**.
- Duyệt ảnh theo thứ tự `image_id`. Với pHash, đưa ảnh vào nhóm có ảnh đại diện gần nhất trong ngưỡng. Nếu không có ảnh đại diện thỏa ngưỡng thì mở nhóm mới. Với SHA-256, mỗi nhóm gồm các ảnh có cùng mã băm. Giữ ảnh gốc và ghi quan hệ nhóm trong CSV.
- Đếm theo từng cảnh ở ba cột **ảnh ban đầu**, **ảnh đại diện sau SHA-256** và **ảnh đại diện sau pHash**. Giữ cả dòng có số đếm bằng 0. Rà nhóm có thành viên mang nhãn cảnh khác ảnh đại diện vì các ca này có thể làm số đếm bị lệch.

## Kiểm chứng và tiêu chí hoàn thành

1. Chuẩn bị khoảng **12 cặp để chọn ngưỡng** và **24–36 cặp để kiểm tra**, có cả cặp trùng, cặp gần trùng và cặp khác ảnh nhưng giống cảnh. Giữ ảnh gốc và các phiên bản của nó trong cùng một phần chia. Nếu cần tạo bản nén hoặc đổi kích thước để kiểm thử, ghi rõ nguồn gốc và chỉ dùng các bản tạo thêm trong phép đo cặp ảnh.
2. Thử vài ngưỡng Hamming trên tập chọn ngưỡng, chẳng hạn **4, 8 và 12**, chọn ngưỡng có F1 cao nhất trên tập đó rồi cố định trước khi chạy tập kiểm tra. Nếu F1 bằng nhau, chọn ngưỡng nhỏ hơn. Trên cùng tập kiểm tra, báo số cặp tìm đúng, báo nhầm, bỏ sót, **precision** và **recall** cho SHA-256 và pHash. Ghi số cặp ở mỗi nhóm nhãn để người đọc hiểu quy mô mẫu.
3. Bàn giao **mã chạy được và hướng dẫn chạy**, danh sách ảnh có nguồn và điều khoản, bảng so sánh hai phương pháp, bảng độ phủ theo cảnh và ít nhất một ví dụ lỗi minh họa. Kết luận trong phạm vi kho ảnh đã lấy mẫu. Nếu hai phương pháp cho kết quả tương đương, ghi kết quả đo được và nêu giới hạn của mẫu.
