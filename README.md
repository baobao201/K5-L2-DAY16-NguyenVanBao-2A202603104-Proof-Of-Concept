# Day 16 · Đề D · Tìm lỗ hổng độ phủ do ảnh gần trùng

So sánh số ảnh trước khi gộp với số cảnh khác nhau sau khi gộp. Tìm các điều kiện còn thiếu và đề xuất thu bù. Đây là bài làm theo nhóm.

## Nộp bài theo 4 bước

1. Sao chép cả thư mục mẫu của đề D. Giữ nguyên tên tệp và tiêu đề cột CSV.
2. Mở `submission.json`. Điền mã nhóm vào `group_id` và cấu hình thử nghiệm vào mục `protocol`. Giữ nguyên `schema` và `track`. Đổi `status` thành `completed` nếu đã hoàn thành, hoặc `partial` nếu nộp phần đã làm. Với bài chạy lỗi, ghi bước lỗi, log và hướng sửa trong báo cáo.
3. Điền `data_manifest.csv` và các bảng trong `evidence/` rồi lưu CSV dạng UTF-8. Hoàn thành phần **Khung báo cáo nộp bài** bên dưới.
4. Chuẩn bị một link repo hoặc notebook mà người chấm có quyền xem. Đặt README, JSON và CSV cùng bài nộp. Nếu dùng notebook, đính kèm hoặc liên kết tới các tệp minh chứng từ notebook. Xem thông báo của Lab Coach về kênh nộp, thời hạn và ai cần gửi link.

## Cách làm và ghi kết quả

- Khai báo các trục trong `protocol.coverage_axes`, ví dụ thời điểm × thời tiết. Trong `evidence/quota.csv`, mỗi dòng ghi một ô cần đo (`cell_id`) và số cảnh mục tiêu (`target`, số nguyên dương). Giữ cả ô có chỉ tiêu nhưng chưa có ảnh.
- Trong `evidence/observations.csv`, điền một dòng cho mỗi cặp mẫu và ô. Ghi `cell_id=unknown` nếu chưa biết điều kiện, hoặc `scene_id=unknown` nếu chưa biết cảnh. Đặt chỉ tiêu cho các ô đã định nghĩa.
- Dùng `scene_basis=verified` khi đã xác minh cảnh. Khi cả `scene_id` và `group_id` của manifest cùng chỉ một cảnh, dùng cùng mã. Dùng `scene_basis=estimate` nếu chỉ có cụm ảnh ước lượng và nêu giới hạn.
- Trong `evidence/pairs.csv`, `grouped` cho biết thuật toán đã gộp cặp hay chưa. `near_duplicate` cho biết kết quả kiểm bằng mắt. Một ca gộp sai có `grouped=true` và `near_duplicate=false`. Nếu chưa gặp ca này, ghi số cặp đã kiểm và giới hạn.
- Báo số ảnh trước gộp, số cảnh sau gộp, số cảnh thiếu từng ô và kế hoạch thu bù. Nếu một cảnh thuộc nhiều ô, tổng thiếu tính theo lượt cảnh trong ô.

## Các cột dễ nhầm

| Trường | Cách điền |
| --- | --- |
| `group_id` | Trong `submission.json` là mã **nhóm học viên**. Trong `data_manifest.csv` là mã **cảnh, chuyến, phiên thu hoặc người tham gia** dùng để gom mẫu liên quan. Dùng `unknown` khi chưa xác định. |
| `sample_id`, `source_item_id` | `sample_id` là mã nhóm đặt để nối manifest với các bảng minh chứng. `source_item_id` là mã mẫu tại nguồn. |
| `role` | `train` = huấn luyện, `dev` = phát triển, `pool` = kho ứng viên hoặc nguồn đang phân tích, `test` = kiểm tra độc lập, `excluded` = loại khỏi thử nghiệm. Tách các nhóm mẫu liên quan khi chúng thuộc những tập cần độc lập. |
| Quyền sử dụng | Ghi nguồn, URL, giấy phép hoặc điều khoản dùng, mục đích dùng, ngày và người kiểm quyền. `rights_status` dùng `allowed`, `review` hoặc `blocked`. `share_allowed` dùng `yes`, `no` hoặc `review`. Đưa mẫu chưa rõ quyền dùng vào `excluded`. Chỉ chia sẻ tư liệu gốc khi có quyền chia sẻ. |
| `seed`, `reference` | `seed` là số nguyên để có thể lặp lại lựa chọn ngẫu nhiên. Dùng `null` cho cách chạy tất định. `reference` ghi vị trí bằng chứng đã kiểm trong báo cáo hoặc tệp được phép chia sẻ. Các cờ trong CSV dùng `true` hoặc `false`. |

