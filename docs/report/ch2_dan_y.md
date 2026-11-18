# Dàn ý Chương 2. Cơ sở lý thuyết (issue #23)

Phạm vi: báo cáo đầy đủ của Đề tài **4TT** (Chương 12, IT5440). Chương 2 trình bày lý thuyết đủ để người đọc hiểu FixAssist làm gì và vì sao; phần hiện thực để ở Chương 3, thực nghiệm ở Chương 4.

Quy ước (theo Hướng dẫn tiểu luận, §III.1.2): đánh số tối đa 4 cấp; nhóm nào chia nhỏ thì phải có ≥ 2 mục con; bảng có tên ở trên, hình có tên ở dưới, đánh số theo chương (Bảng 2.1, Hình 2.1); trích dẫn kiểu IEEE `[n]`, chỉ liệt kê tài liệu có trích. Dự kiến dài **15–20 trang**.

**Từ khóa chính:** sửa lỗi chương trình tự động (APR); sửa lỗi bằng mô hình ngôn ngữ lớn (LLM-based repair); agent dùng công cụ (tool-augmented agent); kiểm chứng bản vá (patch validation); bản vá quá khớp (patch overfitting); test tái hiện lỗi (reproduction test); bằng chứng kiểm chứng B/S/G; phân tích tác động thay đổi (change impact analysis); đồ thị gọi hàm (call graph); tái cấu trúc bảo toàn hành vi (behavior-preserving refactoring); con người duyệt bản vá (human-in-the-loop).

---

## 2.1 Sửa lỗi chương trình tự động
*Đề cương môn học: 12.1, 12.2, 12.3, 12.8.*

### 2.1.1 Từ phát hiện, định vị lỗi đến sửa lỗi
- Quy trình chung: phát hiện → định vị lỗi → sinh bản vá → kiểm chứng → duyệt và tích hợp.
- Định nghĩa dùng xuyên suốt báo cáo: **B** (mã có lỗi), **S** (B + bản vá ứng viên), **G** (bản sửa chuẩn, chỉ dùng khi đánh giá); bản vá *plausible* (qua test hiện có) và bản vá *correct* (đúng ý định).
- Đầu vào thực tế tại GreenNode: ticket lỗi + repo, thường **không** chỉ ra file lỗi. Điều này dẫn tới §2.2.3.
- Hình 2.1: quy trình APR tổng quát (vẽ lại theo luồng "localize → generate → validate" của [1, Hình 2]).

### 2.1.2 Các kỹ thuật sửa lỗi truyền thống
- Ba nhóm: generate-and-validate (tìm kiếm/đột biến), dựa trên ngữ nghĩa (ràng buộc + bộ giải), dựa trên mẫu sửa.
- Chỉ trình bày ngắn (1–2 trang) để làm nền cho §2.2. **Cần bổ sung nguồn**: gợi ý GenProg, SemFix, Angelix (chưa kiểm tra; nhóm phải đọc trước khi trích).

### 2.1.3 Bản vá quá khớp và bản vá "có vẻ đúng"
- Test yếu cho phép bản vá qua hết test mà vẫn sai [5]; mức độ thực tế của vấn đề quá khớp [6]; issue "đã giải" trên SWE-bench nhưng sửa chưa đúng [7].
- Hệ quả cho thiết kế: chỉ "qua test" là chưa đủ, cần bằng chứng test **chạm đúng lỗi**. Đây là động cơ của Cổng 1 (§2.3).

## 2.2 Sửa lỗi bằng LLM: taxonomy và các paradigm
*Đề cương: 12.9; 13.9 (thiết kế prompt), 13.10 (ảo giác, giới hạn ngữ cảnh); 14.8.* Nguồn chính: khảo sát [1].

### 2.2.1 Luật phân loại hai câu hỏi và bốn paradigm
- Q1 parameter adaptation → **Fine-Tuning**; Q2 runtime control → **Prompting / Procedural / Agentic** [1, Hình 1, tr.2; tr.13–15].
- Các chiều mã hoá: parameter adaptation, runtime control authority, generation pattern, thẻ bằng chứng phụ, kịch bản [1, Bảng 3].
- Phân bố 66 hệ thống: 21 / 17 / 15 / 13 [1, Bảng 8].
- Hình 2.2: sơ đồ taxonomy (vẽ lại [1, Hình 1], ghi nguồn).

