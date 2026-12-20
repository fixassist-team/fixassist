# Đề xuất nghiên cứu tiếp theo — Research Blueprint

Đề tài 04-TT · FixAssist: sửa lỗi phần mềm bằng LLM với hai cổng kiểm chứng · Nhóm M8 (IT5440).
Tài liệu dài ~2–3 trang theo bảy nội dung giảng viên yêu cầu; là định hướng nếu nhóm tiếp tục sau học phần.

## 1. Kết quả nghiên cứu và sản phẩm có thể kế thừa

- **Công cụ FixAssist (V1.0):** hai engine sinh bản vá (agentic trên LangGraph, procedural baseline) dùng
  chung một harness; hai cổng kiểm chứng — Cổng 1 (bằng chứng kiểm thử FAIL@B/PASS@S) và Cổng 2 (phân tích
  tác động nơi gọi dựa AST, lai rule + LLM) — và đường đi từ Issue/MR đến bình luận, **không bao giờ tự merge**.
- **Khung đo lường đã kiểm chứng:** ma trận nhầm lẫn cho bài toán đề xuất bản vá (độ chính xác đề xuất,
  chấp nhận sai, từ chối sai), khoảng Wilson, kiểm định McNemar ghép cặp, nhánh đối chứng gate+resample.
- **Dữ liệu và kịch bản tái lập:** bốn benchmark (mini-claim, QuixBugs, BugsInPy, GreenNode ẩn danh),
  script sinh bảng, gói tái lập (`REPRODUCE.md`); kết quả replay 30 commit và shadow 14 MR thật tại GreenNode.
- **Phát hiện phương pháp luận:** giá trị của cổng là **lọc** (nâng độ chính xác của đề xuất) chứ không
  tự nâng chất lượng sinh; phản hồi chủ yếu **giảm từ chối nhầm**. Đây là kết quả kế thừa được cho các hệ
  thống APR có người trong vòng lặp.

## 2. Hạn chế khoa học và kỹ thuật còn tồn tại

- Cổng 1 chạy kiểm thử offline nên chỉ kiểm chứng được lỗi logic tất định; lỗi phụ thuộc môi trường chạy
  thật (prompt, mô hình thị giác, dịch vụ ngoài) nằm ngoài tầm.
- Recall của Cổng 2 còn sót các thay đổi mà chữ ký bề mặt không đổi (đổi kiểu trả về); tập ground truth do
  chính nhóm dựng, cỡ nhỏ (12 ca dương).
- Đánh giá người dùng (pilot) mới ở mức **thăm dò**: cỡ mẫu nhỏ, có tác giả trong nhóm rà soát, thời gian
  review là ước lượng chứ chưa đo bằng đồng hồ.
- Kết quả chính dựa trên một mô hình (GLM-5.3); mô hình thứ hai (Qwen3.5-4B) chỉ là mô hình nhỏ.
- Chưa có số đo trên quy trình thật **sau khi bật bot** (thời gian tới merge, số vòng review, regression lọt).

## 3. Câu hỏi nghiên cứu và đóng góp mới dự kiến

- **RQ-A:** Cổng 2 lai rule+LLM có giữ được precision 1,00 khi recall tăng trên tập lỗi đổi-chữ-ký **tự
  nhiên** (không do nhóm dựng) không?
- **RQ-B:** Bằng chứng hai cổng ảnh hưởng thế nào đến thời gian tới merge và tỉ lệ regression lọt trong
  một quý vận hành thật, so với nhóm chứng?
- **RQ-C:** Cơ chế sinh kiểm thử tái hiện có khái quát sang ngôn ngữ/kho khác (không chỉ Python) không?
- Đóng góp mới dự kiến: một **bộ ground truth đổi-chữ-ký tự nhiên** có nhãn độc lập; một **nghiên cứu
  trường hợp dọc** (longitudinal) về tác động của cổng trên quy trình review thật.

## 4. Phương án hoàn thiện công cụ và mở rộng triển khai tại doanh nghiệp

