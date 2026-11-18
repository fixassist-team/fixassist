# Design rationale: FixAssist trong taxonomy của bài khảo sát (issue #2, cập nhật #23)

Nguồn: Yang et al., *A Survey of LLM-based Software Repair: Taxonomies, Design Paradigms, and Applications*, ACM TOSEM 2026 (arXiv 2506.23749v3), 66 hệ thống; số trang (tr.) theo bản arXiv.

> **Thay đổi so với bản #2 (10/11):** bản cũ chọn "Procedural, không Agentic". Sau #19 (mode agentic, LangGraph) và #22 (cờ `--engine`), nhóm chuyển sang **agentic là engine chính, procedural là baseline so sánh**. Các rủi ro của agentic mà bản cũ nêu vẫn giữ nguyên, nhưng giờ là **đại lượng cần đo** chứ không còn là lý do loại bỏ (xem §3).

## 1. Vị trí trong taxonomy
Taxonomy gán nhãn chính bằng luật 2 câu hỏi (Hình 1, tr.2; tr.13–15): Q1 năng lực sửa lỗi nằm ở tham số huấn luyện? → **Fine-Tuning**; nếu không, Q2 ai điều khiển lúc chạy → **Prompting** / **Procedural** (luồng do người thiết kế cố định) / **Agentic** ("LLM-directed action or tool selection, branching, regeneration, or termination is the principal runtime controller", tr.15). Agentic có 3 subtype: **Tool-Augmented Agent**, **LLM-Gated Review**, **Self-Controlled System**. Ngoài nhãn chính còn các thẻ bằng chứng phụ (retrieval, program-analysis evidence, test feedback, …), dùng được cho mọi paradigm.

FixAssist có **2 engine chạy qua cùng một harness** (cùng Cổng 1, Cổng 2, chấm ẩn `test_g`, cùng model và ngân sách):

| | **Engine agentic (chính)** — `fixassist/agentic/` | **Engine procedural (baseline)** — `fixassist/agent/repair.py` |
|---|---|---|
| Parameter adaptation | none (model đóng băng, gọi qua API) | none |
| Nhãn chính | **Agentic / Tool-Augmented Agent** | **Procedural / Test-Feedback Loop** (mode `gate+feedback`) |
| Ai chọn bước tiếp theo | Fixer tự chọn đọc file nào, `grep` gì, `find_callers` hàm nào, khi nào dừng (≤ 30 bước). Validator tự chọn viết check gì và chạy thử trên B | Code cố định: đọc đúng `bug.files` → 1 lần gọi LLM → diff + test |
| Vòng ngoài | Cố định: fixer → precheck → validator → chạy check → Cổng 1 → Cổng 2 → decide, tối đa `max_attempts: 3` | Cố định: sinh → Cổng 1 → feedback, tối đa 3 lần sinh |
| Generation pattern | iterative | single (`no-gate`, `gate`) / iterative (`gate+feedback`) |
| Thẻ bằng chứng | test feedback (Cổng 1 + check do validator sinh); **program-analysis evidence** (`find_callers` qua AST đưa vào ngữ cảnh của fixer) | test feedback (Cổng 1) |

**Vì sao engine agentic là Tool-Augmented Agent.** Khảo sát định nghĩa subtype này là "a frozen LLM at the center of a fixed perceive-think-act loop and expose a curated toolbox to that loop" theo kiểu ReAct (tr.31), đúng với fixer: model đóng băng, vòng ReAct của LangChain, bộ 4 tool chỉ-đọc. Theo tiêu chí ngắn ở tr.31 ("when handwritten logic selects the next action, the approach is procedural, whereas a model-driven choice makes it agentic"), bước định vị lỗi và lấy ngữ cảnh do LLM chọn, nên nhãn chính là Agentic.

**Vì sao không phải LLM-Gated Review.** Subtype này chỉ áp dụng "when learned judgment gates acceptance, branching, regeneration, or stopping" (tr.15). Ở FixAssist, validator chỉ **sinh** check; chạy check, chấm theo hợp đồng của kind (`repro` phải FAIL@B, `preserve`/`caller` phải PASS@B), Cổng 1 và quyết định `proposed` đều là code tất định. Nguyên tắc từ #19: **LLM chỉ sinh diff và check; harness chạy, chấm và quyết định.**

