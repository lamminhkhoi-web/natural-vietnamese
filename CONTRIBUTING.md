# Đóng góp cho `natural-vietnamese`

Cảm ơn bạn muốn chung tay làm tiếng Việt của AI tự nhiên và chuẩn xác hơn. Một người dù rành tiếng Việt đến đâu cũng khó bao quát hết sắc thái vùng miền, ngành nghề và tình huống đời thường, nên đóng góp của cộng đồng là phần giá trị nhất của dự án.

---

## 1. Cách dễ nhất: gửi một cặp câu (không cần biết code)

Bạn chỉ cần mở một Issue hoặc gửi góp ý theo mẫu ngắn này:

- **Câu AI hay viết (chưa ổn):** *(ví dụ tự viết)*
- **Câu người Việt sẽ nói (tự nhiên hơn):** *(ví dụ tự viết)*
- **Ngữ cảnh / thể loại:** học thuật, bài giảng, kể chuyện, hay công việc (email, tin nhắn, CSKH)
- **Vùng miền (nếu có):** trung tính, miền Bắc, miền Trung, hay miền Nam
- **Lý do ngắn:** vì sao câu đầu nghe cứng, lệch nghĩa, hoặc thiếu sắc thái

> Mẹo nhỏ: nhiều khi một cụm từ nghe cứng ở văn bản hành chính lại rất hợp khi dung hoà hai bên hoặc kể chuyện. Hãy ghi rõ ngữ cảnh để tránh cấm máy móc.

---

## 2. Cách dành cho người muốn gửi Pull Request (`rules/incoming/`)

1. Chép `rules/incoming/_template.json` thành một file mới trong `rules/incoming/` (ví dụ: `rules/incoming/mien-nam-01.json`).
2. Đánh số `id` từ `101` trở lên theo đúng tiền tố trụ cột (`CB`, `HT`, `CS`, `VD`, `CU`, `TC`, `TV`, `CT`), không trùng `id` đã có.
3. Để `"status": "review"` để người duyệt kiểm tra trước khi đưa vào `dist/`.
4. Kiểm tra lại trước khi tạo PR:

```bash
python3 scripts/build_outputs.py --preview
python3 evals/run_evals.py selftest
```

---

## 3. Bốn nguyên tắc bắt buộc

1. **An toàn bản quyền:** mọi câu ví dụ phải tự viết, không chép nguyên văn từ sách, báo hay bài viết còn bản quyền (schema giới hạn mỗi ví dụ tối đa 200 ký tự). Tuyệt đối không commit file `.pdf`, `.epub` hoặc văn bản thô trích từ sách.
2. **Đừng cực đoan một chiều:** quy tắc phải cân bằng giữa việc bỏ lối dịch thô từ tiếng Anh và việc giữ đủ hư từ xương sống của tiếng Việt. Nếu một cách nói vẫn đúng trong ngữ cảnh cụ thể, hãy ghi rõ vào mục `exceptions`.
3. **Nhất quán vùng miền:** nếu đóng góp từ vựng Bắc, Trung hay Nam, hãy ghi chú rõ để AI không trộn lẫn hai vùng trong cùng một câu.
4. **Giấy phép:** khi gửi đóng góp, bạn đồng ý phát hành phần quy tắc theo CC BY-NC-SA 4.0 và phần code theo MIT, như trong [LICENSE.md](LICENSE.md).
