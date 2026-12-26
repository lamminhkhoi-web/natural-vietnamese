# `rules/`: nguồn dữ liệu duy nhất của `natural-vietnamese`

Mọi thứ trong `dist/` đều sinh ra từ đây. Đừng sửa tay `dist/`.

| Đường dẫn | Nội dung |
|---|---|
| `schema/rules-file.schema.json` | Khuôn của mọi file quy tắc |
| `meta.json` | Tên, phiên bản, trụ cột, danh mục nguồn |
| `genres.json` | Bốn thể loại và giọng văn |
| `platforms.json` | Lời mở, lời kết và giới hạn ký tự của từng nền tảng |
| `core/*.json` | Quy tắc đã nhập kho |
| `incoming/*.json` | Quy tắc mới chờ duyệt |

## Thêm đợt quy tắc mới

1. Chép `incoming/_template.json` thành file mới, ví dụ `incoming/there-there-01.json`. File có tên bắt đầu bằng `_` được bỏ qua.
2. Quy tắc mới đánh số từ 101 trở đi theo tiền tố của trụ cột (`CB`, `HT`, `CS`, `VD`, `CU`, `TC`, `TV`, `CT`), không trùng id đã có. Để `status` là `review`.
   - `kind` chỉ nhận: `cut` (cắt bỏ), `keep` (giữ lại), `nuance` (sắc thái, hàm ý), `syntax` (cú pháp, chính tả), `lexical` (từ vựng), `voice` (giọng, xưng hô).
   - Quy tắc dùng cho mọi thể loại thì ghi `genres` là `["all"]`, đừng liệt kê từng cái, để sau này thêm thể loại mới khỏi bị sót.
   - Mục trong `detect` không có `id`.
3. Chạy `python3 scripts/build_outputs.py --preview`. Bản xem thử, gồm cả quy tắc đang chờ, nằm trong `dist-preview/`.
4. Tổng biên tập duyệt thì đổi `status` thành `approved`, rồi chạy `python3 scripts/build_outputs.py` và `python3 evals/run_evals.py selftest`.

File đã gộp vào `core/` thì chuyển sang `incoming/merged/`, script không đọc thư mục này.

File `.md` thả vào `incoming/` không tự build được. Script sẽ nhắc tên file để người hoặc AI chuyển sang JSON.

## Luật về nội dung

- Ví dụ phải tự viết. Không chép câu từ sách, kể cả câu ngắn. Schema giới hạn mỗi ví dụ 200 ký tự.
- `sources` chỉ ghi quy tắc bắt nguồn từ đâu, không kèm trích dẫn.
- `detect` chỉ thêm khi mẫu dò ít bắt nhầm. Dùng `warning` cho lỗi gần như chắc chắn, `hint` cho chỗ nên xem lại.
- Mỗi mẫu dò phải bắt được ít nhất một câu `bad` của chính quy tắc đó, và không bắt câu `good` nào trong toàn kho. `selftest` kiểm tra điều này.
- `preset.full` vào preset của Claude, Gemini và `SKILL.md`. `preset.short` vào preset ngắn của ChatGPT và NotebookLM, chỉ thêm khi thật cần vì chỗ có hạn.
