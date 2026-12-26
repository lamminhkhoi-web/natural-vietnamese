# natural-vietnamese: MCP Server

Cần Python 3.9 trở lên, không cần cài thêm gói nào. Server chạy tại máy và không gửi văn bản đi đâu.

Thêm vào cấu hình MCP của ứng dụng, thay đường dẫn cho đúng máy bạn:

```json
{
  "mcpServers": {
    "natural-vietnamese": {
      "command": "python3",
      "args": ["/duong/dan/toi/mcp-server/server.py"]
    }
  }
}
```

| Công cụ | Tham số | Việc làm |
|---|---|---|
| `get_style_guide` | `genre` | Hướng dẫn viết theo thể loại |
| `check_vietnamese_rules` | `text`, `genre`, `medium` | Chỉ ra chỗ nên xem lại |
| `lookup_pattern` | `phrase` | Tra quy tắc và ví dụ của một cụm từ |

Bộ dò chỉ bắt được những lỗi có mẫu rõ ràng. Lỗi về nhịp câu hay chủ thể của trạng ngữ vẫn cần người hoặc AI đọc lại.

Giấy phép: code theo MIT (`LICENSE`), bộ quy tắc trong `rules.json` theo CC BY-NC-SA 4.0 (`LICENSE-RULES`), không dùng cho mục đích thương mại.
