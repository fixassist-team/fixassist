# Industrial_Evaluation — chỉ mục

Hồ sơ khảo sát và triển khai tại doanh nghiệp (GreenNode – VNG, Phòng IDP, dự án Agent Bảo hiểm). Thư mục
chỉ mục trỏ tới vị trí thật của từng phần. Dữ liệu GreenNode chỉ công bố **dạng tổng hợp, đã ẩn danh**;
không có mã nguồn hay dữ liệu lỗi nội bộ trong kho công khai.

| Mục trong cấu trúc đề xuất | Vị trí thật trong kho |
|---|---|
| `Industrial_Evaluation/Survey/` | `docs/asis_interview.md`, `docs/interview_guide.md` (bộ câu hỏi phỏng vấn) |
| `Industrial_Evaluation/AS-IS/` | `docs/asis.drawio` (BPMN), `docs/asis.svg/png`, `docs/asis_gitstats.{md,csv}` (số liệu đếm từ git) |
| `Industrial_Evaluation/TO-BE/` | `docs/tobe.drawio`, `docs/tobe.svg/png`, `docs/so_sanh_asis_tobe.md`, `docs/shadow_week_plan.md` |
| `Industrial_Evaluation/Pilot/` | `pilot/human/` (pilot 3 người thật — thăm dò), `pilot/llm_reviewer_sim/` (pilot mô phỏng, nguồn số slide tuần 5) |
| `Industrial_Evaluation/Evaluation/` | `results_greennode/` — `replay_anon.csv` (30 commit, 80%), `shadow_anon.csv` (21 commit, 71%), `greennode_bugs_anon.csv` |
| `Industrial_Evaluation/Confirmation/` | `Report/Nhóm_M8_BienBanXacNhan_GreenNode.docx` (bản đề nghị xác nhận, đang trình ký) |

**Mức độ triển khai (phân biệt rõ):**
- Thử nghiệm trên **mã nguồn thật**: replay 30 commit fix + 14 lỗi GreenNode là một benchmark của RQ1–RQ2.
- Thực nghiệm **có kịch bản** trong môi trường DN: shadow 14 MR thật (chỉ đọc, không post).
- Thử nghiệm **có người dùng**: pilot 3 reviewer — mức **thăm dò** (có tác giả trong nhóm, cỡ mẫu nhỏ).
- **Chưa** tích hợp vào quy trình đang vận hành (bật bot post MR) — xem hướng phát triển trong `../Research/BLUEPRINT.md`.

Kết quả hiệu quả và giới hạn: báo cáo `Report/` (§3.3–3.5). Đối chiếu nhận xét giảng viên: `../REVIEW_RESPONSE.md`.
