# Industrial_Evaluation — hồ sơ khảo sát và triển khai

Hồ sơ triển khai tại GreenNode – VNG (Phòng IDP, dự án Agent Bảo hiểm). Dữ liệu GreenNode chỉ công bố
**dạng tổng hợp, đã ẩn danh**; không có mã nguồn hay dữ liệu lỗi nội bộ trong kho công khai.

## Bố cục

| Thư mục | Nội dung |
|---|---|
| `Survey/` | `asis_interview.md` (biên bản phỏng vấn trưởng nhóm GreenNode), `interview_guide.md` (bộ câu hỏi), `interviews/P1.md`, `interviews/P2.md` (hai kỹ sư ngoài nhóm, công ty khác, 25/12/2026) |
| `AS-IS/` | `asis.drawio`/`.svg`/`.png` (BPMN quy trình hiện tại), `asis_gitstats.{md,csv}` (số liệu đếm từ git) |
| `TO-BE/` | `tobe.drawio`/`.svg`/`.png` (quy trình đề xuất), `so_sanh_asis_tobe.md`, `shadow_week_plan.md` |
| `Pilot/` | `human/` (pilot 3 người thật — thăm dò, có khung phiếu), `llm_reviewer_sim/` (pilot mô phỏng, nguồn số slide tuần 5) |
| `Evaluation/` | `replay_anon.csv` (30 commit, 80% có bằng chứng), `shadow_anon.csv` (21 commit, 71%), `greennode_bugs_anon.csv` |
| `Confirmation/` | `Nhóm_M8_BienBanXacNhan_GreenNode_signed.pdf` (bản đã ký, đóng dấu Chi nhánh VNG – Phòng IDP) và bản soạn `.docx` |

## Phân biệt mức độ triển khai

- Thử nghiệm trên **mã nguồn thật**: replay 30 commit fix + 14 lỗi GreenNode (một benchmark của RQ1–RQ2).
- Thực nghiệm **có kịch bản** trong môi trường DN: shadow 14 MR thật (chỉ đọc, không post).
- Thử nghiệm **có người dùng**: pilot 3 reviewer — mức **thăm dò** (có tác giả trong nhóm, cỡ mẫu nhỏ).
- **Chưa** tích hợp vào quy trình đang vận hành — xem hướng phát triển ở `../Research/BLUEPRINT.md`.

Kết quả và giới hạn chi tiết: báo cáo `../Report/` (§3.3–3.5). Đối chiếu nhận xét giảng viên: `../REVIEW_RESPONSE.md`.
