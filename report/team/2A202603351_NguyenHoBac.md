# Báo cáo cá nhân · Day 23

- MSSV: 2A202603351
- Họ và tên: Nguyễn Hồ Bắc
- Tên nhóm: MinhMayMan (K5-L2)

## Phần việc và bằng chứng

- Cài đặt quy tắc kiểm tra Hồ sơ và tích hợp toàn bộ `src/kiem_cabin.py`:
  - **TODO-1 (`todo1_hoso_phieu`)**: chỉ kiểm phiếu cho `source == "real"` (bỏ `hoso_thieu_phieu_co_ban` để loại bỏ 21 cờ nhầm trên ảnh synthetic), kiểm đủ `thieu_phieu`, `phieu_khong_ton_tai`, `phieu_sai_nguoi`, `phieu_khong_hop_le` (6 ô tick, `nguoi_tick == "nguoi_tham_gia"`, `trang_thai != "da_rut"`).
  - **TODO-2 (`todo2_hoso_chia_tap_ma_tran`)**: phát hiện `synth_trong_test`, `ro_ri_nguoi` giữa `train`/`test`, và đếm ma trận phủ clip thật `o_thieu` theo `muc_tieu.json`.
  - **Danh tính nâng cao (`tuychon_danh_tinh_nang_cao`)**: bắt tên chữ thường, toạ độ GPS không kèm chữ `GPS`, biển số xe (`30A-512.34`), đồng thời tránh cờ nhầm ghi chú `"GPS tắt"`.
- Kiểm tay bảng `manifest.csv`, `phieu_dong_y.csv`, `chia_tap.csv` cho **7 cờ Hồ sơ trọng yếu** (`I-022`–`I-028`) trong `ket-qua/issue_list.csv`.
- Chạy kiểm thử toàn bộ script trên `luyen/CAB-L01` (đạt 40/40 bắt buộc, 5/5 điểm cộng), sinh `ket-qua/report_CAB-B01.csv` và tổng hợp Ô 4 trong `report/team/group_report.md`.

## Điều rút ra

- **Cờ nhầm do hiểu sai ngữ cảnh dữ liệu**: Ban đầu `hoso_thieu_phieu_co_ban` báo nhầm 21 cờ trên ảnh synthetic (vốn không có người thật nên không cần phiếu đồng ý), và regex `GPS` báo nhầm dòng ghi chú `"GPS tắt"`. Việc đối chiếu chặt với guideline và tách `source == "real"` cùng regex bắt đúng cặp số toạ độ đã đẩy precision phần bắt buộc lên 100% trên lô luyện.
- **Lỗi có thể bỏ lọt ở hồ sơ**: Regex không thể bắt hết thông tin nhạy cảm viết dạng tự do (ví dụ biệt danh hoặc địa danh không kèm toạ độ), do đó vẫn cần bước rà soát thủ công ngẫu nhiên các dòng không bị cờ trước khi quyết định `Release`.
