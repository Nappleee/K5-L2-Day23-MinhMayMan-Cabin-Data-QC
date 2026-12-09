# Báo cáo cá nhân · Day 23

- MSSV: 2A202603210
- Họ và tên: Nguyễn Nhật Minh
- Tên nhóm: MinhMayMan (K5-L2)

## Phần việc và bằng chứng

Phạm vi theo `TEAM.md`: OMS cùng Nguyễn Hồ Bắc; phụ trách I-001–I-006, kiểm chéo I-007–I-014 và soát hồ sơ nộp.

- Bài 1 trong `src/kiem_cabin.py`: kiểm trùng ghế chỉ đếm person, cho phép một người lớn bế một trẻ; kiểm trẻ ở S1 và thiếu thuộc tính. Bằng chứng: I-001–I-003, ảnh `ket-qua/issue/oms_3.png`, `oms_9.png`, `oms_12.png`.
- TODO-6 Bài 2: kiểm dây chéo bị thiếu, mặt nạ trùng trên 30% diện tích mặt nạ nhỏ hơn, mặt nạ phủ cổ tay Visible. Bằng chứng: I-004–I-006, ảnh `oms_17.png`, `oms_19.png`, `oms_21.png`.
- Issue list bao phủ đủ 9/9 cờ OMS mức cao từ report tái tạo. Kết quả lô luyện phần bắt buộc của cả nhóm: precision 100%, recall 100% (26/26).

## Điều rút ra

Ghế trẻ em và person cùng seat là hợp lệ; không được đếm mọi annotation như một người. Sơ đồ ghế lấy từ `so_do_ghe.json` của lô hiện tại, vì S1/S3 ở bên phải ảnh camera trần. Cờ phủ cổ tay cần mở ảnh kiểm pixel dây nhìn thấy, không tự xóa cả mặt nạ.

## Xác nhận trước nộp

Đây là bản tổng hợp theo phân công và bằng chứng có sẵn trong repo. Thành viên cần xem lại bằng chứng, xác nhận phần việc thực tế và tự điền Ô 5 tại `local/tu_cham_2A202603210.csv` trước khi nộp riêng qua LMS.
