# Quy trình làm việc

## Quy tắc vàng
1. **Không commit** key, token, dữ liệu hay mã nguồn của GreenNode. Repo này chỉ chứa tool + benchmark proxy.
2. Mọi thay đổi vào `main` qua **Pull Request**, cần 1 người review (leader hoặc 1 dev khác).
3. Đổi `fixassist/schema.py` (hợp đồng dữ liệu) → phải hỏi leader trước.

## Mỗi task
1. Nhận issue trên board **FixAssist – 4 tuần**, kéo sang *In progress*.
2. Tạo branch: `feat/<module>-<mô-tả>` hoặc `fix/<module>-<mô-tả>`
   ```bash
   git checkout main && git pull
   git checkout -b feat/gate1-flaky-retry
   ```
3. Code + test: `pytest -q` phải xanh; chạy thử trên ≥1 bug proxy nếu đụng pipeline.
4. Commit nhỏ, message dạng `feat(gate1): retry flaky tests 3 times`.
5. Push + mở PR, ghi `Closes #<số issue>` trong mô tả → kéo thẻ sang *Review*.
6. Merge xong thẻ tự sang *Done*.

## Định nghĩa "xong" (DoD) mặc định
- Code chạy, có ít nhất 1 unit test, CI xanh.
- Cập nhật README/docs nếu đổi cách dùng.

## Họp & cập nhật
- Họp **Thứ 3 & Thứ 6**. Cập nhật thẻ **trước 21h tối hôm trước**.
- Bị kẹt > 1 ngày → gắn nhãn `blocked` + nhắn nhóm ngay.

## Lỗi từ môi trường GreenNode
Leader mở issue nhãn `env-greennode` với log đã ẩn danh. Tái hiện trên benchmark proxy để sửa.
