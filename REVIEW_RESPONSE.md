# Đối chiếu xử lý nhận xét của giảng viên — REVIEW_RESPONSE

Mỗi nhận xét của giảng viên (đánh giá lần 1 ngày 07/12 và lần 2 ngày 15/12) được ghi thành một dòng:
nội dung đã xử lý, minh chứng/commit, trạng thái.

> **Lưu ý về mã commit.** Kho nộp công khai này **đã kèm đầy đủ lịch sử commit**, được viết lại để gỡ thông
> tin nội bộ (tên máy chủ, tên kho, email công ty, tên dự án nội bộ); nội dung mã và đóng góp giữ nguyên.
> Việc viết lại **đổi mã SHA**, nên các SHA trích dưới đây (thuộc lịch sử trước khi scrub) có thể không khớp
> hash hiện tại — hãy tra theo **thông điệp commit** (`git log --grep=...`) hoặc tác giả (`git log --author=...`).

## A. Đánh giá lần 2 — ba vấn đề lớn (P0)

| Nhận xét | Nội dung đã xử lý | Minh chứng hoặc commit | Trạng thái |
|---|---|---|---|
| Lỗi chấm ở engine agentic: `floor_patch` lưu diff thô của LLM, revert về nó → `git apply` không `--recount` fail → tính "không sửa", làm fix% no-gate thấp giả tạo | Lưu sàn **sau** precheck (diff đã chuẩn hoá), đồng bộ với engine procedural; nhánh agentic gate+resample cũng revert về lượt đầu; bỏ claim sai trong comment; thêm 2 test hồi quy dựng lại đúng hiện tượng | `fixassist/agentic/graph.py`, `run.py`, `tests/test_graph.py::test_no_gate_floor_is_prechecked_diff` · commit `49ab55a` | **Đã xử lý** |
| Phải chạy lại agentic (no-gate/gate/feedback, 74 lỗi, 2 lượt) và cập nhật mọi bảng + tóm tắt | Chấm lại trên cùng các lượt (`eval/rescore_floor.py`, không gọi LLM) và chạy lại 592 lượt bằng mã đã sửa; bảng cũ vs mới (`tab:oldnew`, `tab:rerun`); rút lại câu "25–74%→95–100%" và các kiểm định không còn đúng; cột từ chối sai nay đo được 10–15% | `results_v2_rescored/`, `results_v3/`; `Report/src/chapters/ch3_thucnghiem.tex` §threats · commit `e155a13`, `2895094`, `b5951d9` | **Đã xử lý** |
| Kết quả pilot có ba phiên bản (tuần 4, tuần 5, báo cáo), không phiếu/log; khai báo "mọi số đo thật" không kiểm được | Giải trình thống nhất với báo cáo §3.5.2: slide tuần 4 là **số dự kiến** cho buổi trình bày (đã rút lại, không phải số đo); slide tuần 5 là **pilot mô phỏng** (người rà soát là LLM); báo cáo là pilot **3 người thật** ở mức **thăm dò**; hồ sơ từng quyết định không còn lưu (`pilot/human/decisions.csv` chỉ còn dòng tiêu đề), nên số pilot chỉ mang tính minh hoạ; dữ liệu mô phỏng công khai | `pilot/llm_reviewer_sim/`, `pilot/human/`; `Report/src` §3.5.2; `Paper/main.tex` · commit `8344ed4`, `2735df9` | **Đã xử lý (pilot là thăm dò)** |

## B. Đánh giá lần 2 — các điểm khác (P0/P1)