## Ví dụ điền mẫu

Các ID, số liệu và nguồn dưới đây là dữ liệu giả lập. Khi nộp, thay bằng dữ liệu của nhóm.

`submission.json`

```json
{
  "schema": "day16-codex-v1",
  "group_id": "NHOM-DEMO",
  "track": "D",
  "status": "completed",
  "protocol": {
    "pool": "kho-demo-v1",
    "evaluation_unit": "scene",
    "baseline": {
      "name": "Đếm ảnh trước khi gộp",
      "seed": null
    },
    "proposed": {
      "name": "Đếm cảnh sau khi gộp",
      "seed": null
    },
    "split_rule": "So sánh hai cách đếm trên cùng tập ảnh và cùng các ô.",
    "verification_rule": "Đối chiếu mã cảnh và xem lại cặp ảnh gần trùng.",
    "scene_basis": "verified",
    "coverage_axes": [
      "thoi_diem",
      "thoi_tiet"
    ],
    "grouping_rule": "Dùng mã cảnh đã xác minh để gộp."
  }
}
```

`data_manifest.csv` minh họa một dòng. Thêm một dòng cho mỗi mẫu dùng trong các bảng minh chứng.

```csv
sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id
img-01,DuLieuDemo,https://example.org/day16-demo,v1,goc-01,2026-11-29,Giay-phep-demo,allowed,lab,2026-11-29,Nguoi-kiem-demo,no,none,,pool,scene-01
```

`evidence/quota.csv`

```csv
cell_id,target
dem_mua,2
dem_suong,1
```

`evidence/observations.csv`

```csv
sample_id,cell_id,scene_id
img-01,dem_mua,scene-01
img-02,dem_mua,scene-01
img-03,unknown,unknown
```

`evidence/pairs.csv`

```csv
left_id,right_id,grouped,near_duplicate,reference
img-01,img-02,true,true,README.md
```

Ô `dem_mua` có 2 ảnh thuộc 1 cảnh, còn thiếu 1 cảnh. Ô `dem_suong` có 0 ảnh, còn thiếu 1 cảnh. `unknown` được báo riêng.

## Khung báo cáo nộp bài

### Vấn đề và nghiên cứu