### 2.2.2 Paradigm Procedural
- Định nghĩa: người thiết kế cố định thứ tự bước, công cụ, chính sách thử lại và ngân sách dừng [1, tr.15]; "reproducible outcomes and predictable costs" [1, tr.27].
- Subtype: Test-Feedback Loop (ChatRepair [8]), Scripted Tool Loop (Agentless [9]), Human-in-the-Loop.
- Điểm mạnh và giới hạn: chi phí kiểm soát được, tái lập được; phụ thuộc vào ngữ cảnh do người chuẩn bị [1, tr.31].

### 2.2.3 Paradigm Agentic
- Định nghĩa: LLM chọn hành động/công cụ, rẽ nhánh, sinh lại hoặc dừng [1, tr.15]; tiêu chí ngắn "handwritten logic vs. model-driven choice" [1, tr.31].
- Ba subtype: **Tool-Augmented Agent** (SWE-agent [10], AutoCodeRover [11], RepairAgent [12]), **LLM-Gated Review** (SpecRover [13], Abstain and Validate [14]), Self-Controlled System.
- Agentic chiếm 8/13 hệ thống sửa lỗi mức repository [1, Bảng 9, tr.35], phù hợp đầu vào ticket ở §2.1.1.
- Giới hạn: "token cost, tool latency, context drift, and unstable control loops" [1, tr.35]; hai lần chạy có thể khác chuỗi công cụ [1, tr.42].

### 2.2.4 So sánh Procedural và Agentic, khoảng trống nghiên cứu
- Bảng 2.1: so sánh theo các trục ai điều khiển, nguồn ngữ cảnh, chi phí, tính tái lập, phạm vi bài toán, rủi ro.
- **Khoảng trống:** "no model-controlled cross-paradigm comparison exists" [1, tr.41]. Các con số giữa bài/paradigm không so trực tiếp được.
- Khuyến nghị của khảo sát: tối ưu "success per unit budget", dùng pipeline scripted đơn giản cho bug dễ [1, tr.43].
- Câu chuyển sang Chương 3: FixAssist chạy **cả hai** engine trên cùng bug, model, cổng và ngân sách, nên lấp đúng khoảng trống này (gắn với RQ, xem cuối file).

## 2.3 Kiểm chứng bản vá
*Đề cương: 12.5, 12.7; 9.8 (test oracle), 9.9 (chọn test hồi quy), 9.10 (độ đầy đủ của test); 15.8.*

### 2.3.1 Kiểm chứng bằng thực thi và kiểm thử hồi quy
- Chạy test trên bản vá; kiểm thử hồi quy có chọn lọc; bài toán oracle khi test do LLM sinh.
- 39/66 hệ thống dùng kiểm chứng ngoài test công khai; chỉ 10/66 có cổng chấp nhận tường minh [1, Bảng 19–20].
- Khuyến nghị "separate generation from acceptance" bằng tín hiệu độc lập [1, tr.43]. Đây là nguyên tắc thiết kế của FixAssist.

### 2.3.2 Bằng chứng kiểm chứng B/S/G
- Phương pháp replay test của agent trên B/S/G và 7 vai bằng chứng [2, §3.4].
- Kết quả chính: **46,0%** bằng chứng dương mà agent thu được không kiểm tra đúng lỗi; phản hồi có cấu trúc giảm EIC **7,79 điểm %** so với nhắc nhở tĩnh [2].
- Lưu ý thuật ngữ: vai `misleading` trong FixAssist ≠ *candidate-specific* của [2]. Cần thống nhất trước khi viết.
- Hình 2.3: ma trận FAIL/PASS tại B, S, G → vai bằng chứng.

### 2.3.3 Test tái hiện lỗi do LLM sinh
- Reproducer test chạy trên bản gốc và bản vá trong SpecRover [13]; rủi ro test "smoke", test fail vì ImportError, mock chính hàm lỗi.
- Phân biệt **sinh** bằng chứng (LLM) với **chấm** bằng chứng (code tất định). Điểm này quyết định FixAssist không thuộc LLM-Gated Review.

