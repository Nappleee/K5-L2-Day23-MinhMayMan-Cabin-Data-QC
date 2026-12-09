# Quy tắc nhờ trợ lý AI viết — `todo4_dms_ear` (`ear_vs_nhan`)

> **Cam kết bảo mật**: Không dán ảnh mặt hay video vào trợ lý AI; chỉ cung cấp schema bảng, tên hàm tiện ích và dữ liệu toạ độ giả lập.

## 1. Prompt đủ 4 phần đã gửi cho AI

1. **Dữ liệu vào**:
   - `L["frames"][clip]`: danh sách dict đọc từ `dms/frames.csv` (đã sắp tăng dần theo `frame`), các cột `clip`, `frame`, `eye` (`open | half | closed | occluded`), 30 fps.
   - `L["diem"][(clip, frame)]`: danh sách dict đọc từ `dms/face_points.csv`, các cột `point_id`, `x`, `y`, `occluded`, `outside`.
   - Hàm có sẵn: `diem_dung_duoc(L, clip, frame)` trả về `{point_id: (x, y)}` cho điểm có toạ độ và `outside == "0"`; `ear_mat(diem, mat)` tính EAR 6/8 điểm; `runs(day_bool)` trả về các đoạn `(i0, i1)` liên tiếp `True`; `gop_frame(frames)` gộp các frame liền nhau.
2. **Quy tắc áp dụng (theo quy ước Day 21 & Day 23 trong repo)**:
   - Xét riêng từng mắt `mattrai` (khoé 14–18, cặp đứng 15–21 và 17–19) và `matphai` (khoé 22–26, cặp đứng 23–29 và 25–27) theo từng clip.
   - Mức mắt mở chuẩn của từng mắt trong clip = **trung vị (median) EAR** trên tất cả các frame có `eye == "open"` và EAR hợp lệ của chính clip đó (không dùng ngưỡng cứng 0,2 vì người đeo kính có EAR mở thấp hơn).
   - Gắn cờ mọi đoạn liên tiếp **≥ 5 frame** có `eye == "open"` nhưng `EAR < 45% × median_open`.
   - Nếu cả hai mắt cùng vi phạm trên các frame trùng/liền nhau thì gộp lại thành một khoảng frame để tránh báo trùng.
3. **Kết quả ra**:
   - Gọi `flag("dms", clip, f"{a}-{b}", "ear_vs_nhan", "tb", "DMS×Bài 3", chi_tiet)` để ghi vào `ket-qua/report_CAB-B01.csv` (đủ 7 cột `phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet`).
4. **Ràng buộc**:
   - Chỉ dùng thư viện chuẩn Python (`statistics`) và các hàm có sẵn trong `src/cabin_chuan.py` / `src/kiem_cabin.py`.
   - Hàm gọn dưới 20 dòng, không đọc ảnh hay video.

---

## 2. Kết quả thử trên 5 ca SAI cố ý và 5 ca ĐÚNG (trước khi tin)

Chạy kiểm thử trực tiếp hàm `todo4_dms_ear(L)` trong `src/kiem_cabin.py` trên 10 clip tổng hợp (mỗi clip 40 frame):

### 5 ca SAI cố ý (kỳ vọng: 5/5 ra cờ)

| Mã test | Kịch bản mô phỏng | Kết quả thực tế | Đạt |
|---|---|---|---|
| `BAD-1` | Cả hai mắt nhắm 10 frame (`10-19`, EAR=0,05) nhưng `eye=open` (med=0,30) | 1 cờ: `10-19`, `ear_vs_nhan` | Đạt |
| `BAD-2` | Chỉ mắt trái lóa kính 6 frame (`15-20`, EAR=0,08 < 45% med=0,30), mắt phải bình thường | 1 cờ: `15-20`, `ear_vs_nhan` | Đạt |
| `BAD-3` | Mắt phải sụp mí đúng biên 5 frame (`5-9`, EAR=0,06 < 45% med=0,28) | 1 cờ: `5-9`, `ear_vs_nhan` | Đạt |
| `BAD-4` | Người đeo kính (med EAR mở thấp = 0,18), đoạn 8 frame (`20-27`) EAR=0,05, `eye=open` | 1 cờ: `20-27`, `ear_vs_nhan` | Đạt |
| `BAD-5` | Đoạn 12 frame sát cuối clip (`28-39`) EAR=0,04, `eye=open` (kiểm tra lỗi biên cuối mảng) | 1 cờ: `28-39`, `ear_vs_nhan` | Đạt |

