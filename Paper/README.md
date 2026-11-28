# Báo cáo FixAssist — Đề tài 04-TT, Chương 12 (IT5440, HUST)

Project LaTeX theo template hội thảo **SoICT / Springer LNCS**. Mỗi chương là một
file riêng trong `sections/` để nhiều người viết song song, hạn chế đụng (conflict).

## Biên dịch
```bash
pdflatex main        # lần 1
bibtex   main        # tạo trích dẫn
pdflatex main        # lần 2
pdflatex main        # lần 3 (chốt cross-ref)
```
Yêu cầu: TeX Live có `vntex` (tiếng Việt, T5) + `llncs.cls` (đã kèm trong repo).
Trên Overleaf/Prism: chọn compiler **pdfLaTeX**, file chính **main.tex**.

## Cấu trúc
| File | Nội dung | Owner |
|---|---|---|
| `sections/00_abstract.tex` | Tóm tắt | #1 |
| `sections/01_intro.tex` | Mở đầu | #1 |
| `sections/02_background.tex` | Cơ sở lý thuyết (3 paper) | #2 |
| `sections/03_asis_tobe.tex` | Hiện trạng as-is / to-be | #7 |
| `sections/04_design.tex` | Thiết kế hệ thống | #1,#2 |
| `sections/05_impl_agent.tex` | Cài đặt: Agent (agentic LangGraph) | #3 |
| `sections/06_impl_gate1.tex` | Cài đặt: Cổng 1 (BSG) | #4 |
| `sections/07_impl_gate2.tex` | Cài đặt: Cổng 2 + CI | #5 |
| `sections/08_experiments.tex` | Thực nghiệm (bảng số đã điền sẵn) | #6 |
| `sections/09_user_eval.tex` | Đánh giá người dùng (pilot) | #7 |
| `sections/10_discussion.tex` | Thảo luận | #1 |
| `sections/11_conclusion.tex` | Kết luận | #1 |
| `refs.bib` | Tài liệu tham khảo | cả nhóm bổ sung |
| `figures/` | Hình (flow, 2 cổng, 2 node agent) | |

## Quy ước viết
1. **Chỉ sửa file chương của mình.** Đầu mỗi file có khối chú thích ghi OWNER + mục
   tiêu + nguồn tham khảo.
2. Chỗ cần viết được đánh dấu `\TODO{...}` (in đỏ). **Xóa hết `\TODO` trước khi nộp.**
3. Thuật ngữ: dùng kết hợp Anh–Việt theo slide (agent, patch, test, caller, repo,
   overfitting, feedback, AST, merge request) — không dịch cứng sang tiếng Việt.
4. Dùng `\cite{...}` cho tham khảo (key trong `refs.bib`), `\ref{...}` cho hình/bảng.
5. Văn phong khoa học, gọn, mạch lạc.

## Định hướng đã chốt (quan trọng)
Engine **agentic (LangGraph)** là **chính**; **procedural** chỉ là **baseline** so
sánh chi phí. Mọi chương mô tả hệ thống theo hướng này (xem `WRITING_TASKS.md`).

## Nguồn vật liệu có sẵn
- Slide + kịch bản: `../../slides/fixassist_overview.pdf`, `fixassist_script.pdf`
- Tóm tắt 3 paper: `../../00_TongQuan/tong_quan_de_tai.md`
- Phỏng vấn as-is: `../../01_KeHoach/phong_van_asis.md`
- Dàn ý gốc: `../dan_y_bao_cao.md`
- Code: repo `fixassist-team/fixassist`
