# Khai báo sử dụng công cụ AI — AI_USAGE

Nhóm M8 khai báo đầy đủ các công cụ AI đã dùng, phạm vi sử dụng, nội dung do AI hỗ trợ và cách các
thành viên kiểm tra, chịu trách nhiệm về kết quả.

## 1. Phân biệt hai vai trò của AI trong đề tài

| Vai trò | Công cụ | Vị trí |
|---|---|---|
| **Đối tượng nghiên cứu** | GLM-5.3 (gọi qua endpoint nội bộ GreenNode) và Qwen3.5-4B (mô hình thứ hai, so sánh) | Thành phần **sinh bản vá và sinh kiểm thử** bên trong hệ thống FixAssist. Đây chính là cái được đo trong RQ1–RQ4. |
| **Trợ lý phát triển** | Claude Code (Anthropic) | Hỗ trợ nhóm trong quá trình lập trình và soạn tài liệu, **không** tham gia sinh kết quả thực nghiệm. |

Việc tách bạch này quan trọng: mô hình sinh bản vá là *khách thể* được đánh giá; trợ lý lập trình chỉ là
*công cụ* giúp nhóm viết phần mềm và báo cáo, giống như IDE hay trình gỡ lỗi.

## 2. AI với vai trò đối tượng nghiên cứu (GLM-5.3, Qwen3.5-4B)

- Mô hình chỉ được phép **sinh diff và sinh test/check**; harness chạy, chấm và quyết định. Mô hình
  không tự báo PASS/FAIL (nguyên tắc thiết kế của hệ thống).
- Ghi rõ trong báo cáo và config: tên và phiên bản mô hình, endpoint, `temperature=0.2`, `max_attempts=3`,
  số lượt chạy, số lần thử lại, token và thời gian mỗi lượt.
- Các lượt đo RQ1–RQ3 do **trưởng nhóm khởi chạy** bằng `run.py` và `scripts/rerun_matrix.py`; mọi bảng
  RQ1–RQ3 sinh bằng `eval/make_tables.py` từ tệp JSON kết quả đi kèm mã nguồn.
- Dữ liệu và endpoint của GreenNode không được công bố; phần liên quan GreenNode chỉ công bố dạng bảng
  tổng hợp đã ẩn danh.

## 3. AI với vai trò trợ lý phát triển (Claude Code)

Trong quá trình phát triển, nhóm dùng trợ lý lập trình Claude Code để:

- viết và chỉnh sửa mã nguồn các mô-đun;
- viết các ca kiểm thử (unit test) và test hồi quy;
- rà soát pull request, tìm lỗi lập trình và đề xuất cải tiến;
- rà soát câu chữ, định dạng bảng biểu và thuật ngữ trong báo cáo, bài báo.

**Mọi thay đổi do thành viên phụ trách phần đó đọc lại, kiểm tra và chịu trách nhiệm trước khi hợp nhất.**
Trợ lý không tự quyết định hợp nhất mã, không tự chạy các lượt đo thực nghiệm, và không sinh ra số liệu
được báo cáo. Mỗi thành viên nắm vững, giải thích được và chịu trách nhiệm về phần việc của mình, kể cả
phần được xây dựng với sự hỗ trợ của AI.

## 4. Cam kết về tính toàn vẹn

- Toàn bộ thiết kế nghiên cứu, lựa chọn phương pháp, phân tích thống kê, diễn giải kết quả và kết luận do
  nhóm thực hiện và chịu trách nhiệm.
- Số liệu báo cáo là kết quả đo thật, sinh từ script trên dữ liệu đi kèm; không có số nào được tạo thủ
  công. Riêng khảo sát người dùng (pilot) được trình bày kèm giới hạn và được xếp là kết quả **thăm dò**.
- Không đưa khóa API, thông tin đăng nhập, dữ liệu cá nhân, mã nguồn nội bộ hay nội dung prompt chứa thông
  tin doanh nghiệp lên kho công khai.

Chi tiết phân công từng thành viên: xem `CONTRIBUTIONS.md`. Đối chiếu xử lý các nhận xét của giảng viên:
xem `REVIEW_RESPONSE.md`.