## 2.4 Tái cấu trúc và phân tích tác động thay đổi
*Đề cương: 12.6; 2.3 (tiền/hậu điều kiện, bất biến); 4.6 (xây dựng call graph); 7.6 (phân tích tác động bằng slicing).*

### 2.4.1 Tái cấu trúc bảo toàn hành vi và hợp đồng của hàm
- Tái cấu trúc là phép biến đổi giữ hành vi; hợp đồng gồm chữ ký, tiền/hậu điều kiện, kiểu trả về, loại exception.
- Khác biệt với sửa lỗi: bản sửa lỗi *cố ý* đổi hành vi bên trong hàm, nên phải giữ hợp đồng với caller.

### 2.4.2 Đồ thị gọi hàm và phân tích tác động
- Xây call graph từ AST (import, alias, method trong class); giới hạn với Python động (`getattr`, `*args`, `import *`) → INCONCLUSIVE.
- Phân tích tác động: từ thay đổi chữ ký tìm tập caller bị ảnh hưởng (liên hệ slicing ngược, 7.6).

### 2.4.3 Mức độ sẵn sàng tích hợp của thay đổi do LLM sinh
- RippleRef [3]: thang LOW / REVIEW / HIGH / INCONCLUSIVE; 93,8% ứng viên bị xếp HIGH (quá nhiễu) do dùng luật regex.
- Bài học cho Cổng 2: HIGH chỉ khi có bằng chứng caller hỏng trực tiếp; thiếu bằng chứng → INCONCLUSIVE chứ không phải LOW.

## 2.5 Con người duyệt bản vá trong quy trình công nghiệp
*Đề cương: 12.10; 14.10; 15.12.*
- Human-in-the-loop ở mức doanh nghiệp: HULA [15] (tích hợp Jira, có PR được merge), Abstain and Validate [14] (Google, lọc bản vá trước khi đưa cho người).
- Phân biệt: người là **người dùng cuối** của báo cáo (FixAssist: comment MR) ≠ người là **đầu vào vòng sửa** (Human-in-the-Loop theo [1]).
- Triết lý khoa học của nhóm (trích đề cương môn học, tr.2): "LLM/SLM có thể hỗ trợ sinh mã và giải thích, nhưng chỉ phân tích chương trình mới cung cấp bằng chứng độc lập để xác nhận tính đúng, an toàn và đáng tin cậy."

## 2.6 Vị trí của FixAssist trong lý thuyết
*Tổng hợp từ `docs/design_rationale.md`.*

### 2.6.1 Mã hoá FixAssist theo codebook của khảo sát
- Bảng 2.2: engine agentic (chính) = Agentic / Tool-Augmented Agent đặt trong vòng chấp nhận cố định; engine procedural (baseline) = Procedural / Test-Feedback Loop; cả hai không fine-tune.
- Vì sao không phải LLM-Gated Review: LLM chỉ sinh diff và check, harness chạy, chấm và quyết định [1, tr.15].
- Bảng 2.3: ánh xạ thành phần FixAssist ↔ ô taxonomy ↔ hệ thống tham chiếu (lấy từ §2 của design rationale).

### 2.6.2 Vì sao so sánh cả hai engine
- Agentic khớp bối cảnh repository, bỏ giả định định vị lỗi hoàn hảo, thấy caller trước khi sửa.
- Procedural là baseline tái lập được, rẻ, và là phương án dự phòng cho bug dễ [1, tr.43].
- Hai cổng dùng chung cho cả hai engine, nên khác biệt đo được chỉ đến từ cách sinh bản vá.
- Hình 2.4: hai engine chạy qua cùng Cổng 1, Cổng 2 (sơ đồ ở §4 của design rationale).

## 2.7 Kết chương
- Tóm tắt 3 ý: (1) qua test ≠ đúng → cần bằng chứng chạm lỗi; (2) agentic mạnh ở repo nhưng đắt và kém ổn định, chưa có so sánh có kiểm soát với procedural; (3) tác dụng phụ lên caller chưa được hệ thống nào chấm. Mỗi ý dẫn sang một thành phần ở Chương 3.

