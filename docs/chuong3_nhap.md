# CHƯƠNG 3. QUY TRÌNH SỬA LỖI VÀ ĐỀ XUẤT FIXASSIST

Bản nháp v2 — cập nhật sau họp — phụ trách: @nguyenhue123.

## 3.1. Bối cảnh và mục tiêu

Chương này mô tả quy trình sửa lỗi và review Merge Request (MR) tại nhóm GreenNode, dựa trên [phỏng vấn leader ngày 06/11/2026](asis_interview.md). Mục tiêu của FixAssist là giảm thời gian review và số lần phải debug thủ công, đồng thời giữ quyền quyết định merge cho Leader.

Theo phỏng vấn, bug nhỏ thường mất vài giờ, bug lớn khoảng 1–2 ngày để xử lý. Đây là ước lượng thời gian **sửa bug**, chưa phải số đo thời gian review. Repo `mini-claim` chỉ là dữ liệu mô phỏng để thử công cụ, không phải quy trình nghiệp vụ được khảo sát.

## 3.2. Quy trình hiện tại (as-is)

Nguồn chỉnh sửa: [asis.drawio](asis.drawio).

![Hình 3.1. Quy trình as-is; hai ô viền đỏ là điểm nghẽn.](asis.png)

1. BE báo lỗi qua nhóm chat, kèm file hoặc dữ liệu gây lỗi.
2. Dev dùng debugger để tái hiện, sau đó sửa code; có thể dùng Claude hỗ trợ tìm lỗi và viết patch.
3. Dev đọc lại code, debug và viết test; chạy test trên code cũ để chắc test bắt được lỗi, rồi kiểm tra bản đã sửa.
4. Dev commit và mở/cập nhật MR. Leader đọc patch, dùng IDE tìm nơi gọi hàm và có thể tải code về chạy thử/debug.
5. Nếu chưa đạt, Leader yêu cầu sửa. Nếu chấp thuận, merge dev → staging và kiểm thử; phát hiện regression thì báo lỗi lại.

Hai điểm nghẽn là **tái hiện lỗi thủ công** và **review ảnh hưởng module khác chưa có checklist**. Nhóm đã có viết test; phần cần cải tiến là tự động hóa và tập hợp bằng chứng để giảm thao tác lặp.

## 3.3. Quy trình khi có FixAssist (to-be)

Nguồn chỉnh sửa: [tobe.drawio](tobe.drawio). Đây là quy trình mục tiêu sau họp, chưa phải toàn bộ chức năng đã triển khai.

![Hình 3.2. Quy trình to-be với Validator, hai cổng và Leader quyết định.](tobe.png)

Luồng chính: **Báo lỗi → Agent sinh patch → Validator và Cổng 1 → Cổng 2 → comment MR → Leader quyết định.**

### Cổng 1: chứng minh test bắt đúng lỗi

Dev chuẩn bị mô tả lỗi, dữ liệu tái hiện, commit lỗi và các file liên quan. Agent sinh patch; **Validator** sinh hoặc kiểm tra test. Bộ chạy test thực thi cùng một test trên:

- **B:** code trước khi sửa — test phải FAIL vì đúng lỗi được báo.
- **S:** code sau khi áp patch — test phải PASS.

Nếu chưa đạt, hệ thống gửi feedback để sửa patch và/hoặc test. Tối đa **8 lần thử tổng cộng**: đạt thì dừng sớm; hết lượt 8 chưa đạt thì trả lỗi kèm log để Dev xử lý. Lượt đã bắt đầu nhưng timeout vẫn tính vào ngân sách; chỉ sinh lại test cũng không được vượt giới hạn này.

Có timeout riêng cho sinh patch/test và chạy test. Timeout hoặc lỗi môi trường **không được coi là FAIL@B hợp lệ**. Số giây timeout chưa chốt, sẽ đặt qua cấu hình. Validator là thành phần phần mềm; kết quả PASS/FAIL phải do bộ chạy test ghi nhận.

### Cổng 2: kiểm tra ảnh hưởng của patch

Cổng 2 mở hai nhánh chạy **song song trên cùng B/S**:

