# Kế hoạch kiểm thử FixAssist — bản rút gọn

Phạm vi: quy trình sau họp (v2). Phần đầu là kế hoạch kiểm thử; trạng thái đã chạy ghi ở bảng cuối tệp. Kết quả thực nghiệm RQ1–RQ2 nằm ở `results_v2/` (lần chạy 08–09/12), `results_v2_rescored/` (chấm lại sau khi sửa lỗi sàn diff thô) và `results_v3/` (chạy lại 16/12 với mã đã sửa).

## 1. Mục tiêu và chuẩn bị

Kiểm tra hai cổng, giới hạn số lần thử và báo cáo trên Merge Request (MR).

- **B:** code đang có lỗi. **S:** code sau khi áp bản vá (patch).
- **Validator:** thành phần sinh/kiểm tra test. Bộ chạy test thực thi và ghi kết quả B/S.
- **Caller:** nơi gọi hàm bị thay đổi. **Timeout:** quá thời gian cho phép.
- Chuẩn bị Python >=3.10, Git và dependency: `pip install -e ".[dev]"`.
- Dùng repo thử nghiệm và 5 bug mini-claim: `mc_001`, `mc_004`, `mc_007`, `mc_010`, `mc_012`. Config phải trỏ đúng repo và có đủ commit B/G.
- Có thể dùng LLM giả lập để kiểm tra luồng; phải ghi rõ khi demo. Không đưa test ẩn `test_g.py` cho agent.

## 2. Cổng 1: test phải FAIL trên B, PASS trên S

Chạy **cùng một test** trên B và S. Tối đa **3 lần thử** (`max_attempts: 3` trong config); đạt thì dừng sớm. Ở chế độ `gate+feedback`, nếu hết 3 lần vẫn chưa lượt nào qua cổng thì **lùi về bản vá của lượt đầu, đã chuẩn hoá diff** (cơ chế giữ sàn) thay vì trả lỗi. Cơ chế này chỉ bảo đảm không kém lượt đầu của chính lần chạy, không bảo đảm không kém một lần chạy gate riêng. Lượt đã bắt đầu nhưng timeout vẫn tính vào ngân sách, kể cả chỉ sinh lại test.

| ID | Tình huống kiểm tra | Kết quả mong đợi |
|---|---|---|
| G1-01 | Validator tạo/kiểm test rồi chạy B/S | Có log test và kết quả thực thi; không chỉ dựa vào lời đánh giá của LLM |
| G1-02 | Test FAIL@B do đúng bug, PASS@S | Đạt Cổng 1, chuyển Cổng 2 |
| G1-03 | Test PASS cả B và S | Chưa đạt; yêu cầu test bắt đúng lỗi |
| G1-04 | Test vẫn FAIL trên S | Chưa đạt; phản hồi để sửa patch/test |
| G1-05 | Patch không áp được, test lỗi cú pháp/không thu thập được hoặc lỗi môi trường | Không coi là bằng chứng bắt bug; ghi lỗi và kiểm tra số lượt còn lại |
| G1-06 | Sinh patch hoặc sinh/kiểm test bị timeout | Dừng bước quá hạn, ghi lỗi; lượt vẫn được tính; không chạy bước thiếu đầu vào |
| G1-07 | Chạy test trên B hoặc S bị timeout | Chưa đạt; timeout không được tính là FAIL@B hợp lệ |
| G1-08 | Lượt 1 chưa đạt, lượt 2 đạt | Có feedback; dừng ở lượt 2 |
| G1-09 | Chỉ đạt ở lượt 8 | Được chấp nhận; không sinh lượt 9 |
| G1-10 | Cả 8 lượt đều chưa đạt, kể cả trường hợp chỉ sinh lại test | Trả lỗi kèm số lượt, lý do và log; không tự reset bộ đếm |

## 3. Cổng 2: kiểm tra ảnh hưởng của patch

Rule-based là các quy tắc được lập trình sẵn. Rule và LLM chạy **song song trên cùng B/S**, sau đó tổng hợp theo chính sách bất đối xứng. **Rule HIGH là nhãn cuối mặc định**; LLM chỉ được **HẠ** xuống REVIEW khi confidence ≥ 0,9 *và* chỉ rõ mọi caller mà rule đánh HIGH đều an toàn, ngược lại giữ HIGH. Với nhãn rule LOW/REVIEW, LLM chỉ được **NÂNG** (không hạ) khi đủ tin. LLM lỗi/timeout → giữ nhãn rule.

