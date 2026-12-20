# Phỏng vấn as-is — quy trình xử lý bug & review (llm-demo-service, GreenNode)
Người trả lời: leader (AI Engineer, dev trực tiếp repo) · Ngày: 06/11/2026 · Bản nháp do leader phỏng vấn → #7 hoàn thiện + vẽ BPMN draw.io

## Tóm tắt trả lời
| # | Câu hỏi | Trả lời |
|---|---|---|
| 1 | Số người commit / ai review | ~5 người commit; **leader team review MR** |
| 2 | Nguồn bug / nơi ghi | **BE báo qua chat**, ghi lại trên **nhóm chat** (không có issue tracker) |
| 3 | Tái hiện | Chạy **debugger** với file lỗi |
| 4 | Kiểm tra trước MR | Chạy lại debugger với file lỗi; **có viết file test**, có commit, **có chạy trên code cũ** để chắc test bắt được bug |
| 5 | Thời gian | Bug nhỏ: **vài giờ**; bug lớn: **1–2 ngày** |
| 6 | Review xem gì | **Ảnh hưởng tới module khác**; **không có checklist** |
| 7 | Cách kiểm tra ảnh hưởng | Đọc code + **IDE tìm chỗ gọi hàm**; **kéo code về máy chạy thử + debug thủ công** |
| 8 | Regression | Có xảy ra; phát hiện **khi test** |
| 9 | Dùng AI | **Claude** để tìm lỗi + viết patch |
| 10 | Kiểm tra patch AI | Đọc lại code + chạy debugger với file lỗi |
| 11 | Lý do không dám merge patch AI | **Sợ ảnh hưởng module khác** |
| 12 | Bot comment MR (Cổng 1 + Cổng 2) | **Hữu ích**; muốn thêm **gợi ý cách sửa caller** bị ảnh hưởng |
| 13 | Chỉ số thành công | **Giảm thời gian review**, **đỡ debug thủ công** |

## Quy trình as-is
```mermaid
flowchart LR
  A[BE báo bug qua chat] --> B[Dev nhận, ghi nhóm chat]
  B --> C[Debugger tái hiện với file lỗi]
  C --> D[Sửa code<br/>có thể nhờ Claude tìm lỗi/viết patch]
  D --> E[Đọc lại + chạy lại debugger]
  E --> F[Viết test, chạy trên code cũ & mới, commit]
  F --> G[Mở MR GitLab]
  G --> H[Leader review: đọc code, IDE tìm caller,<br/>kéo code về chạy thử/debug tay]
  H -->|OK| I[Merge dev → staging]
  H -->|Lo ngại| D
  I --> J[Test] -->|Regression| A
```

## Pain points → đáp ứng của FixAssist
| Pain point | Bằng chứng | FixAssist |
|---|---|---|
| Review tốn công kiểm tra ảnh hưởng module khác, làm thủ công (IDE + kéo code về debug) | Q6, Q7 | **Cổng 2**: tự liệt kê signature đổi + caller bị ảnh hưởng ngay trên MR |
| Không dám merge patch AI vì sợ ảnh hưởng module khác | Q11 | Cổng 2 + nhãn LOW/REVIEW/HIGH |
| Xác nhận "test bắt được bug" đang làm tay (chạy test trên code cũ) | Q4 | **Cổng 1** tự động hoá đúng thao tác này (FAIL@B, PASS@S) |
| Regression chỉ lộ ra khi test, sau merge | Q8 | Chạy cổng **trước** khi review/merge |
| Không có CI, không có issue tracker | Q2, git | Job CI comment-only; bug spec chuẩn hoá (bug.json) |
| **Yêu cầu mới:** gợi ý cách sửa caller | Q12 | Cổng 2 v2: với caller HIGH → LLM đề xuất diff sửa caller (backlog W2) |

## Chỉ số đánh giá (từ Q13)
- **Thời gian review / MR** (trước vs có bot) — đo trong pilot
- **Số lần phải kéo code về debug thủ công / MR** — form pilot
- Bổ sung: % caller bị ảnh hưởng mà bot phát hiện đúng (so với leader tự tìm bằng IDE)