- Chạy **shadow liên tục** (không post) trên luồng MR thật của Phòng IDP trong 2–4 tuần, ghi nhật ký số MR,
  số kết luận có bằng chứng, phản hồi của reviewer.
- Bổ sung bảng điều khiển (dashboard) tổng hợp kết luận của bot để reviewer tra cứu.
- Mở rộng Cổng 2 sang phân tích liên-module sâu hơn (kiểu dữ liệu, hợp đồng), bổ sung kiểm thử tính chất.
- Chuẩn hoá cấu hình để nhóm khác trong công ty cài và vận hành độc lập (đã có Docker + INSTALL/USAGE).

## 5. Thực nghiệm, phương pháp đối chứng và dữ liệu cần bổ sung

- Thiết kế thử nghiệm có **nhóm chứng** (MR xử lý theo quy trình cũ) so với MR có bình luận của bot; đo
  thời gian tới merge, số vòng review, regression lọt.
- Pilot người dùng **đúng chuẩn**: ≥ 6 reviewer độc lập ngoài nhóm, thiết kế within-subject hình vuông
  Latin, ghi phiếu từng quyết định và thời gian bằng công cụ, báo Cohen κ giữa hai người đọc tay.
- Mở rộng benchmark lỗi đổi-chữ-ký tự nhiên; thử thêm một mô hình lớn thứ hai ngoài GLM.
- Bổ sung dữ liệu thô (ẩn danh) để bên thứ ba kiểm chứng.

## 6. Hội nghị hoặc tạp chí dự kiến và lý do lựa chọn

- **Bước 1:** công bố bản tiền ấn phẩm trên **arXiv** (đã có bản tiếng Anh ở `Paper_en/`) để ghi nhận thời
  điểm và lấy phản hồi.
- **Bước 2 (tool track / industry track):** các hội nghị kỹ nghệ phần mềm có nhánh công cụ hoặc thực
  nghiệm công nghiệp như **SANER, ICSME, ASE (tool/industry)** — phù hợp vì FixAssist là công cụ có triển
  khai thật và nhấn mạnh tính kiểm chứng, thực dụng.
- **Bước 3 (nếu mở rộng đủ):** nghiên cứu trường hợp dọc hướng tới tạp chí Q2/Q1 về kỹ nghệ phần mềm thực
  nghiệm (ví dụ EMSE). Việc chọn cụ thể sẽ thống nhất với giảng viên và tuân thủ phạm vi cho phép công bố
  số liệu của doanh nghiệp.

## 7. Thành viên đăng ký tiếp tục, nhiệm vụ và tiến độ thực hiện

Danh sách dưới là **dự kiến theo vai trò**; thành viên đăng ký chính thức với trưởng nhóm sau khi kết thúc
học phần (theo thông báo của giảng viên). Tiến độ tính từ sau buổi bảo vệ.

| Thành viên (vai trò) | Nhiệm vụ tiếp theo dự kiến | Mốc |
|---|---|---|
| Trưởng nhóm (kiến trúc, điều phối) | Thiết kế thử nghiệm có nhóm chứng; điều phối bản arXiv | Tháng 1–2 |
| Cổng 2 & CI | Shadow liên tục 2–4 tuần; dashboard kết luận | Tháng 1–3 |
| Thực nghiệm & phân tích | Benchmark đổi-chữ-ký tự nhiên; mô hình lớn thứ hai | Tháng 2–3 |
| Khảo sát & đánh giá người dùng | Pilot ≥ 6 reviewer độc lập + κ; phỏng vấn ngoài nhóm | Tháng 2–4 |
| Cổng 1 / lý thuyết | Mở rộng sinh kiểm thử tái hiện sang kho/ngôn ngữ khác | Tháng 3–4 |

> Ghi chú: mục này là định hướng, có thể điều chỉnh theo nguyện vọng thực tế của thành viên và trao đổi với
> giảng viên về khả năng, khối lượng và phương án công bố.