**Tổng kết 5 ca SAI**: **5/5 cờ** (100%).

### 5 ca ĐÚNG (kỳ vọng: 0/5 ra cờ)

| Mã test | Kịch bản mô phỏng | Kết quả thực tế | Đạt |
|---|---|---|---|
| `GOOD-1` | Người đeo kính có EAR mở thấp ổn định = 0,17 suốt 40 frame (`eye=open`) | 0 cờ | Đạt |
| `GOOD-2` | Chớp mắt nhanh 4 frame (`10-13`, < ngưỡng 5 frame), `eye=open` | 0 cờ | Đạt |
| `GOOD-3` | Nhắm mắt 15 frame (`10-24`, EAR=0,05) và nhãn gán đúng `eye=closed` | 0 cờ | Đạt |
| `GOOD-4` | Mắt bị che 10 frame (`10-19`, EAR=0,05) và nhãn gán đúng `eye=occluded` | 0 cờ | Đạt |
| `GOOD-5` | Điểm landmark nằm ngoài khung (`outside=1`) đoạn `10-19`, `eye=open` | 0 cờ | Đạt |

**Tổng kết 5 ca ĐÚNG**: **0/5 cờ** (0 false positive).

---

## 3. Chỗ đã phải chỉnh sửa từ code AI viết ban đầu
1. **Gộp cờ giữa hai mắt**: bản AI gợi ý ban đầu gọi `flag(...)` ngay bên trong vòng lặp `for mat in ("mattrai", "matphai")`, khiến khi cả hai mắt cùng nhắm (`BAD-1`, `BAD-4`, `CAB-B01/cab_1004`) sẽ sinh **2 cờ trùng nhau** trên cùng một khoảng frame. Nhóm đã sửa thành gom các frame vi phạm vào tập `khung_co` rồi gọi `gop_frame(khung_co)` một lần cho cả clip.
2. **Bỏ qua điểm `outside=1`**: đảm bảo luôn đọc toạ độ qua `diem_dung_duoc(L, clip, frame)` thay vì đọc thô `L["diem"]`, tránh tính EAR trên điểm đã đánh dấu `outside=1` (`GOOD-5`).
3. **Kiểm chứng trên dữ liệu thật của bài**:
   - Lô luyện `CAB-L01`: bắt trúng `CAB-L01-009` (`cab_9004 142-159`), không cờ nhầm clip đeo kính.
   - Lô chấm `CAB-B01`: bắt 2 ca (`cab_1003 154-171` — mở ảnh phát hiện lỗi landmark do lóa kính, giữ nguyên `eye=open`; `cab_1004 92-109` — mở ảnh xác nhận lỗi nhãn `eye=open` trong khi mắt nhắm hẳn).

## 4. Kiểm thử có thể chạy lại

Mười ca trong bảng được cài tại `tests/test_ear.py`; dựng tọa độ mắt tổng hợp rồi gọi trực tiếp `todo4_dms_ear`, không đọc ảnh/video và không chỉ mock kết quả EAR.

```sh
python -m unittest discover -s tests -p test_ear.py -v
```

Chạy lại ngày 2026-12-09: **10/10 test đạt**. BAD-1…BAD-5 mỗi ca sinh đúng một cờ và đúng khoảng frame; GOOD-1…GOOD-5 không sinh cờ. Đây là kết quả chạy lại để kiểm chứng các ca đã mô tả, không phải bằng chứng về lịch sử viết prompt trước đó.
