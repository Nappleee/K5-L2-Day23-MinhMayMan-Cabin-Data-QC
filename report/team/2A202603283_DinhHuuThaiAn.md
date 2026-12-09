# Báo cáo cá nhân · Day 23

- MSSV: 2A202603283
- Họ và tên: Đinh Hữu Thái An
- Tên nhóm: MinhMayMan (K5-L2)

## Phần việc và bằng chứng

Phạm vi theo `TEAM.md`: DMS, TODO-3/4/5, MAR và vị trí Bài 3; phụ trách I-015–I-021 và tài liệu `ket-qua/prompt_ai.md`.

- TODO-3 đối chiếu hai chiều sự kiện và frame, giá trị nhãn và chồng lấn. I-015 ghi sự kiện yawn bị lệch; bằng chứng `ket-qua/issue/cab_1001_ear.png`.
- TODO-4 tính EAR riêng từng mắt, theo trung vị EAR mắt mở của từng clip; chỉ cờ đoạn ít nhất 5 frame. I-017/I-018 phân biệt lỗi điểm do lóa kính với lỗi nhãn mắt. `tests/test_ear.py` chạy đạt đủ 5 ca sai và 5 ca đúng.
- TODO-5 kiểm cấu trúc landmark; I-016 ghi đảo trái/phải. Kiểm nâng cao có I-019 điểm ngoài hộp mặt, I-020 thứ tự dọc hợp lệ khi ngửa đầu, I-021 MAR cao nhưng thiếu nhãn ngáp.
- DMS của CAB-B01: 8 clip, 2.880 frame, 11 sự kiện, 22 cờ (13 mức cao).

## Điều rút ra

I-017 là ca cờ đúng nhưng cần sửa điểm mắt trái, giữ `eye=open`; I-018 mới cần đổi nhãn sang closed. Ngưỡng EAR chung dễ cờ nhầm người đeo kính. I-020 cho thấy kiểm thứ tự dọc phải xét góc đầu, không sửa landmark hàng loạt.

## Xác nhận trước nộp

Đây là bản tổng hợp theo phân công và bằng chứng có sẵn trong repo. Thành viên cần xem lại bằng chứng, xác nhận phần việc thực tế và tự điền Ô 5 tại `local/tu_cham_2A202603283.csv` trước khi nộp riêng qua LMS.
