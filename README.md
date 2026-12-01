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
python poc.py --coverage-csv evidence/coverage.csv
python poc.py --pair img-389 img-399
```

`python poc.py` kiểm SHA-256 của 100 JPG, tính độ phủ và chấm các cặp đã gán nhãn. Thêm `--coverage-csv` để chạy cả công cụ của Kiên ở ngưỡng vừa chọn, nối ảnh đại diện theo `sample_id` và xuất bảng so sánh. Tùy chọn `--write-evidence` ghi lại số liệu quan sát và cờ `grouped` từ nhãn đã lưu. [Phiên bản thư viện](requirements.txt)

### Đối chứng và kết quả

Một cảnh trong phép đo là một cặp **chuyến + mã khung đồng bộ**. Hai ảnh stereo có cùng mã khung được đếm thành một cảnh. Mã chuyến trong manifest dùng để chia tập kiểm cặp. Các ngưỡng 5 và 10 m/s cùng mục tiêu 15 cảnh mỗi ô là quy ước thử nghiệm của PoC. [Quan sát](evidence/observations.csv) · [Chỉ tiêu](evidence/quota.csv)

| Tốc độ | Ảnh ban đầu | Đại diện SHA-256 | Đại diện pHash PoC | Đại diện ImageHash | Cảnh KITTI xác minh | Mục tiêu (cảnh) | Thiếu (cảnh) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Dưới 5 m/s | 50 | 50 | 6 | 6 | 25 | 15 | 0 |
| Từ 5 đến dưới 10 m/s | 10 | 10 | 1 | 1 | 5 | 15 | 10 |
| Từ 10 m/s | 40 | 40 | 7 | 8 | 20 | 15 | 0 |
| **Tổng** | **100** | **100** | **14** | **15** | **50** | **45** | **10** |

**Dải từ 5 đến dưới 10 m/s thiếu 10 cảnh.** Cả 10 ảnh trong ô này đến từ chuyến `0015`. Chúng ghi lại 5 khung đồng bộ liên tiếp, mỗi khung có hai góc camera. Nếu đếm ảnh, ô này có vẻ chỉ thiếu 5. Tính theo cảnh xác minh, nhóm cần thu thêm **15 − 5 = 10 cảnh**. Ưu tiên các chuyến khác và các đoạn đường khác nhau trong đúng dải tốc độ. Số cảnh dư ở hai ô còn lại không bù được phần thiếu ở đây. [Bảng độ phủ CSV](evidence/coverage.csv) · [Quan sát theo mẫu](evidence/observations.csv)

Mỗi ảnh đại diện được đếm một lần ở ô tốc độ của chính nó. Cả 100 tệp có SHA-256 khác nhau. Ở ngưỡng Hamming 12, pHash PoC dùng 63 bit và gom riêng từng tập dev/test, còn công cụ của Kiên dùng ImageHash 64 bit và gom trên toàn kho. Hai cách cho 7 và 8 đại diện ở dải từ 10 m/s. Bảng kiểm cặp bên dưới chấm pHash PoC. Cả 100 ảnh đều có tốc độ và mã cảnh xác định. Khi đối chiếu từng ảnh với đại diện của nó, cả ba cách gom đều có 0 nhóm chứa ảnh từ nhiều ô tốc độ. [Mã PoC](poc.py) · [Công cụ ImageHash](so_sanh_anh.py)

<a name="kiem-cap-anh"></a>

#### Kiểm cặp ảnh

Nhóm kiểm tra trực tiếp bằng mắt 36 cặp ảnh xếp cạnh nhau (do Nguyễn Tuấn Điệp · `2A202603057` rà soát và chốt nhãn), gồm ảnh stereo trái–phải, khung liền kề, khung cách xa hơn trong cùng chuyến và ảnh khác chuyến. Quy ước gán nhãn xét cả bố cục đường lẫn phương tiện nổi bật: hai ảnh chỉ được tính là gần trùng (`true`) khi một ảnh có thể đại diện cho cả cặp mà không làm mất tình huống giao thông mới; ngược lại, nếu xe cộ chính thay đổi rõ rệt thì vẫn gán khác ảnh (`false`), kể cả khi chụp tại cùng một giao lộ.

Tập cặp được tách theo mã chuyến để tránh rò rỉ giữa bước chọn ngưỡng và bước kiểm tra:
- **Tập hiệu chỉnh (`dev` — 12 cặp):** gồm **8 cặp gần trùng** và **4 cặp khác ảnh**, lấy từ 4 chuyến `0001`, `0002`, `0005`, `0009`.
- **Tập kiểm tra (`test` — 24 cặp):** gồm **15 cặp gần trùng** và **9 cặp khác ảnh**, lấy từ 6 chuyến còn lại (`0011`, `0013`, `0014`, `0015`, `0017`, `0018`).

pHash giữ 63 hệ số DCT tần số thấp sau khi bỏ hệ số DC, lấy ngưỡng trung vị để mã hóa và gom nhóm theo ảnh đại diện gần nhất. Thử ba ngưỡng Hamming `4`, `8`, `12` trên 12 cặp hiệu chỉnh cho F1 lần lượt là `0,857`, `0,933` và `1,000`. Chốt ngưỡng **12** rồi giữ cố định khi chấm trên 24 cặp kiểm tra. [Nhãn và kết quả từng cặp](evidence/pairs.csv)

| Phương pháp trên 24 cặp kiểm tra | Đúng dương (TP) | Gộp nhầm (FP) | Bỏ sót (FN) | Đúng âm (TN) | Precision | Recall |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| SHA-256 | 0 | 0 | 15 | 9 | Không xác định (0 dự đoán trùng) | 0/15 (0%) |
| pHash (ngưỡng 12) | 13 | 3 | 2 | 6 | 13/16 (81,2%) | 13/15 (86,7%) |

### Phân tích lỗi và bước tiếp theo

Trên 24 cặp kiểm tra, pHash mắc 5 lỗi gồm **3 ca gộp nhầm** (`img-389/img-399`, `img-389/img-400`, `img-381/img-385`) và **2 ca bỏ sót** (`img-368/img-369`, `img-352/img-353`):

- **Gộp nhầm tiêu biểu (`img-389` vs `img-399`):** Hai ảnh thuộc hai chuyến khác nhau (`0017` và `0018`) nhưng cùng đi qua một góc giao lộ nên bố cục nền rất giống nhau, khoảng cách Hamming chỉ bằng `2` và cùng bị gom về ảnh đại diện `img-381`. Tuy nhiên, `img-389` có xe con trắng ở mép phải còn `img-399` có xe van trắng ngay giữa đường — đây là hai tình huống giao thông khác nhau mà pHash toàn ảnh không phân biệt được.

![Ví dụ gộp nhầm img-389 và img-399](evidence/error_examples/fp_img-389_vs_img-399.jpg)

- **Bỏ sót tiêu biểu (`img-368` vs `img-369`):** Đây là hai khung liền kề trong cùng chuyến `0014` với khoảng cách Hamming trực tiếp chỉ bằng `4` (nhỏ hơn nhiều so với ngưỡng `12`). Tuy nhiên, do thuật toán gom nhóm tuần tự so từng ảnh với ảnh đại diện hiện có, `img-368` được gán vào nhóm của `img-361` còn `img-369` lại gần đại diện `img-365` hơn nên hai ảnh bị tách sang hai cụm khác nhau.

![Ví dụ bỏ sót img-368 và img-369](evidence/error_examples/fn_img-368_vs_img-369.jpg)

**Giới hạn mẫu và hướng cải tiến:** Kho PoC mới dừng ở 100 ảnh (10 chuyến, mỗi chuyến 5 khung liên tiếp và 2 góc camera) và 36 cặp kiểm chứng nên mật độ ảnh giống nhau khá cao; các tỷ lệ Precision/Recall trên chỉ phản ánh trong phạm vi mẫu này. Khi mở rộng sang kho lớn hơn, cần bổ sung thêm nhiều chuyến và điều kiện ánh sáng khác nhau, đồng thời kết hợp kiểm tra thêm đặc trưng đối tượng (hoặc hậu kiểm tay ở các nhóm có khả năng gộp nhầm) trước khi loại bỏ ảnh đại diện.

### Demo và đóng góp

Mở [demo tương tác](demo/index.html) trong trình duyệt để chọn dải tốc độ, xem hai ảnh cạnh nhau và bật nhãn kiểm chứng. Demo chạy ngoại tuyến và hiển thị số liệu của lần chạy đã kiểm tra. [Slide và lời thuyết trình trong phần Ghi chú](demo/Thuyet-trinh-KITTI.pptx)

Công cụ ImageHash chạy với ngưỡng 12 đã xuất [100 ảnh và mã đại diện](demo/ket-qua-imagehash/anh_va_nhom.csv) cùng [4.950 cặp và khoảng cách Hamming](demo/ket-qua-imagehash/so_sanh_cap.csv). Nhóm dùng 36 cặp có nhãn bằng mắt để hiệu chỉnh và kiểm tra PoC.

Trong mục **Kiểm cặp ảnh** của demo, chọn **Đối chứng sao y** để xem kết quả kiểm SHA-256 trên ảnh gốc và một bản sao nguyên tệp. Ca thử bổ sung này nằm ngoài tập 36 cặp và không được tính vào bảng độ phủ hoặc precision/recall.

1. **Chạy PoC.** Tại thư mục gốc, chạy `python poc.py --coverage-csv evidence/coverage.csv`. Chỉ dòng `100 images, 50 verified synchronized frames`. Giải thích mỗi lần chụp có hai ảnh trái–phải. Trên PowerShell, dùng `Import-Csv evidence/coverage.csv | Format-Table -AutoSize` để hiện ba ô tốc độ cạnh nhau theo từng hàng.
2. **Đọc hàng thiếu.** Ở dải 5 đến dưới 10 m/s có 10 ảnh, SHA-256 giữ đủ 10, hai cách pHash cùng giữ 1 đại diện. Đối chiếu mã chuyến và mã khung cho thấy có 5 cảnh. Với mục tiêu 15, nhóm còn thiếu 10.
3. **Cho xem một ca gộp nhầm.** Chạy `python poc.py --pair img-389 img-399`, rồi mở ảnh ghép. Chỉ xe con trắng ở mép phải ảnh trái và xe van trắng trên đường ở ảnh phải. Dù Hamming chỉ bằng 2, hai chuyến ghi lại hai tình huống khác nhau. Đây là một trong 3 ca gộp nhầm trên 24 cặp kiểm tra. [Mở ảnh ghép để trình bày](evidence/error_examples/fp_img-389_vs_img-399.jpg)
4. ** Chốt đề xuất.** “Nhóm sẽ thu thêm 10 cảnh từ 5 đến dưới 10 m/s ở các chuyến khác. Mỗi cảnh mới cần có mã chuyến, mã khung và tốc độ để kiểm tra lại chỉ tiêu.”

Nguyễn Văn Bảo tập hợp, chuẩn hóa dữ liệu KITTI và dựng khung chạy `poc.py`. Hồ Trung Kiên nghiên cứu ImageHash và triển khai bộ công cụ so sánh độc lập. Nguyễn Tuấn Điệp rà soát bằng mắt toàn bộ 36 cặp kiểm chứng trong `evidence/pairs.csv`, chốt bảng đối chứng, phân tích ca lỗi và chuẩn bị ảnh minh họa lỗi. Vũ Duy Khanh tổng hợp bảng độ phủ, tích hợp báo cáo và chuẩn bị demo. [Phân công nhóm](docs/ke-hoach-poc-de-d.md#phân-công)
