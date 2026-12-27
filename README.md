# natural-vietnamese

Bộ quy tắc, preset và plugin giúp các AI (ChatGPT, Claude, Gemini, NotebookLM và các AI agent hỗ trợ Skill/MCP) viết tiếng Việt tự nhiên, đúng ngữ cảnh, đúng thể loại và dễ tiếp thu.

> **English summary:** A source-available, source-grounded Vietnamese style guide, prompt presets, Agent Skill, and zero-dependency MCP Server that help AI systems write natural, context-aware Vietnamese instead of stiff English-to-Vietnamese translationese or overly choppy notes.

---

## Vì sao có dự án này?

Hầu hết các AI hiện nay vẫn tư duy bằng tiếng Anh rồi dịch sang tiếng Việt. Khi không có hướng dẫn rõ, câu văn rất dễ rơi vào một trong hai thái cực:

1. **Dịch thô, nặng nề (kiểu thường gặp ở NotebookLM):** lạm dụng “Việc…” ở đầu câu, bị động dịch sát (“được xem là”, “được thực hiện bởi”), chèn cụm xen giữa cắt đôi câu, hoặc ghép nhiều từ Hán-Việt trừu tượng khó hiểu.
2. **Gọn quá tay thành cộc lốc (khi ép AI “viết ngắn”):** làm rơi mất các hư từ xương sống của tiếng Việt như “thứ” (“sự kiện ba”), “từ… đến…”, “giữa”, động từ nối “là”, hoặc nhầm giữa “chúng tôi” và “chúng ta”.

`natural-vietnamese` giải quyết cả hai bằng một bộ quy tắc cân bằng hai chiều, phân tầng theo thể loại (học thuật/chính luận, bài giảng/hướng dẫn, tiểu thuyết/kể chuyện, giao tiếp công việc) và đi kèm dữ liệu kiểm thử tự động.

---

## Bên trong có gì?

| Đường dẫn | Công dụng |
|---|---|
| `dist/presets/chatgpt.txt` | Bản ngắn dán vào **ChatGPT** (*Custom Instructions* hoặc *GPTs*) |
| `dist/presets/claude.txt` | Bản đầy đủ dán vào **Claude** (*Project instructions*, *Styles* hoặc *Profile*) |
| `dist/presets/gemini.txt` | Bản đầy đủ dán vào **Gemini** (*Gems* hoặc đầu cuộc trò chuyện) |
| `dist/presets/notebooklm.txt` | Bản gọn dán vào **NotebookLM** (*Configure Chat → Custom*) |
| `dist/natural-vietnamese/SKILL.md` | **Agent Skill** dùng cho các tác nhân AI hỗ trợ `SKILL.md` |
| `dist/mcp-server/` | **MCP Server** không cần cài thêm thư viện (chỉ cần Python 3) |
| `rules/` | Nguồn dữ liệu JSON duy nhất (mọi thứ trong `dist/` đều sinh ra từ đây) |
| `evals/` | Bộ kịch bản kiểm thử và lệnh `selftest` chống hồi quy |

---

## Cách cài nhanh

### 1. Người dùng phổ thông (copy và dán một lần)
- **NotebookLM:** mở notebook → bấm biểu tượng **Cấu hình** (góc trên bên phải khung Chat) → chọn **Custom** → dán nội dung `dist/presets/notebooklm.txt` → **Save**.
- **Claude:** vào **Settings → Your Claude → Instructions** để áp dụng toàn tài khoản (hoặc **Projects → Set project instructions** / **Styles** nếu chỉ muốn bật khi cần) → dán `dist/presets/claude.txt`.
- **Gemini:** tạo một **Gem** mới → dán `dist/presets/gemini.txt` vào ô **Instructions**.
- **ChatGPT:** vào **Settings → Personalization → Custom Instructions** → dán `dist/presets/chatgpt.txt`.
- **Calibre (plugin Ebook Translator):** dùng một prompt dịch ngắn gọn có giữ thẻ `<tlang>` (không dán nguyên file chat dài để tiết kiệm token API), và nên kèm 2–3 dòng quy ước xưng hô cố định cho nhân vật chính của cuốn sách.

> **Lưu ý quan trọng:** Sau khi dán preset hoặc cài Skill, **hãy mở một cuộc trò chuyện MỚI** để AI áp dụng trọn vẹn. Các cuộc trò chuyện cũ có sẵn nhiều câu trả lời trước đó nên AI vẫn dễ giữ quán tính giọng văn cũ.

### Kỳ vọng thực tế theo từng AI
Mỗi mô hình vẫn giữ một phần "tính nết gốc" của riêng mình:
- **Gemini & NotebookLM** vốn thiên về văn dài và học thuật nên bản preset tập trung gỡ độ nặng, cắt dịch thô và giúp dễ tiếp thu hơn rõ rệt.
- **Claude** vốn thiên về văn cô đọng, nên bản `claude.txt` từ `v1.1` đặt thêm phần dẫn nhập về nhịp văn tròn đầy kèm một cặp đoạn mẫu đối chiếu để tránh câu cụt kiểu ghi chú.

### 2. Dành cho AI Agent (`SKILL.md`)
Sao chép cả thư mục `dist/natural-vietnamese/` vào thư mục `skills/` của công cụ bạn đang dùng. File `SKILL.md` bên trong sẽ được agent tự nhận diện.

### 3. Dành cho MCP Server
Mở `dist/mcp-server/README.md` để xem cấu hình kết nối. Server chạy bằng Python chuẩn, không cần `pip install` thêm gói nào, và cung cấp các công cụ tra cứu quy tắc theo thể loại cũng như rà lỗi câu chữ tiếng Việt.

---

## Cách tự build và kiểm thử

Chỉ cần Python 3:

```bash
python3 scripts/build_outputs.py        # Kiểm tra schema và xuất lại dist/
python3 evals/run_evals.py selftest     # Kiểm tra mẫu dò và dữ liệu đối chứng
```

Nếu đang thử quy tắc mới ở trạng thái `review` trong `rules/incoming/`, chạy:

```bash
python3 scripts/build_outputs.py --preview
```

Bản xem thử sẽ được xuất sang `dist-preview/` và không ghi đè lên `dist/`.

---

## Nguyên tắc bản quyền

Kho lưu trữ này **không chứa sách PDF hay đoạn trích dài từ sách có bản quyền**. Mọi ví dụ trong `rules/` và `dist/` đều là câu tự viết ngắn để minh hoạ quy tắc.

---

## Giấy phép

- **Bộ quy tắc, preset và Skill** (`rules/`, `dist/presets/`, `dist/natural-vietnamese/`, `dist/mcp-server/rules.json`): [CC BY-NC-SA 4.0](LICENSES/CC-BY-NC-SA-4.0.txt). Bạn được dùng và sửa lại nếu ghi nguồn, không dùng cho mục đích thương mại, và chia sẻ bản sửa theo cùng giấy phép.
- **Code** (`src/`, `scripts/`, `evals/`, phần còn lại của `dist/mcp-server/`): [MIT](LICENSES/MIT.txt).

Chi tiết ở [LICENSE.md](LICENSE.md). © 2026 natural-vietnamese contributors.

---

## Đóng góp

Nếu bạn bắt gặp một câu AI viết còn cứng, lệch ngữ cảnh, khác biệt vùng miền (Bắc/Trung/Nam) hoặc muốn bổ sung cách diễn đạt hay hơn, xem hướng dẫn tại [CONTRIBUTING.md](CONTRIBUTING.md).
