# Phân công viết báo cáo — điều chỉnh theo hướng agentic LangGraph

> **Định hướng đã chốt:** engine **agentic (LangGraph)** là chính (fixer + validator
> độc lập, vòng feedback); **procedural** chỉ là baseline so sánh chi phí. Mọi chương
> viết theo hướng này — KHÔNG mô tả procedural như giải pháp chính.

| # | Người (GitHub) | File | Trọng tâm cần viết |
|---|---|---|---|
| 1 | ducerick2 | 00, 01, 04, 10, 11 | Mở đầu, thiết kế (chung), thảo luận, kết luận |
| 2 | HowlingVoid28 | 02, 04 (chọn paradigm) | Lý thuyết 3 paper; **lập luận chọn agentic** |
| 3 | Grizzlazy | 05 | Engine agentic: fixer/validator, feedback, caching |
| 4 | xkvrum1n | 06 | Cổng 1 BSG; đường G=None; JSON dùng chung |
| 5 | qminh369 | 07 | Cổng 2 hybrid rule+LLM; gợi ý caller; bot MR |
| 6 | khanhpg | 08 | Thực nghiệm (bảng đã có) → phân tích + phân tích lỗi |
| 7 | nguyenhue123 | 03, 09 | BPMN as-is/to-be; pilot + khảo sát dev |

## Điểm cần "hiệu chỉnh" so với dàn ý gốc (vì đã chốt agentic)
- **#2 (ch.2 & chọn paradigm):** dàn ý cũ ghi "chọn Procedural (+ bước agentic nhỏ)".
  **Sửa lại:** chọn **agentic (LangGraph) làm chính**, procedural làm baseline. Giải
  thích vì sao (tự định vị lỗi, đa bước) và vì sao vẫn giữ procedural để so chi phí.
  Lưu ý phát hiện của paper 3: *multi-agent không giỏi hơn single-prompt về sửa lỗi*
  → nhóm tách fixer/validator **vì tính độc lập của bằng chứng**, không kỳ vọng sửa
  giỏi hơn.
- **#3 (ch.5 Agent):** không còn là "procedural đọc file → prompt". Giờ mô tả
  **graph LangGraph**: node fixer (ReAct, tool chỉ-đọc), node validator độc lập
  (chỉ chạy trên B), node decide, node `gate2_feedback`, cạnh điều kiện quay lại
  fixer. Thêm phần tối ưu chi phí (caching block-level, dừng sớm validator,
  reasoning_effort=low) — đây là đóng góp kỹ thuật riêng, nên viết kỹ.
- **#4 (ch.5 Cổng 1):** validator giờ sinh 3 loại check (repro/preserve/caller);
  Cổng 1 chấm trên B và S và phản hồi lại agent — mô tả khớp code hiện tại.
- **#5 (ch.5 Cổng 2):** mặc định **rule + LLM (hybrid)**; action theo nhãn phải nối
  với **vòng feedback** (HIGH/INCONCLUSIVE → quay lại fixer), không phải chỉ comment.
- **#6 (ch.6):** bảng số đã điền sẵn là kết quả **agentic** 3 chế độ. Nếu chạy thêm
  procedural thì thêm cột/bảng so sánh. Trọng tâm phân tích: cổng giúp nhiều nhất
  trên bug khó/thật (GreenNode 70→100, BugsInPy 81→94); giải thích ca mini-claim tụt
  93%.
- **#7 (ch.3, ch.7):** as-is/to-be phải vẽ FixAssist chèn trước bước review và **chỉ
  comment**; pilot khảo sát mức hữu ích của bằng chứng 2 cổng.

## Checklist trước khi nộp
- [ ] Xóa hết `\TODO{...}`
- [ ] Mỗi chương ≥ nội dung tối thiểu, có trích dẫn `\cite` và tham chiếu hình/bảng
- [ ] Bổ sung BPMN as-is/to-be vào `figures/` và chèn ở ch.3
- [ ] Số liệu pilot (ch.7) sau khi chạy tuần 3
- [ ] Rà thuật ngữ Anh–Việt thống nhất; `pdflatex` sạch, không warning nặng
