# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Nhóm MinhMayMan (Nguyễn Nhật Minh, Nguyễn Hồ Bắc, Đinh Hữu Thái An, Phạm Đình Lực)   Ngày: 2026-12-09   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

## 1. Máy quét gì

Script `src/kiem_cabin.py` (đủ TODO-1 đến TODO-7 và 4 nhóm quy tắc nâng cao; đã đạt **100,0% precision, 100,0% recall (26/26 — 40/40đ)** phần bắt buộc và **100,0% recall (5/5)** phần điểm cộng (precision 45,5%, có 6 cờ nhầm nâng cao; không đồng nghĩa được trọn điểm cộng) trên lô luyện `luyen/CAB-L01`) chạy trên `lo/CAB-B01` xuất `ket-qua/report_CAB-B01.csv`:

| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---:|---:|---:|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng (300 thật, 54 synthetic) | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2.880 frame / 11 sự kiện | 22 | 13 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn | 20 | 9 |
| **Tổng cộng** | **354 dòng · 8 clip · 40 ảnh** | **71** | **48** |

## 2. Người xem gì
- **Đã mở ảnh/video & bảng hồ sơ xác nhận**: **28 cờ** (ghi chi tiết trong `ket-qua/issue_list.csv`, mã `I-001` đến `I-028`).
  - **Cách chọn mẫu**: xác nhận **toàn bộ 9/9 cờ OMS mức `cao`** (`I-001`–`I-009`), cộng thêm 5 cờ OMS mức `tb`/`thap` (`I-010`–`I-014`), 7 cờ DMS có ảnh/biểu đồ EAR (`I-015`–`I-021`) và 7 cờ Hồ sơ trọng yếu về danh tính, phiếu đồng ý, chia tập (`I-022`–`I-028`).
- **Trong 28 cờ đã kiểm**: **26 lỗi thật (`loi_that`)**, **2 ca hợp lệ (`hop_le`)** → **tỷ lệ xác nhận lỗi trong mẫu đã chọn = 92,9%** (26/28). Mẫu ưu tiên cờ cao nên không dùng tỷ lệ này để suy ra precision toàn lô.
  - Hai ca hợp lệ điển hình: `I-014` (`oms 37 ann=242`, ghế trẻ em S4 thực sự trống) và `I-020` (`dms cab_1006 122-188`, `head=up` mặt ngửa khiến mũi cao hơn mắt — hợp lệ theo guideline).
  - Một ca "cờ đúng nhưng sửa khác chỗ": `I-017` (`dms cab_1003 154-171`, `ear_vs_nhan` — mở frame 160 thấy mắt vẫn mở rõ, đốm lóa trắng trên kính làm lệch landmark Bài 3, nên **giữ nguyên `eye=open`** và chấm lại điểm mắt trái 14–21).
- **Mẫu ngoài cờ cần kiểm bổ sung trước Release**: hiện có 22 ảnh OMS không bị cờ; chọn 5 ảnh (ví dụ 1, 2, 4, 5, 6) và 10 dòng manifest không bị cờ để người phụ trách mở xem, ghi khóa dòng và kết quả. Chưa có nhật ký kiểm mẫu này nên không kết luận tỷ lệ lỗi lọt <5%.
- **Lượt đối chiếu ngày 2026-12-09**: report tái tạo khớp 71/71 dòng report có sẵn; 28/28 issue khớp phần/đối tượng/vị trí/mã quy tắc; đủ 9/9 cờ OMS cao; các đường dẫn ảnh bằng chứng đều tồn tại. Kết luận quan sát ảnh trong issue list được giữ từ phần nhóm đã làm; lượt này không thay thế việc mỗi người mở lại ảnh để xác nhận.

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- **Loại lỗi script không thấy được**:
  - Hộp mặt (DMS) hoặc hộp người/ghế trẻ em (OMS) vẽ lỏng/chặt quá mức nhưng vẫn chứa điểm landmark bên trong.
  - Nhãn `item`, `person`, hoặc một đoạn sự kiện ngắn bị bỏ sót hoàn toàn khi cả nhãn frame lẫn bảng sự kiện đều không ghi nhận (trừ khi lệch kịch bản tổng).
  - Sai lệch nhẹ giữa `head` (`left/right/down/up`) và `gaze` (`road/mirror/cluster/side`) vì script chưa ước lượng góc quay 3D của đầu và hướng nhìn thực tế.
  - Rò rỉ danh tính bằng văn bản tự do không theo mẫu regex (ví dụ biệt danh, tên địa điểm cụ thể không kèm toạ độ).
- **Quy tắc còn báo nhầm nhiều (mức `thap`/`tb`)**:
  - `ghe_tre_khong_tre` (5 cờ trên `CAB-B01`): không phân biệt được bằng metadata giữa ghế trẻ em **trống** (hợp lệ như `I-014` ảnh 37) với ghế **có trẻ nhưng thiếu nhãn `person`** (lỗi thật như `I-013` ảnh 36). Định hướng: giữ mức `thap` để người kiểm mở ảnh lọc nhanh, không sửa hàng loạt.
  - `thu_tu_doc` (`I-020`, `cab_1006 122-188`): báo nhầm khi `head=up`. Định hướng: có thể lọc bỏ hoặc giảm ưu tiên các frame `head == "up"`.
  - `lech_kich_ban` (3 cờ): có thể trùng nguyên nhân với `end_nho_hon_start` hoặc `frame_thieu_su_kien` đã báo ở mức `cao`, chỉ dùng như cảnh báo đối chiếu cấp clip.

