# Design rationale: FixAssist trong taxonomy của bài khảo sát (issue #2)

Nguồn: Yang et al., *A Survey of LLM-based Software Repair: Taxonomies, Design Paradigms, and Applications*, ACM TOSEM 2026 (arXiv 2506.23749v3), 66 hệ thống; số trang (tr.) theo bản arXiv.

## 1. Vị trí trong taxonomy
3 trục trong issue tương ứng các chiều mã hoá ở Bảng 3 (tr.11): *training* ↔ **Parameter adaptation**, *paradigm* ↔ **Runtime control authority**, *feedback* ↔ **Generation pattern** (single/iterative) + thẻ **test feedback**. Nhãn chính được gán bằng luật 2 câu hỏi (Hình 1, tr.2; tr.13–15): Q1 năng lực sửa lỗi nằm ở tham số huấn luyện? → **Fine-Tuning**; nếu không, Q2 ai điều khiển lúc chạy → **Prompting** / **Procedural** (luồng do người thiết kế cố định) / **Agentic** (LLM chọn hành động, quyết định lặp/dừng). Trong Procedural có 2 subtype dựa trên feedback là **Test-Feedback Loop**, Human-in-the-Loop (subtype thứ ba là Scripted Tool Loop).

**FixAssist (`gate+feedback`)**: **Procedural / Test-Feedback Loop**; parameter adaptation **none**; runtime control **scripted multi-step loop**; generation **iterative** (`max_attempts: 3` = tối đa 3 lần sinh, tức ≤ 2 vòng phản hồi); thẻ **test feedback** (Cổng 1). Phân tích tĩnh ở Cổng 2 không đưa vào quá trình sửa mà chỉ phục vụ reviewer, nên là phần mở rộng ngoài định nghĩa thẻ *program-analysis evidence* (tr.10). Kịch bản đánh giá: **localized benchmark** (`benchmark_proxy`); mục tiêu triển khai: **industrial/practitioner workflow** (comment MR tại GreenNode).