---

## Tài liệu tham khảo dự kiến (IEEE)
[1] B. Yang và cộng sự, "A survey of LLM-based software repair: Taxonomies, design paradigms, and applications," *ACM Trans. Softw. Eng. Methodol.*, 2026, arXiv:2506.23749.
[2] X. Xu và W. Wu, "Validation evidence in LLM repair agents: How much of what passes actually tests the bug?," *arXiv preprint arXiv:2607.28871*, 2026.
[3] M. Waseem, A. Ahmad và P. Abrahamsson, "When LLM-generated refactorings ripple: An empirical study of repository adoption readiness," *arXiv preprint arXiv:2610.24790*, 2026.
[4] C. E. Jimenez và cộng sự, "SWE-bench: Can language models resolve real-world GitHub issues?," in *Proc. ICLR*, 2024, arXiv:2310.06770.
[5] E. K. Smith, E. T. Barr, C. Le Goues và Y. Brun, "Is the cure worse than the disease? Overfitting in automated program repair," in *Proc. ESEC/FSE*, Bergamo, Italy, 2015, pp. 532–543.
[6] J. Petke và cộng sự, "The patch overfitting problem in automated program repair: Practical magnitude and a baseline for realistic benchmarking," in *Companion Proc. FSE*, 2024, pp. 452–456.
[7] Y. Wang, M. Pradel và Z. Liu, "Are 'solved issues' in SWE-bench really solved correctly? An empirical study," *arXiv preprint arXiv:2503.15223*, 2025.
[8] C. S. Xia và L. Zhang, "Automated program repair via conversation: Fixing 162 out of 337 bugs for $0.42 each using ChatGPT," in *Proc. ISSTA*, 2024, pp. 819–831.
[9] C. S. Xia và cộng sự, "Demystifying LLM-based software engineering agents," *Proc. ACM Softw. Eng.*, vol. 2, no. FSE, pp. 801–824, 2025.
[10] J. Yang và cộng sự, "SWE-agent: Agent-computer interfaces enable automated software engineering," in *Proc. NeurIPS*, vol. 37, 2024, pp. 50528–50652.
[11] Y. Zhang, H. Ruan, Z. Fan và A. Roychoudhury, "AutoCodeRover: Autonomous program improvement," in *Proc. ISSTA*, 2024, pp. 1592–1604.
[12] I. Bouzenia, P. Devanbu và M. Pradel, "RepairAgent: An autonomous, LLM-based agent for program repair," in *Proc. ICSE*, 2025, pp. 2188–2200.
[13] H. Ruan, Y. Zhang và A. Roychoudhury, "SpecRover: Code intent extraction via LLMs," in *Proc. ICSE*, 2025, pp. 963–974.
[14] J. Cambronero và cộng sự, "Abstain and validate: A dual-LLM policy for reducing noise in agentic program repair," in *Proc. ICSE-SEIP*, 2026.
[15] W. Takerngsaksiri và cộng sự, "Human-in-the-loop software development agents," in *Proc. ICSE-SEIP*, 2025, pp. 342–352.

Thông tin [5]–[15] lấy từ danh mục tài liệu của [1]; trước khi trích, mỗi bài phải được ít nhất một thành viên đọc phần liên quan.

## Việc cần nhóm chốt
1. **RQ (tối thiểu 3, theo hướng dẫn TT).** Đề xuất để leader chốt:
   - RQ1: Cổng 1 loại được bao nhiêu bản vá "qua test nhưng không chạm lỗi", và tăng precision bao nhiêu ở mỗi engine?
   - RQ2: Trên cùng bug, model, cổng và ngân sách, engine agentic sửa được nhiều hơn procedural bao nhiêu và tốn thêm bao nhiêu token/thời gian?
   - RQ3: Cổng 2 phát hiện caller bị ảnh hưởng chính xác đến đâu (precision/recall trên mini-claim), và có giảm thời gian review MR tại GreenNode không?
2. Nguồn cho §2.1.2 (APR truyền thống): ai đọc, trích bài nào.
3. Thuật ngữ vai `misleading` (§2.3.2): giữ tên hay đổi cho khớp [2].
