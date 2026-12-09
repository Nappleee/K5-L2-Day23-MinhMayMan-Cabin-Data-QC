# Báo cáo cá nhân · Day 23

- MSSV: 2A202603351
- Họ và tên: Nguyễn Hồ Bắc
- Tên nhóm: MinhMayMan (K5-L2)

## Phần việc và bằng chứng

Phạm vi theo `TEAM.md`: OMS cùng Nguyễn Nhật Minh; phụ trách I-007–I-014, kiểm chéo I-001–I-006 và soát hồ sơ nộp.

- TODO-7 trong `src/kiem_cabin.py`: kiểm thiếu pose, `occluded+outside`, thiếu scope và đảo trái/phải ở vai/hông. Bằng chứng: I-007–I-010, ảnh tại `ket-qua/issue/oms_23.png`, `oms_26.png`, `oms_31.png`, `oms_28.png`.
- OMS nâng cao: đối chiếu ghế trẻ em và person (I-011), dây không có căn cứ (I-012), phân biệt thiếu nhãn trẻ (I-013) với ghế trẻ em trống hợp lệ (I-014).
- Report tái tạo có 9 cờ OMS mức cao; cả 9 đều có issue tương ứng. Tổng phần OMS có 20 cờ trên 40 ảnh.

## Điều rút ra

Cùng cờ `ghe_tre_khong_tre` nhưng I-013 cần bổ sung person, còn I-014 giữ nguyên vì ghế trống. Không thể tự thêm box trẻ chỉ dựa vào việc có nhãn child_seat. Pose kiểm trái/phải theo ảnh; chỉ dùng vai/hông để kiểm hướng, tránh quy kết sai tay khi khoanh chéo.

## Xác nhận trước nộp

Đây là bản tổng hợp theo phân công và bằng chứng có sẵn trong repo. Thành viên cần xem lại bằng chứng, xác nhận phần việc thực tế và tự điền Ô 5 tại `local/tu_cham_2A202603351.csv` trước khi nộp riêng qua LMS.