## 2. Ánh xạ thành phần ↔ ô taxonomy ↔ bài tham chiếu
| Thành phần (tên trong code) | Ô taxonomy | Tham chiếu | Ghi chú |
|---|---|---|---|
| Agent (`agent.propose_patch`: `bug.files` → prompt → diff + test) | Bước **Prompting** zero-shot (model đóng băng) trong pipeline **Procedural** | Agentless, ChatRepair, Repilot (tr.15: cả ba là Procedural dù sinh bằng zero/few-shot) | Gọi là "agent" nhưng **không Agentic**: LLM không chọn file, công cụ hay lúc dừng (tr.15, tr.31) |
| Cổng 1 BSG (`gate1`: FAIL@B, PASS@S) | Bước kiểm chứng của **Test-Feedback Loop**, thẻ *test feedback* | Phương pháp: arXiv 2607.28871 (BSG-VA). Tương tự: SpecRover (reproducer test trên bản gốc và bản vá), AutoCodeRover | Thực thi tất định, không phải LLM-judge → "a bounded … validation module does not by itself change the primary paradigm" (tr.15) |
| Vòng phản hồi (`max_attempts: 3`, `Gate1Result.feedback`) | **Test-Feedback Loop**, generation **iterative**; người thiết kế cố định "retry policy, and stopping budget" (tr.15) | ChatRepair (ISSTA'24), ThinkRepair, ContrastRepair; LLM4CVE (Scripted Tool Loop, 3 vòng phản hồi, tr.31) | Số vòng do nhóm chọn, không do LLM quyết định |
| Cổng 2 impact (`gate2`: AST signature + caller → LOW/REVIEW/HIGH/INCONCLUSIVE) | Bằng chứng chấp nhận / tác dụng phụ (ngoài taxonomy, xem §1) | Phương pháp: arXiv 2610.24790. Gần nhất: SAN2PATCH, PredicateFix (phân tích dẫn hướng sinh lại), RLCE (retrieval dựa trên parser tĩnh) | Khảo sát không mô tả hệ thống nào dùng phân tích caller để chấm rủi ro patch; hiện thực khuyến nghị "verify patches, rationales, and side effects before deployment" (Bảng 20, tr.42) |
| Comment MR (`ci.gate_mr`, comment-only) | Mục tiêu triển khai **industrial/practitioner workflow** | HULA (ICSE-SEIP'25), Abstain and Validate (Google, ICSE-SEIP'26) | Không phải Human-in-the-Loop: ý kiến reviewer không quay lại LLM |

3 chế độ đánh giá là một ablation: `no-gate` ≈ Prompting; `gate` = Prompting + kiểm chứng (theo luật tr.15 vẫn gần Prompting); `gate+feedback` = Procedural / Test-Feedback Loop.

## 3. Vì sao chọn Procedural + vòng phản hồi, không fine-tune
- **Không fine-tune (ít dữ liệu, 1 tháng, API LLM miễn phí):** fine-tuning cải thiện độ chính xác "when enough high-quality bug-fix data or reward signals are available" (tr.22). Nhóm chỉ có benchmark proxy vài chục bug, 1 tháng, và API miễn phí/nội bộ không cho fine-tune.
- **Procedural thay vì Agentic (kết quả tái lập được):** pipeline cố định phạm vi, thứ tự kiểm chứng và ngân sách lặp "which yields reproducible outcomes and predictable costs" (tr.27; tr.31: "controllable cost and reproducibility"). Agentic bị giới hạn bởi "token cost, tool latency, context drift, and unstable control loops" (tr.35) và hai lần chạy có thể đi theo chuỗi công cụ khác nhau (tr.42), không hợp với rate limit của API miễn phí và yêu cầu so sánh tái lập giữa 3 chế độ.
- **Vòng phản hồi:** Test-Feedback Loop cải thiện tỉ lệ sửa "without altering model weights" (tr.28). Con số 3 lần sinh do nhóm chọn; khảo sát khuyến nghị giới hạn số lần gọi LLM và báo cáo ngân sách vòng lặp (tr.41, tr.43).
- **Hai cổng:** hiện thực hướng "separate generation from acceptance more sharply" bằng tín hiệu kiểm chứng độc lập (tr.43); chỉ 10/66 hệ thống có cổng chấp nhận tường minh (Bảng 20, tr.42).

## 4. Sơ đồ luồng
```mermaid
flowchart LR
  A["bug.json<br/>issue_text + files"] --> B["Agent: LLM đóng băng<br/>prompt → diff + test tái hiện"]
  B --> C{"Cổng 1 BSG<br/>FAIL@B và PASS@S?"}
  C -- "chưa đạt, còn lượt<br/>(tổng ≤ 3 lần sinh)" --> F["Feedback<br/>test PASS trên code lỗi / log FAIL@S"]
  F --> B
  C -- "đạt → đề xuất" --> D["Cổng 2 impact<br/>AST: signature + caller"]
  C -- "hết lượt" --> X["Không đề xuất"]
  D --> E["Comment MR (ci.gate_mr)<br/>LOW/REVIEW/HIGH/INCONCLUSIVE<br/>+ caller + lý do"]
  E --> R["Reviewer quyết định merge"]
  subgraph P["Procedural / Test-Feedback Loop: thứ tự, số lần, điều kiện dừng do người thiết kế cố định"]
    B
    C
    F
    D
  end
```
Sơ đồ là luồng triển khai mục tiêu. Trong `run.py` (đánh giá), Cổng 2 và `test_g` chạy cho **mọi** patch áp được, ở mọi chế độ; "không đề xuất" chỉ là `proposed=false`. Vai trò `error` (timeout, lỗi pytest) được thử lại không kèm feedback.

## 5. Điểm chưa khớp
- Test tái hiện do LLM sinh + phân biệt B/S không phải một ô trong taxonomy; ô gần nhất là SpecRover, nhưng SpecRover là Agentic vì người review là LLM.
- Khảo sát cảnh báo không so điểm giữa các bài/paradigm (tr.41) → chỉ so 3 chế độ trên cùng bug, model, ngân sách; ghi model ID, temperature, seed và chạy ≥ 2–3 seed (37/45 hệ thống không fine-tune dùng model qua API, tr.41).