| Nhận xét | Nội dung đã xử lý | Minh chứng hoặc commit | Trạng thái |
|---|---|---|---|
| "Giữ sàn bảo đảm gate+feedback không kém hơn gate" sai logic | Sửa thành "không kém hơn **lượt đầu của chính nó**" ở mọi tài liệu (báo cáo, bài báo, slide, bản đề nghị xác nhận) | `Report/src` (ch2, ch3, kết luận), `Paper/main.tex`, slides · commit `01be0cf`, `0fda32f` | **Đã xử lý** |
| Định nghĩa "chấp nhận sai" (lời văn P(sai\|đề xuất) vs mã P(đề xuất\|sai)); thêm cột "từ chối sai" | Lời văn định nghĩa lại CNS = P(đề xuất\|sai), phân biệt với 1−độ chính xác; thêm cột từ chối sai TCS = P(không đề xuất\|đúng) vào bảng; thêm McNemar mini-claim/QuixBugs | `Report/src/chapters/ch3_thucnghiem.tex` (§setup, `tab:bench`, `tab:mcnemar`) | **Đã xử lý** |
| "Cải thiện đến từ nội dung phản hồi" mạnh hơn dữ liệu (p=0,219) | Hạ xuống **xu hướng**; nêu rõ p≥0,25 so với thử lại không phản hồi | `Report/src` §RQ2, kết luận | **Đã xử lý** |
| Cổng 2 recall 10/12 cần báo khoảng tin cậy; ca "cám dỗ" thiết kế khi đã biết luật | Báo Wilson 95% [55%; 95%] (luật [32%; 81%]); nêu rõ giới hạn tập ground truth tự dựng | `Report/src/chapters/ch3_thucnghiem.tex` §Cổng 2 | **Đã xử lý** |
| Dữ liệu chương 1 (44 lỗi, toy) khác chương 3 (74 lỗi); ghi mô hình Bảng 3.16; xoá ghi chú sót phụ lục A | Thống nhất theo bộ 74 lỗi; Bảng Cổng 2 ghi mô hình `z-ai/glm-5.3` và ngày chạy; không còn ghi chú nội bộ trong Report/src | `Report/src` (ch1, ch3, phụ lục) · commit `45d858f` | **Đã xử lý** |
| "Hạt giống" thực ra là lượt lặp (không truyền seed, nhiệt độ 0,2 cố định) | Đổi thuật ngữ thành "lượt lặp" và giải thích | `Report/src/chapters/ch3_thucnghiem.tex` | **Đã xử lý** |
| Đưa JSON kết quả công khai + script dựng QuixBugs + mở kho mini-claim | Kho mini-claim công khai; bộ QuixBugs (`benchmark_proxy/bugs/qb_*`) và `scripts/build_quixbugs.py` trong repo; bảng tái lập trong README và `REPRODUCE.md` | `benchmark_proxy/bugs/qb_*`, `scripts/build_quixbugs.py`, `README.md` · commit `5b0deab`, `5880548` | **Đã xử lý** |
| Số liệu hiện trạng là ước lượng, không nguồn | Đếm thật từ lịch sử git bằng script | `docs/asis_gitstats.{md,csv}`, `scripts/asis_gitstats.py` | **Đã xử lý (phần đếm được từ git)** |
| Thiếu nhật ký tìm tài liệu | Thêm nhật ký tìm (Semantic Scholar/arXiv/Crossref, ngày, số kết quả) + Bảng trong chương 1 | `docs/search_log/`, `Report/src` ch1 · commit `608a709` | **Đã xử lý** |
| Bản thảo thiếu bảng so sánh với công trình gần; vài mảng không trích dẫn | Thêm bảng so sánh năm công trình gần; bổ sung trích dẫn các mảng | `Report/src`, `Paper/main.tex` · commit `99b6f3b` | **Đã xử lý** |
| issue_text BugsInPy nêu tên hàm | Nêu thẳng trong phần đe doạ hợp lệ (threats) rằng mô tả có nêu tên hàm → fix% có thể lạc quan | `Report/src/chapters/ch3_thucnghiem.tex` §threats | **Đã xử lý (ghi vào threats)** |
| Đưa Dockerfile, entrypoint.sh và nguồn LaTeX báo cáo lên repo | `docker/` và `Report/src/` đã được theo dõi trong repo | `docker/Dockerfile`, `docker/entrypoint.sh`, `Report/src/` · commit `1b8fcaf` | **Đã xử lý** |
| Báo procedural song song agentic cho RQ1 | RQ1 trình bày cả hai engine cạnh nhau | `Report/src/chapters/ch3_thucnghiem.tex` §RQ1 | **Đã xử lý** |
| Thêm một LLM thứ hai | Chạy mô hình thứ hai `Qwen3.5-4B` (agentic 592 + procedural 296 lượt); lặp lại giá trị lọc của cổng | `results_qwen35/`, `Report/src` §llm2 · commit `99b6f3b` | **Đã xử lý** |
| Bản tiếng Anh cho arXiv | Soạn bản tiếng Anh | `Paper/en/` · commit `6a4c1f4` | **Đã xử lý** |
| Khai báo AI rút gọn so với lần 1; nói rõ ai chạy các lượt đo | Khôi phục khai báo đầy đủ (Claude Code viết mã/test/rà PR); nêu trưởng nhóm khởi chạy các lượt đo | `AI_USAGE.md`, `Report/src` phụ lục C | **Đã xử lý** |
| CRediT (bài báo) khác phân công (phụ lục A) | Phụ lục A giải thích: một bảng là phân công **viết**, một bảng là đóng góp **mã/nghiên cứu** (CRediT); `CONTRIBUTIONS.md` trình bày nhất quán | `Report/src` phụ lục A, `CONTRIBUTIONS.md` | **Đã xử lý** |

## C. Việc cần người thật / còn lại (P1–P2)