## 4. Quyết định lô: Release / Hold / Rework
- **Quyết định**: **HOLD & REWORK** (tạm giữ lô, **KHÔNG Release**, trả lại bộ phận thu thập/hồ sơ và đội gán nhãn để sửa toàn bộ lỗi mức `cao` rồi chạy QC lại).
- **Lý do (dẫn mã issue)**:
  1. **Vi phạm pháp lý & bảo mật dữ liệu (bắt buộc chặn Release)**:
     - Lộ danh tính cá nhân trong tên file và ghi chú: họ tên thật (`I-022`, `Nguyen_Van_An_ngap.mp4`; kèm `tran.thi.binh_dms03.mp4`), toạ độ GPS (`I-023`, `cab_2252.mp4`; kèm `cab_2078.mp4`), biển số xe (`I-024`, `cab_2276.mp4`).
     - Lỗi phiếu đồng ý nghiêm trọng: 2 clip thật thiếu phiếu (`I-025`, `cab_2033.mp4` và `cab_2275.mp4`), **5 clip của người đã rút đồng ý `C021`** vẫn nằm trong lô (`I-026`), 4 clip của `C045` do nhân viên tự tick (`I-027`), 5 clip của `C026` thiếu tick mục `rut_lai`, và 1 clip gán nhầm phiếu người khác (`cab_2094.mp4`).
  2. **Rò rỉ tập đánh giá & thiếu phủ ma trận**:
     - Rò rỉ người `P002` ở cả `train` và `test`, kèm 3 ảnh synthetic (`syn_0001..0003.png`) lọt vào tập `test` (`I-028`).
     - Ma trận phủ thiếu 3 ô (`khau_trang|nang_gat` = 0/10, `khau_trang|dem_ir` = 7/10, `khau_trang|ham` = 8/10).
  3. **Nhiều lỗi gán nhãn nặng ở DMS và OMS**:
     - Đủ 9/9 cờ OMS mức `cao` đều là lỗi thật: trùng ghế (`I-001`), trẻ ở ghế lái (`I-002`), thiếu `belt` (`I-003`), thiếu mặt nạ dây (`I-004`), trùng mặt nạ 92% (`I-005`), mặt nạ phủ tay (`I-006`), đảo L/R pose (`I-007`), `occ+out` (`I-008`), thiếu pose (`I-009`), cộng thêm bỏ sót nhãn trẻ trong ghế trẻ em (`I-013`) và đoán `belt=fastened` khi che ngực (`I-012`).
     - DMS có lỗi lệch/thiếu/chồng/đảo sự kiện (`I-015`, `cab_1002`, `cab_1003`, `cab_1005`, `cab_1007`), đảo trái/phải landmark (`I-016`), sai nhãn mắt (`I-018`), sập landmark do lóa kính (`I-017`), và bỏ sót đoạn ngáp 48 frame (`I-021`).
- **Việc phải xong trước khi gửi khách**:
  1. **Hồ sơ & Pháp lý**: gỡ bỏ ngay 5 clip thuộc `C021` (`da_rut`); cách ly các clip thiếu phiếu hoặc phiếu không hợp lệ (`C045`, `C026`, `cab_2033`, `cab_2275`, `cab_2094`) cho đến khi bổ sung/ký lại đúng; giả danh hoá tên file và xoá sạch GPS, biển số khỏi `manifest.csv`; chia lại `chia_tap.csv` để hết rò rỉ `P002` và đưa toàn bộ synthetic ra khỏi `test`; lên kế hoạch thu bổ sung 3 ô ma trận thiếu (ưu tiên `khau_trang × nang_gat`).
  2. **Nhãn OMS & DMS**: sửa toàn bộ 26 issue `loi_that` trong `ket-qua/issue_list.csv` (đặc biệt 9 lỗi OMS mức `cao`, các lỗi sự kiện/landmark DMS và ca lóa kính `I-017` sửa đúng điểm Bài 3).
  3. **Tái kiểm (Re-QC)**: sau khi Rework, chạy lại `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` đảm bảo **0 cờ mức `cao`** và xác nhận lại mẫu ngẫu nhiên trước khi chuyển sang `Release`.

## 5. Tái tạo kết quả

Dùng Python trong môi trường đã cài `requirements.txt` (trên máy hiện tại: `.venv/Scripts/python.exe`):

```sh
python -m unittest discover -s tests -v
python src/kiem_cabin.py luyen/CAB-L01 --out r_luyen.csv
python src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv
python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv
```

Lượt chạy ngày 2026-12-09: 18/18 test đạt, gồm 10 ca EAR; CAB-L01 có 47 cờ (31 lỗi riêng biệt trúng, 10 cờ trùng, 6 cờ nhầm nâng cao), phần bắt buộc 26/26. Điểm CAB-B01 và điểm cộng do Coach chấm trên dữ liệu chuẩn. Dữ liệu đầu vào `lo/` và `luyen/` được giữ nguyên.
