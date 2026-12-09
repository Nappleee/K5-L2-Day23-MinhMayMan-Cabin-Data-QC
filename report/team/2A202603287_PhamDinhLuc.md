# Báo cáo cá nhân · Day 23

- MSSV: 2A202603287
- Họ và tên: Phạm Đình Lực
- Tên nhóm: MinhMayMan (K5-L2)

## Phần việc và bằng chứng

Phạm vi theo `TEAM.md`: hồ sơ, TODO-1/2, danh tính nâng cao, tích hợp kết quả và Ô 4; phụ trách I-022–I-028.

- TODO-1 chỉ yêu cầu phiếu cho `source=real`, kiểm mã phiếu tồn tại, đúng người, đủ 6 ô tick, người tick và trạng thái. Bằng chứng: I-025–I-027, khóa file và cột kiểm ghi trong `ket-qua/issue_list.csv`.
- TODO-2 kiểm synthetic trong test, rò rỉ người train/test và thiếu phủ ma trận clip thật. I-028 ghi P002 bị rò rỉ; report còn ghi riêng 3 ảnh synthetic trong test và 3 ô phủ thiếu.
- Danh tính: I-022 tên file, I-023 GPS, I-024 biển số. Không gắn cờ riêng chữ “GPS tắt” khi không có tọa độ.
- Ô 4 tại `report/team/group_report.md`: CAB-B01 có 71 cờ (29 hồ sơ, 22 DMS, 20 OMS), 48 mức cao. Quyết định Hold & Rework dẫn mã issue; dữ liệu đầu vào giữ nguyên để Coach tái tạo.
- Lô luyện phần bắt buộc đạt precision/recall 100% (26/26, 40/40 điểm script); điểm cộng có recall 100% nhưng precision chỉ 45,5%.

## Điều rút ra

Synthetic không cần phiếu; kiểm thiếu phiếu trên mọi dòng sẽ báo nhầm. Các clip cùng phiếu không hợp lệ phải rà theo consent_id, thay vì chỉ sửa một clip đại diện trong issue list. Regex không bắt hết thông tin định danh tự do; cần kiểm thêm mẫu không bị cờ trước Release.

## Xác nhận trước nộp

Đây là bản tổng hợp theo phân công và bằng chứng có sẵn trong repo. Thành viên cần xem lại bằng chứng, xác nhận phần việc thực tế và tự điền Ô 5 tại `local/tu_cham_2A202603287.csv` trước khi nộp riêng qua LMS.
