# Kiểm tra tài liệu issue #27

Ngày 16/11/2026 · Nền mã `1df13ca` · Phạm vi: tài liệu và cấu trúc sơ đồ.

## Kết quả

| Sơ đồ | Flow node | Sequence flow | Lane | XML / graph |
|---|---:|---:|---:|---|
| asis | 14 | 16 | 3 | Pass |
| tobe v2 | 26 | 29 | 4 | Pass |

Đã kiểm tra bằng Python stdlib: XML draw.io/SVG parse được; ID duy nhất; parent/source/target hợp lệ; mỗi flow node thuộc đúng lane và nằm trong lane; mỗi XOR có hai nhánh có tên; mỗi task có một nhánh ra; start không có nhánh vào, end không có nhánh ra; mọi node đi được từ start và có đường tới end. Sinh lại file draw.io từ script cho kết quả byte giống nhau. Nội dung node tiếng Việt có mặt trong SVG, không có ký tự thay thế Unicode.

Các đường link tương đối trong bộ tài liệu issue #27 và README gốc đã được kiểm tra đích tồn tại. Kiểm tra `git diff --check` không báo lỗi khoảng trắng trên thay đổi được theo dõi. Test plan đã được rút gọn, gộp các ca trùng và đánh số lại thành 26 ca chính theo yêu cầu sau họp; đây là ca được thiết kế, chưa phải kết quả đã pass. V2 có gateway AND tách hai nhánh rule/LLM và AND đồng bộ; đã kiểm tra đúng hai nhánh ra/hai đầu vào tương ứng và mọi node đều có đường đến end.

## Đối chiếu và giới hạn

- Đã đọc cả repo fixassist và mini-claim ngang hàng; đối chiếu `run.py`, gate1/gate2, client/report MR, mode agentic và bộ test hiện có. Không thay đổi mã ứng dụng, schema hoặc dữ liệu benchmark.
- Đã xuất PNG từ SVG dùng chung dữ liệu với draw.io bằng Pillow và font Arial: `asis.png` 2200×3940, `tobe.png` v2 2880×6540, tỷ lệ 2×. Đã xem ảnh để kiểm tra chữ tiếng Việt, điểm nghẽn, Validator, 8 lần thử, AND song song, nhãn HIGH và dòng “FixAssist chỉ comment, không merge”. PNG dùng được để chèn báo cáo. Kiểm tra XML/graph không thay review nội dung hoặc kiểm tra đầy đủ tính phù hợp BPMN 2.0.
- `python` mặc định 3.7.9; có Python 3.10.9 và 3.13 ở đường dẫn riêng nhưng chưa có pytest/dependency dự án. Chưa chạy bộ pytest, proxy harness, LLM hoặc GitLab pilot. Không ghi ca chức năng là Pass.
- Chưa đọc được issue #10/#27 trực tuyến (fetch thất bại); dùng yêu cầu và cập nhật sau họp người dùng cung cấp cùng phỏng vấn trong repo. Người dùng đã xác nhận 8 lần tổng cộng và giữ HIGH nếu rule HIGH; số giây timeout và nhãn G2 khác còn mở. Chưa gửi tin nhắn cho leader.
- Ngày 18/11/2026 là thứ Tư; cần xác nhận ghi chú “họp T3”. Giữ hạn theo ngày trong bản nháp.

## Tái tạo

```powershell
python docs/_build_issue27_diagrams.py
python docs/_export_issue27_png.py
git diff --check
```

Script tạo hình chỉ dùng thư viện chuẩn; file `.drawio` là nguồn chỉnh sửa được. Nếu sửa trực tiếp trên diagrams.net, cập nhật script tương ứng trước khi chạy lại để tránh ghi đè chỉnh sửa.

Script xuất PNG cần Pillow và font Arial, có tham số `--font-dir`. Nháp chương 3 có ảnh nhúng và phương pháp đo thời gian review, số phiên debug. Bảng so sánh đã tách sang [so_sanh_asis_tobe.md](so_sanh_asis_tobe.md) theo yêu cầu về phạm vi chương 3. `chapter3_draft.md` giữ làm đường dẫn chuyển tiếp.