| ID | Tình huống kiểm tra | Kết quả mong đợi |
|---|---|---|
| G2-01 | Chỉ đổi thân hàm, không đổi khai báo hàm | Nhánh rule trả LOW; không hiểu LOW là chắc chắn không có lỗi |
| G2-02 | Thêm tham số bắt buộc, caller chưa cập nhật | Rule trả HIGH, chỉ rõ caller và lý do |
| G2-03 | Thêm tham số mặc định, caller cũ vẫn dùng được | Rule trả REVIEW để người review xem thêm |
| G2-04 | Xóa hàm hoặc đổi tên tham số làm caller cũ bị lỗi | Rule trả HIGH, nêu vị trí ảnh hưởng |
| G2-05 | Caller dùng import trực tiếp, module hoặc tên thay thế (alias) | Tìm đúng caller, không nhầm hàm cùng tên ở module khác |
| G2-06 | Caller gọi động, không rõ kiểu hoặc file so sánh sai cú pháp | Báo INCONCLUSIVE (chưa đủ cơ sở kết luận) |
| G2-07 | Khởi chạy hai nhánh rule và LLM | Hai nhánh bắt đầu độc lập; chờ cả hai có kết quả hoặc trạng thái lỗi trước khi tổng hợp |
| G2-08 | Rule HIGH; LLM LOW/REVIEW/HIGH/INCONCLUSIVE | Giữ HIGH, trừ khi LLM đủ tin (conf ≥ 0,9) và mọi caller an toàn thì hạ về REVIEW; giữ riêng lý do từng nhánh |
| G2-09 | Rule HIGH; LLM lỗi hoặc timeout | Không chờ vô hạn; giữ HIGH và ghi lỗi LLM |
| G2-10 | Rule không HIGH, kết quả LLM khác rule hoặc bị thiếu | Giữ kết quả từng nguồn; không coi thiếu kết quả là LOW. Nhãn cuối chờ nhóm chốt cách tổng hợp |

## 4. Báo cáo MR và kiểm thử toàn luồng

| ID | Tình huống kiểm tra | Kết quả mong đợi |
|---|---|---|
| MR-01 | Xuất comment trên MR thử nghiệm hoặc mock (ghi ra file) | Đúng MR/phiên bản code; có log B/S, số lượt, nhãn rule/LLM, nhãn cuối và lý do |
| MR-02 | Rule HIGH, LLM LOW | Comment vẫn hiển thị HIGH; FixAssist không gọi thao tác merge |
| MR-03 | Diff lỗi hoặc thiếu token khi dùng GitLab thật | Báo lỗi rõ ràng, không tạo kết luận an toàn giả |
| E2E-01 | Báo bug → sinh patch → Validator → G1 → G2 → comment → Leader review | Đủ các bước và bằng chứng; Leader quyết định merge |
| E2E-02 | G1 chưa đạt sau 8 lượt | Trả lỗi; không chuyển patch sang G2 như ứng viên đã đạt |
| E2E-03 | Chạy 5 bug mini-claim và kiểm test ẩn trên S | Ghi riêng “đạt cổng” và “sửa đúng lỗi”; không mặc định hai kết quả giống nhau |

## 5. Cách chạy và ghi kết quả

Chạy bộ test **hiện có** tại gốc repo:

```powershell
python -m pytest tests/test_gate1.py tests/test_gate2.py tests/test_gate_mr.py -q
python -m pytest -q
```

Ngày 16/12/2026: `PYTHONPATH=. python -m pytest -q` đạt 144/144 (gồm 2 test hồi quy cho lỗi sàn diff thô trong `tests/test_graph.py`). Bộ test chưa có ca cho LLM Cổng 2 thật (cần endpoint); Cổng 2 lai được đo riêng bằng `eval/gate2_eval.py --llm`.

| Mã ca | Kết quả thực tế / link log | Trạng thái | Người chạy / ngày |
|---|---|---|---|
| [Điền] | [Điền] | Đạt / Không đạt / Bị chặn / Chưa chạy | [Điền] |

Mỗi lần chạy cần ghi commit, môi trường, câu lệnh và log; không đưa token vào tài liệu. Ca thiếu môi trường hoặc chưa có quy tắc kết luận ghi “Bị chặn”, không tính là Đạt.

## 6. Điều kiện hoàn thành và phần còn mở

- Thực thi các ca chính của hai cổng, giới hạn 3 lần thử và luồng comment MR; có log chứng minh.
- Chốt số giây timeout cho sinh patch/test, chạy test và nhánh LLM Cổng 2; chốt cách tổng hợp khi rule không HIGH.
- Mã nền vẫn dùng cấu hình mẫu 3 lần và Cổng 2 rule-based; chưa đủ luồng v2. Cổng 1 hiện còn nguy cơ coi lỗi thu thập test trên B là bằng chứng bắt bug; rule Cổng 2 chưa bắt hết lỗi đổi ngữ nghĩa/kiểu trả về.
- Chưa chạy pytest/E2E trong phiên soạn vì môi trường thiếu dependency. Chi tiết kiểm tra tài liệu xem [validation_issue27.md](validation_issue27.md).

Bản rút gọn gồm **26 ca kiểm**, tập trung vào yêu cầu sau họp và các ngoại lệ chính.