Kho ảnh lái xe có thể đếm hai góc camera cho cùng một thời điểm thành hai lần quan sát. PoC so sánh đếm ảnh với đếm khung hình KITTI đã đồng bộ và tìm ô tốc độ thiếu cảnh. PoC cũng thử pHash để xem một kỹ thuật chỉ dùng nội dung ảnh có thể nhận diện khung hình gần trùng đến đâu. pHash dùng các hệ số tần số thấp để so bố cục ảnh, còn SHA-256 đối chiếu tệp giống nhau từng byte. [Tài liệu ImageHash](https://github.com/JohannesBuchner/imagehash)

### Dữ liệu và quyền sử dụng

Dùng 100 ảnh KITTI Raw ngày 26/09/2011. Mẫu có 10 chuyến, mỗi chuyến 5 khung liên tiếp từ camera trái và phải. Các JPG đã được chuyển từ PNG ở nguồn. [Danh sách ảnh và SHA-256](data_manifest.csv) ghi ID mẫu, tệp nguồn và giấy phép. [Bảng tốc độ](evidence/kitti_frames.csv) lấy cột `speed_m_s` từ `kitti_pool/index.csv` bằng đường dẫn PNG gốc. Không huấn luyện mô hình.

KITTI Raw do Andreas Geiger, Philip Lenz, Christoph Stiller và Raquel Urtasun công bố. Dữ liệu dùng theo CC BY-NC-SA 3.0. Mẫu chỉ đại diện cho chuyến và khoảng thời gian đã chọn. Hai khung liên tiếp có thể vẫn gần trùng về thị giác. [Nguồn KITTI Raw](https://www.cvlibs.net/datasets/kitti/raw_data.php) · [Giấy phép và ghi công](https://www.cvlibs.net/datasets/kitti/)

### Cài đặt và chạy lại

Chạy từ thư mục gốc trên Python 3.12 và CPU.

```powershell
python -m pip install -r requirements.txt
python poc.py
python poc.py --pair img-389 img-399
```

`poc.py` kiểm SHA-256 của 100 JPG rồi tái tính bảng độ phủ và kết quả kiểm cặp. Tùy chọn `--write-evidence` ghi lại số liệu quan sát và cờ `grouped` từ nhãn đã lưu. Phiên bản thư viện được ghim trong [requirements.txt](requirements.txt).

### Đối chứng và kết quả

Một cảnh trong phép đo là một cặp **chuyến + mã khung đồng bộ**. Hai ảnh stereo có cùng mã khung được đếm thành một cảnh. Mã chuyến trong manifest dùng để chia tập kiểm cặp. Các ngưỡng 5 và 10 m/s cùng mục tiêu 15 cảnh mỗi ô là quy ước thử nghiệm của PoC. [Quan sát](evidence/observations.csv) · [Chỉ tiêu](evidence/quota.csv)

| Tốc độ | Ảnh trước gộp | Cảnh sau gộp | Mục tiêu | Còn thiếu |
| --- | ---: | ---: | ---: | ---: |
| Dưới 5 m/s | 50 | 25 | 15 | 0 |
| Từ 5 đến dưới 10 m/s | 10 | 5 | 15 | 10 |
| Từ 10 m/s | 40 | 20 | 15 | 0 |
| **Tổng** | **100** | **50** | **45** | **10** |

Số thiếu được tính riêng từng ô. Đề xuất thu thêm **10 cảnh trong khoảng 5 đến dưới 10 m/s**, ưu tiên các chuyến khác và các đoạn đường khác nhau để hạn chế khung hình gần trùng.

<a name="kiem-cap-anh"></a>

#### Kiểm cặp ảnh

Đã xem cạnh nhau 36 cặp ảnh, gồm ảnh stereo, khung liền kề, khung cách xa hơn và ảnh khác chuyến. Cặp gần trùng có bố cục và đối tượng chính đủ giống để một ảnh có thể đại diện cho cặp. Thay đổi rõ ở phương tiện nổi bật có thể làm một cặp bị gán nhãn khác ảnh, kể cả tại cùng một giao lộ. Nhãn là đánh giá thị giác sơ bộ của Codex.

Hiệu chỉnh trên 12 cặp từ các chuyến `0001`, `0002`, `0005`, `0009`. Kiểm tra trên 24 cặp từ sáu chuyến còn lại. pHash giữ 63 hệ số DCT tần số thấp sau khi bỏ hệ số DC, lấy ngưỡng trung vị để mã hóa và gộp theo ảnh đại diện gần nhất. Ngưỡng Hamming 4, 8 và 12 cho F1 hiệu chỉnh lần lượt là 0,857, 0,933 và 1,000. Chọn 12 rồi giữ nguyên khi kiểm tra. [Nhãn và kết quả từng cặp](evidence/pairs.csv)

| Phương pháp trên 24 cặp kiểm tra | Đúng dương | Gộp nhầm | Bỏ sót | Đúng âm | Precision | Recall |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| SHA-256 | 0 | 0 | 15 | 9 | Không xác định, 0 cặp được dự đoán trùng | 0/15 (0%) |
| pHash | 13 | 3 | 2 | 6 | 13/16 (81,2%) | 13/15 (86,7%) |

### Phân tích lỗi và bước tiếp theo

pHash gộp nhầm **img-389 và img-399**. Hai ảnh có bố cục giao lộ gần giống nhau, với khoảng cách Hamming bằng 2. Ảnh thứ nhất có xe con trắng ở mép phải, còn ảnh thứ hai có xe van trắng ở giữa đường. Có thể kiểm tra thêm từng vùng ảnh hoặc duyệt tay trước khi bỏ ảnh đại diện của một tình huống giao thông.

pHash cũng bỏ sót **img-368 và img-369**. Dù khoảng cách giữa hai ảnh là 4, mỗi ảnh được đưa vào nhóm theo khoảng cách tới ảnh đại diện hiện tại, nên quyết định cho cả cụm có thể khác quyết định cho riêng cặp. Tập kiểm tra nhỏ, được chọn để có cả ca dễ và ca khó. Các tỷ lệ mô tả tập kiểm tra này.

### Demo và đóng góp

Đã chạy kiểm tra `python poc.py` và tra cặp lỗi bằng `python poc.py --pair img-389 img-399`. Khi demo, trình bày hàng thiếu 10 cảnh trong bảng độ phủ rồi mở hai ảnh ở cặp gộp nhầm.

Nguyễn Văn Bảo tập hợp và chốt dữ liệu KITTI. Phân công của nhóm giao phần triển khai cho Hồ Trung Kiên, kiểm chứng cho Nguyễn Tuấn Điệp và độ phủ cùng demo cho Vũ Duy Khanh. Bản PoC này có hỗ trợ của Codex ở phần mã, rà cặp và tổng hợp kết quả. [Phân công nhóm](docs/ke-hoach-poc-de-d.md#phân-công)