| Nhánh | Công việc |
|---|---|
| Rule-based | Quy tắc lập trình sẵn kiểm tra khai báo hàm, tham số và nơi gọi hàm (caller) |
| LLM | Đọc code/patch để đánh giá thêm ảnh hưởng về hành vi và các phần liên quan |

Hệ thống chờ hai nhánh hoàn tất hoặc ghi nhận lỗi/timeout, rồi tổng hợp. Báo cáo giữ riêng nhãn và lý do của từng nhánh. **Nếu rule trả HIGH thì nhãn cuối luôn HIGH**, dù LLM đánh giá thấp hơn hoặc bị lỗi. Cách tổng hợp các trường hợp rule không HIGH còn cần nhóm chốt; không coi kết quả thiếu là LOW.

| Nhãn | Ý nghĩa của phân tích rule hiện tại |
|---|---|
| LOW | Không phát hiện đổi khai báo hàm; chưa đủ để khẳng định patch hoàn toàn an toàn |
| REVIEW | Có thay đổi cần người review xem thêm |
| HIGH | Phát hiện nơi gọi hàm không còn tương thích |
| INCONCLUSIVE | Chưa đủ cơ sở kết luận |

### Comment MR và quyết định của Leader

Dev mở/cập nhật MR, đính kèm bằng chứng. Comment mục tiêu gồm kết quả B/S, số lần thử, nhãn rule, nhãn LLM, nhãn cuối và lý do. **FixAssist chỉ comment, không merge.**

Leader xem patch và bằng chứng để yêu cầu sửa hoặc chấp thuận merge. Kiểm thử staging vẫn được giữ; nếu có regression thì báo lại. Leader có thể yêu cầu một lượt kiểm chứng mới sau khi Dev sửa, nhưng hệ thống không tự reset bộ đếm để vượt 8 lần.

## 3.4. Chỉ số đánh giá

| Chỉ số | Cách đo |
|---|---|
| Thời gian review/MR | Cộng số phút Leader đọc patch, kiểm caller và chạy thử/debug; tách thời gian chờ Dev/CI |
| Số lần debug thủ công/MR | Đếm số phiên debug phục vụ review; nhiều lần bấm step trong cùng phiên chỉ tính một lần |

So sánh trước/sau trên các MR có độ phức tạp tương đương, ưu tiên cùng reviewer. Ghi số MR, trung vị và khoảng thời gian; ghi riêng số lần checkout nếu cần. Thời gian bot chạy không tính vào thời gian review chủ động.

| MR / loại bug | As-is / to-be | Phút review | Số phiên debug | Ghi chú |
|---|---|---:|---:|---|
| [Điền khi thử nghiệm] | [Điền] | [Điền] | [Điền] | [Điền] |

Chưa có dữ liệu thử nghiệm nên chưa công bố phần trăm cải thiện. Các ca kiểm cho từng cổng và toàn luồng nằm trong [test_plan.md](test_plan.md).

## 3.5. Phạm vi hiện thực và nội dung cần chốt

Mã nền đã có kiểm chứng B/S, phân tích rule-based và công cụ comment Cổng 2 riêng. Mode `agentic` có fixer/validator, nhưng cấu hình mẫu vẫn là 3 lần; chưa đủ luồng v2 gồm 8 lần thử và LLM Cổng 2 song song. Bản nháp này mô tả yêu cầu mới, chưa khẳng định mã đã đáp ứng.

Rule hiện tại còn hạn chế với thay đổi ngữ nghĩa hoặc kiểu trả về; Cổng 1 cần tránh nhận nhầm lỗi thu thập test trên B thành bằng chứng bắt bug. Nhóm cần chốt số giây timeout, cách tổng hợp nhãn khi rule không HIGH và phạm vi demo GitLab thật/mock.

Nguồn: [phỏng vấn as-is](asis_interview.md), [kiến trúc](architecture.md), mã nguồn tại nền `1df13ca` và kết luận sau họp do người dùng cung cấp. Kiểm tra tài liệu xem [validation_issue27.md](validation_issue27.md).
