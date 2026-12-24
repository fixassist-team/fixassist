# So sánh as-is và to-be

| Bước | As-is | To-be | Thay đổi |
|---|---|---|---|
| Nhận lỗi | BE báo qua chat | Giữ chat, chuẩn hóa mô tả/input/commit lỗi | Giữ và bổ sung thông tin |
| Tái hiện, sửa lỗi | Dev debug, có thể nhờ Claude | Agent và Validator hỗ trợ tạo patch/test | Rút ngắn thao tác lặp; vẫn xử lý tay khi cần |
| Chạy test trên code cũ/mới | Dev thực hiện thủ công | Cổng 1 tự chạy B/S, có timeout; validator được chạy thử kiểm thử trên mã lỗi tối đa 8 lần (khác với giới hạn tối đa 3 vòng sinh bản vá của vòng phản hồi) | Bỏ thao tác chạy tay khỏi luồng chính khi tự động hóa được |
| Tìm ảnh hưởng module khác | Leader dùng IDE, tải code về debug | Rule và LLM kiểm tra song song, nêu caller/lý do | Rút ngắn tìm kiếm; Leader vẫn kiểm tra bổ sung |
| Gom bằng chứng review | Thông tin nằm ở patch/test và log riêng | Đưa kết quả lên MR | Bổ sung báo cáo thống nhất |
| Quyết định merge | Leader quyết định | Leader quyết định | Giữ nguyên |
| Kiểm thử staging | Test và báo lại khi có regression | Tiếp tục thực hiện | Giữ nguyên |

Đây là lợi ích **kỳ vọng**, chưa phải kết quả đã đo. Hai cổng hỗ trợ review, không thay toàn bộ kiểm thử và trách nhiệm của con người.