| Nhận xét | Hiện trạng | Minh chứng | Trạng thái |
|---|---|---|---|
| Lấy chữ ký bản đề nghị xác nhận doanh nghiệp | Đã có bản ký, đóng dấu Chi nhánh VNG – Phòng IDP (xác nhận hoàn thành thử nghiệm + đồng ý công bố kết quả ẩn danh); người HD doanh nghiệp PGS.TS Nguyễn Quang Uy ký | `Industrial_Evaluation/Confirmation/Nhóm_M8_BienBanXacNhan_GreenNode_signed.pdf` | **Đã có chữ ký/đóng dấu** |
| Phỏng vấn ≥ 2 người ngoài nhóm M8 ở Phòng IDP | Đã phỏng vấn **2 kỹ sư ngoài nhóm M8** (P1, P2, 25/12/2026) bằng bộ tám câu, nhưng họ làm ở **một công ty phần mềm khác**, không thuộc Phòng IDP: dùng làm góc nhìn ngành (ủng hộ giải thích "kiểm thử viết tạm rồi không commit" cho chênh lệch 1/189), **không** dùng để kiểm chứng số liệu hiện trạng của GreenNode | `Industrial_Evaluation/Survey/interviews/P1.md`, `P2.md`; báo cáo §2.1 | **Một phần** (chưa có người ở Phòng IDP) |
| Hai người đọc tay các bản vá vượt test ẩn, báo Cohen κ | Có **một lượt đọc đồng thuận** (25/12/2026) của hai kỹ sư ngoài nhóm M8 (P1, P2, cùng một nhóm làm việc): 59/60 correct, 1 overfit (V034). Hai người đọc chung nên **không báo κ**; ghi vào phần hợp lệ cấu trúc của báo cáo và bài báo | `Code/eval/manual_review/manual_review.csv` (cột `consensus`), báo cáo §threats | **Một phần** (chưa có hai lượt độc lập để tính κ) |
| Chạy shadow liên tục một tuần, ghi số MR/kết luận/phản hồi | Ghi ở hướng phát triển | §kết luận | **Hướng phát triển (P2)** |
| Replay/shadow bảng ẩn danh từng lỗi GreenNode | Bảng ẩn danh đã có | `results_greennode/*_anon.csv`, `scripts/anon_greennode.py` | **Đã xử lý (dạng ẩn danh)** |

## C2. Góp ý lần 3 (21/12) — bài báo tiếng Anh và hướng dẫn sử dụng

| Nhận xét | Nội dung đã xử lý | Minh chứng | Trạng thái |
|---|---|---|---|
| Bài báo tiếng Anh 18 trang, định hướng 10–12 trang | Rút còn **11 trang** (kể cả tài liệu tham khảo): gộp Background vào Related Work, rút ví dụ/phân tích lỗi/threats/discussion; bốn bảng chi tiết chuyển sang tệp bổ sung; trong bài giữ bảng **gộp** (GLM chạy lại, Qwen agentic/procedural); pilot rút còn một câu | `Paper/en/main.pdf`, `Paper/en/supplement.pdf` (Bảng S1–S4) | **Đã xử lý** |
| Số liệu bài báo khớp báo cáo | Bảng hiện trạng tách trung vị theo tháng (0,4 / 14,4 / 66,6 giờ), bỏ câu "merge trong vòng một giờ"; thêm bootstrap theo lỗi (4,8 điểm [0,8; 9,6] và 8,7 điểm [3,1; 14,6]); ghi rõ replay lấy commit tháng 8–9 còn 0,5% tính trên tháng 9–11; thêm chi phí đợt 16/12 (247–303 giây, nguyên nhân chưa rõ) | `Paper/en/main.tex` | **Đã xử lý** |
| USAGE kịch bản C dùng `toy_003` cho lỗi "mơ hồ" | Thêm `toy_004`: lỗi quy tắc nghiệp vụ (tỉ lệ đồng chi trả) với mô tả chỉ nêu triệu chứng, không có input/giá trị mong đợi/tên hàm; kiểm thử ẩn FAIL ở B, PASS ở G | `benchmark_proxy/toy/make_toy.py`, `benchmark_proxy/bugs/toy_004/`, `USAGE.md` | **Đã xử lý** |

## D. Hai dòng bắt buộc theo mẫu thầy

| Nội dung | Đường dẫn |
|---|---|
| Đường dẫn báo cáo tiểu luận và slide | `Report/` (PDF + `Report/src/` LaTeX), `Presentation/` |
| Đường dẫn bảng giải trình và đề xuất nghiên cứu | File này (`REVIEW_RESPONSE.md`) và `Research/BLUEPRINT.md` |