**Cách gọi chính xác trong báo cáo:** *Tool-Augmented Agent đặt trong vòng chấp nhận cố định*. Bên trong mỗi lượt, LLM điều khiển (runtime control = *LLM-selected tool/action*, Bảng 3 tr.11); bên ngoài, số vòng, thứ tự kiểm chứng và điều kiện dừng do người thiết kế cố định (*scripted multi-step loop*). Đây là thiết kế lai có chủ đích, không cần giấu.

Kịch bản đánh giá: **localized benchmark** (`benchmark_proxy`: toy, mini-claim, BugsInPy youtube-dl); mục tiêu triển khai: **industrial/practitioner workflow** (comment MR tại GreenNode).

## 2. Ánh xạ thành phần ↔ ô taxonomy ↔ bài tham chiếu
| Thành phần (tên trong code) | Ô taxonomy | Tham chiếu | Ghi chú |
|---|---|---|---|
| Fixer agent (`agentic/fixer.py`, tool `list_files`/`read_file`/`grep`/`find_callers`, trả diff) | **Agentic / Tool-Augmented Agent** | SWE-agent, AutoCodeRover (điều hướng AST), RepairAgent (Bảng 7, tr.14; §8.1 tr.31–32) | Tool chỉ-đọc, giới hạn trong worktree; fixer không viết test |
| Validator agent (`agentic/validator.py`, `propose_check`, `run_on_base`) | Thành phần sinh bằng chứng trong engine agentic; **không** phải LLM-Gated Review (xem §1) | SpecRover (reproducer test chạy trên bản gốc và bản vá, §8.2) | Độc lập với fixer, chỉ chạy thử trên B, không bao giờ trên S → không thể chỉnh check cho khớp patch |
| Agent procedural (`agent.propose_patch`: `bug.files` → prompt → diff + test) | Bước **Prompting** zero-shot trong pipeline **Procedural** | Agentless, ChatRepair, Repilot (tr.15: cả ba là Procedural dù sinh bằng zero/few-shot) | Tên "agent" có từ v0; theo taxonomy đây không phải Agentic |
| Bộ validate cố định (`validate/fixed.py`: precheck `git apply` + compile) | Bước kiểm chứng tất định, "a bounded … validation module does not by itself change the primary paradigm" (tr.15) | Agentless (test validation) | Dùng chung cho cả 2 engine (PR #30) |
| Cổng 1 BSG (`gate1`: FAIL@B, PASS@S) | Thẻ **test feedback**; bước kiểm chứng của **Test-Feedback Loop** | Phương pháp: arXiv 2607.28871 (BSG-VA). Tương tự: SpecRover, AutoCodeRover | Thực thi tất định, không phải LLM-judge |
| Check `preserve`/`caller` do validator sinh (`regression_feedback`) | Thẻ **test feedback** (kiểm thử hồi quy có chọn lọc) | — | Chỉ engine agentic có; phá check → feedback + chặn đề xuất |
| Vòng phản hồi (`max_attempts: 3`) | Generation **iterative**; người thiết kế cố định "retry policy, and stopping budget" (tr.15) | ChatRepair, ThinkRepair, ContrastRepair; LLM4CVE (3 vòng phản hồi, tr.31) | Số vòng do nhóm chọn, không do LLM quyết định, ở cả 2 engine |
| Cổng 2 impact (`gate2`: AST signature + caller → LOW/REVIEW/HIGH/INCONCLUSIVE) | Bằng chứng chấp nhận / tác dụng phụ (ngoài taxonomy, xem §5) | Phương pháp: arXiv 2610.24790. Gần nhất: SAN2PATCH, PredicateFix, RLCE | Khảo sát không có hệ thống nào chấm rủi ro patch bằng phân tích caller; hiện thực khuyến nghị "verify patches, rationales, and side effects before deployment" (Bảng 20, tr.42) |
| Comment MR (`ci.gate_mr`, comment-only) | Mục tiêu triển khai **industrial/practitioner workflow** | HULA (ICSE-SEIP'25), Abstain and Validate (Google, ICSE-SEIP'26) | Không phải Human-in-the-Loop: ý kiến reviewer không quay lại LLM |

**Ma trận đánh giá 2 engine × 3 chế độ** (#22, PR #30): `no-gate` (đề xuất luôn), `gate` (1 lần sinh, chỉ đề xuất khi Cổng 1 đạt), `gate+feedback` (≤ 3 lần sinh). Với engine procedural đây là ablation Prompting → Prompting + kiểm chứng → Procedural / Test-Feedback Loop. Với engine agentic, cả 3 chế độ đều là Agentic; chế độ chỉ đổi phần cổng và vòng ngoài.

## 3. Vì sao agentic là chính và vẫn giữ procedural
**Không fine-tune (giữ nguyên lý do cũ).** Fine-tuning cải thiện độ chính xác "when enough high-quality bug-fix data or reward signals are available" (tr.22). Nhóm chỉ có benchmark proxy vài chục bug, 1 tháng, và API miễn phí/nội bộ không cho fine-tune.

**Agentic là engine chính:**
- **Khớp bối cảnh GreenNode (bug ở mức repository).** Ticket thật thường không chỉ rõ file lỗi. Khảo sát ghi nhận "repository-level issue resolution … is concentrated in procedural and agentic workflows, where systems can search files, retrieve project context, run tools" (tr.36): **8/13** hệ thống repository-level là Agentic (Bảng 9, tr.35); "agentic repair expands repository-level autonomy through tool use" (tr.35).
- **Bỏ giả định định vị lỗi hoàn hảo.** Engine procedural chỉ thấy `bug.files` do người chuẩn bị. Đây là dạng giả định "perfect fault localization" mà khảo sát xếp vào rủi ro độ tin cậy đánh giá (Bảng 19, tr.40). Engine agentic coi `bug.files` là gợi ý, tự đọc thêm file và tìm caller.
- **Thấy caller trước khi sửa.** Fixer gọi `find_callers` trước khi đổi hàm, nên bằng chứng phân tích chương trình tham gia vào lúc *sinh* patch, không chỉ lúc báo cáo như Cổng 2.
- **Kết quả sơ bộ (PR #30; glm-5.3, 1 seed, 17 bug):** agentic + `gate+feedback` sửa 17/17, procedural cao nhất 15/17. Mẫu nhỏ (chênh 1 bug = 6 điểm %), cần ≥ 3 seed trước khi kết luận.

**Procedural được giữ làm baseline:**
- **Để có so sánh có kiểm soát.** Khảo sát kết luận "no model-controlled cross-paradigm comparison exists" trong 66 hệ thống (tr.41). Hai engine của FixAssist dùng chung bug, model, cổng và ngân sách vòng, nên tạo ra đúng loại so sánh còn thiếu. Đây là một đóng góp của đề tài, và là lý do so sánh **cả hai** thay vì chỉ báo cáo agentic.
- **Để đo cái giá của agentic.** Khảo sát cảnh báo agentic bị giới hạn bởi "token cost, tool latency, context drift, and unstable control loops" (tr.35) và "two runs of the same system can follow different tool sequences and yield different results" (tr.42). Bản #2 dùng các điểm này để loại agentic; giờ chúng là đại lượng cần đo. Số liệu sơ bộ ở PR #30: agentic tốn **1,4–12×** token và tới **2,7×** thời gian.
- **Làm phương án dự phòng rẻ.** Khảo sát khuyến nghị "treat success per unit budget as an objective … capping the number of LLM calls, and falling back to simpler scripted pipelines when a bug appears easy" (tr.43). Ở 1 vòng có cổng, hai engine ngang nhau (PR #30), nên procedural là ứng viên cho bug dễ. Chỉ số cần báo cáo: số bug sửa được trên mỗi 1.000 token.

**Kiềm chế rủi ro của agentic** (khảo sát: "practical systems therefore need stopping rules, context caching, and lightweight safety checks", tr.35):

| Rủi ro | Biện pháp trong code |
|---|---|
| Vòng lặp không dừng, tốn token | Fixer ≤ 30 bước, validator ≤ 40 bước, ≤ 5 check, ≤ 8 lần chạy thử; ≤ 3 vòng ngoài; timeout 180 s mỗi lần gọi LLM |
| Agent sửa repo hoặc chạy lệnh nguy hiểm | Tool chỉ-đọc, giới hạn đường dẫn trong worktree; agent không ghi file, chỉ trả diff/check |
| Check viết cho khớp patch (gian lận) | Validator độc lập với fixer, chỉ chạy thử trên B; lint cấm skip/xfail, subprocess, mạng, ghi file, mock hàm đang sửa |
| LLM tự phán đúng/sai | Chấp nhận do harness quyết định (Cổng 1 + check `preserve`), không do LLM |
| Kết quả không tái lập | Ghi model ID, temperature, `reasoning_effort`, seed; chạy ≥ 3 seed; báo cáo phương sai (tr.41–42) |

**Hai cổng (giữ nguyên).** Hai cổng hiện thực hướng "separate generation from acceptance more sharply by combining independent validation signals, such as stronger tests, static or dynamic analysis" (tr.43). Chỉ 10/66 hệ thống có cổng chấp nhận tường minh (Bảng 20, tr.42).

## 4. Sơ đồ luồng
Engine agentic (chính):
```mermaid
flowchart LR
  A["bug.json<br/>issue_text + files (gợi ý)"] --> F["Fixer agent<br/>tool chỉ-đọc: read_file, grep,<br/>list_files, find_callers → diff"]
  F --> P{"Precheck<br/>git apply + compile"}
  P -- "lỗi, còn lượt" --> F
  P -- "ok" --> V["Validator agent<br/>check repro / preserve / caller<br/>chỉ chạy thử trên B"]
  V --> R["Harness chạy check<br/>tại B và S"]
  R --> G1{"Cổng 1 BSG<br/>repro FAIL@B, PASS@S?<br/>preserve còn PASS?"}
  G1 -- "chưa đạt, còn lượt (≤ 3)" --> FB["Feedback<br/>log test / check bị phá"]
  FB --> F
  G1 -- "đạt" --> G2["Cổng 2 impact<br/>AST: signature + caller"]
  G1 -- "hết lượt" --> X["Không đề xuất"]
  G2 --> E["Comment MR<br/>LOW/REVIEW/HIGH/INCONCLUSIVE"]
  E --> H["Reviewer quyết định merge"]
  subgraph LLM["LLM điều khiển bên trong (Tool-Augmented Agent)"]
    F
    V
  end
```
Engine procedural (baseline) giữ luồng của bản #2: `bug.files` → 1 lần gọi LLM → diff + test → Cổng 1 → feedback (≤ 3 lần sinh) → Cổng 2 → comment MR.

Trong `run.py` (đánh giá), Cổng 2 và `test_g` chạy cho **mọi** patch áp được, ở mọi engine và chế độ; "không đề xuất" chỉ là `proposed=false`.

## 5. Điểm chưa khớp
- **Thiết kế lai.** Engine agentic có LLM điều khiển bên trong nhưng vòng ngoài cố định. Khảo sát gán một nhãn chính cho mỗi hệ thống; nhãn Agentic / Tool-Augmented Agent dựa trên việc định vị lỗi và lấy ngữ cảnh do LLM chọn (tr.31). Cần nói rõ điều này khi bảo vệ.
- **Test do LLM sinh không phải một ô trong taxonomy.** Phân biệt B/S bằng test do LLM sinh gần nhất với SpecRover, nhưng SpecRover thuộc LLM-Gated Review vì người duyệt là LLM; FixAssist chấm bằng code.
- **Cổng 2 nằm ngoài taxonomy.** Không hệ thống nào trong 66 hệ thống chấm rủi ro tác dụng phụ bằng caller; Cổng 2 chỉ phục vụ reviewer. Ở engine agentic, phân tích caller còn đi vào ngữ cảnh sinh patch (`find_callers`), nên thẻ *program-analysis evidence* áp dụng cho engine này.
- **So sánh công bằng chưa hoàn toàn** (PR #30): engine agentic được nhắc lại khi trả lời rỗng, procedural thì chưa; agentic có thêm check `preserve`/`caller` chặn đề xuất. Phải nêu trong phần threats to validity.
- **Không so với điểm của bài khác.** Khảo sát cảnh báo không so điểm giữa các bài/paradigm (tr.41): chỉ so 2 engine × 3 chế độ trên cùng bug, model, ngân sách; không tuyên bố hơn các con số SWE-bench.
