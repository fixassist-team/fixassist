# Hồ sơ quy trình — issue #27

Owner: @nguyenhue123 · Phiên bản v1, ngày 16/11/2026 · Trạng thái: chờ nhóm review.

**Cập nhật to-be/chương 3 v2 sau họp:** Validator G1, timeout sinh/chạy test, tối đa 8 lần thử rồi trả lỗi nếu chưa đạt FAIL@B–PASS@S; G2 rule-based và LLM chạy song song, rule HIGH luôn giữ HIGH. Đã cập nhật PNG; test plan được gộp thành bản dễ đọc gồm 26 ca chính. Số giây timeout và ma trận nhãn G2 ngoài rule HIGH chưa chốt; đây là yêu cầu tài liệu, chưa triển khai vào mã ứng dụng.

| Sản phẩm | Nội dung / cách dùng |
|---|---|
| [asis.drawio](asis.drawio) | BPMN hiện trạng, dựa trên phỏng vấn leader 06/11 |
| [tobe.drawio](tobe.drawio) | BPMN mục tiêu có hai cổng, phản hồi hữu hạn và reviewer quyết định |
| [asis.png](asis.png), [tobe.png](tobe.png) | Ảnh xuất kèm sơ đồ, chữ tiếng Việt đầy đủ; dùng để chèn báo cáo |
| [chuong3_nhap.md](chuong3_nhap.md) | Nháp chương 3: mô tả hai quy trình và chỉ số đánh giá |
| [so_sanh_asis_tobe.md](so_sanh_asis_tobe.md) | Bảng so sánh riêng, không nằm trong nháp chương 3 |
| [test_plan.md](test_plan.md) | Test plan v1: từng cổng, tích hợp, E2E, tiêu chí và mẫu ghi kết quả |

Mở `.drawio` bằng diagrams.net: **File → Open From → Device**. Các hình, lane và đường nối đều chỉnh sửa được. Sơ đồ dùng ký pháp BPMN để mô tả nghiệp vụ, không phải file BPMN 2.0 XML để chạy trên workflow engine. Khi chèn báo cáo: xuất SVG/PDF từ diagrams.net, lấy tiêu đề và chú giải ở cuối mỗi sơ đồ. Bản xem nhanh SVG nằm tại [asis.svg](asis.svg) và [tobe.svg](tobe.svg).

Bộ nộp đúng tên: `docs/asis.drawio`, `docs/tobe.drawio`, `docs/asis.png`, `docs/tobe.png`, `docs/chuong3_nhap.md`. PNG được xuất từ SVG dùng chung dữ liệu tọa độ và nội dung với draw.io, ở tỷ lệ 2×, font Arial hỗ trợ tiếng Việt. Tái tạo bằng `python docs/_build_issue27_diagrams.py`, sau đó `python docs/_export_issue27_png.py` (cần Pillow và font Arial; dùng `--font-dir` nếu font ở vị trí khác).

Nguồn ưu tiên: [phỏng vấn](asis_interview.md), mã nguồn và test tại commit nền `1df13ca`, [kiến trúc](architecture.md), [spec proxy](mini_claim_spec.md). `mini-claim` là bộ dữ liệu mô phỏng để đánh giá công cụ sửa lỗi; quy trình nghiệp vụ của đề tài là xử lý bug và review MR, không phải quy trình duyệt bảo hiểm.

Issue #27 do người nhận cung cấp yêu cầu hạn **18/11/2026** và demo **20/11/2026**. Có mâu thuẫn lịch: 18/11 là **thứ Tư**, trong khi ghi chú ghi “họp T3”. Giữ hạn theo ngày và nhờ leader xác nhận buổi họp, không tự đổi hạn sang 17/11.

Bộ tài liệu hiện gồm sơ đồ, ảnh PNG, nháp chương 3 và test plan theo phạm vi người dùng giữ lại. Chưa push/PR; kết quả kiểm tra thực tế và giới hạn môi trường được ghi trong test plan.
