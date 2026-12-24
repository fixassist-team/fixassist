# Phân công và đóng góp thành viên — CONTRIBUTIONS

Nhóm M8 — Học phần IT5440, Đề tài 04-TT (FixAssist). Tài liệu này ghi rõ phần việc và sản phẩm cụ thể của
từng thành viên. Bảng dưới trình bày hai lăng kính **nhất quán với nhau** và với Phụ lục A/C của báo cáo
tiểu luận: (1) đóng góp mã nguồn và nghiên cứu (CRediT), (2) phân công viết báo cáo. Một thành viên có thể
viết mục về thành phần do người khác lập trình (ví dụ mục Cổng 2), nên hai bảng không trùng khít là có chủ ý.

## 1. Đóng góp mã nguồn và nghiên cứu (CRediT)

| Thành viên (MSSV) | Vai trò (CRediT) | Khu vực mã nguồn chính |
|---|---|---|
| **Bùi Minh Đức** — 20242056M *(trưởng nhóm)* | Kiến trúc hệ thống và điều phối; thiết kế harness; chạy các lượt đo RQ1–RQ3 | `fixassist/schema.py`, `fixassist/config.py`, `run.py`, `fixassist/validate/` |
| **Trương Thanh Hùng** — 20252784M | Cơ sở lý thuyết và công trình liên quan; khung BSG, taxonomy | `Reference/`, chương tổng quan, `docs/search_log/` |
| **Phan Trọng Cường** — 20252639M | Engine agentic (fixer + validator, vòng phản hồi) | `fixassist/agentic/` |
| **Nguyễn Thanh Tùng** — 20252769M | Cổng 1 (bằng chứng kiểm thử BSG, worktree B/S/G) | `fixassist/gate1_bsg/`, `harness/` |
| **Nguyễn Quang Minh** — 20252782M | Cổng 2 (phân tích tác động) và tích hợp CI (comment MR, replay, shadow, intake) | `fixassist/gate2_impact/`, `fixassist/ci/` |
| **Phạm Gia Khánh** — 20252636M | Thực nghiệm và phân tích (benchmark, đo lường, thống kê) | `eval/`, `scripts/`, `benchmark_proxy/` |
| **Nguyễn Thị Huê** — 20252584M | Khảo sát hiện trạng (as-is/to-be) và đánh giá người dùng (pilot) | `docs/` (BPMN, as-is/to-be), `pilot/` |

## 2. Phân công viết báo cáo tiểu luận

| Thành viên | Mục báo cáo phụ trách viết |
|---|---|
| Bùi Minh Đức | Lời mở đầu; 2.3, 2.4; 3.4; Kết luận; điều phối báo cáo |
| Trương Thanh Hùng | 1.2; 2.5 (Cổng 1 + generalize); 3.5 |
| Phan Trọng Cường | 2.7 (feedback, engine procedural, so sánh) |
| Nguyễn Thanh Tùng | 1.3; 2.6 (Cổng 2 — phân tích tác động) |
| Nguyễn Quang Minh | 1.4, 1.5; 3.1, 3.2 (benchmark, đo lường) |
| Phạm Gia Khánh | 1.1 (tổng quan, 3 bài báo nền, RQ) |
| Nguyễn Thị Huê | 2.1, 2.2 (as-is/to-be); 3.5.2 (pilot GreenNode) |

## 3. Truy vết đóng góp

- Lịch sử commit trên GitHub (`git log --author=...`) và các Pull Request là bằng chứng chi tiết cho từng
  phần việc.
- Bảng "Cấu trúc & owner" trong `README.md` liệt kê **quyền sở hữu khu vực mã** (ai duyệt thay đổi vùng
  nào) — đây là góc nhìn định tuyến mã, nhất quán với bảng CRediT ở Mục 1.
- Khai báo sử dụng công cụ AI (bao gồm trợ lý lập trình Claude Code) ở `AI_USAGE.md`. Mỗi thành viên nắm
  vững, giải thích được và chịu trách nhiệm về phần việc của mình, kể cả phần xây dựng với hỗ trợ của AI.
- **Lịch sử commit/PR** đi kèm ngay trong kho nộp công khai này. Lịch sử đã được **viết lại để gỡ thông
  tin nội bộ của doanh nghiệp** (tên máy chủ, tài khoản, email công ty, tên dự án nội bộ) — nội dung mã và
  phần đóng góp giữ nguyên, danh tính mỗi thành viên đã hợp nhất về một tài khoản. Đối chiếu bằng
  `git log --author=...`, `git shortlog -sne` và nội dung/nhãn các PR. Khi đối chiếu *số lượng* commit, lưu
  ý: (i) nhiều nhánh tính năng được gộp (squash/merge) nên số commit trên `main` không phản ánh trực tiếp
  khối lượng; (ii) việc viết lại lịch sử đổi mã SHA nhưng giữ nguyên thông điệp commit và tác giả. Bảng phân
  công Mục 1–2 và các PR là căn cứ chính thức; mỗi thành viên đang hoàn tất ký xác nhận phần của mình.
