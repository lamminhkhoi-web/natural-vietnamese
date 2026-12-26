#!/usr/bin/env python3
"""MCP Server tối giản cho natural-vietnamese (stdio, không cần cài thêm gói nào).

Ba công cụ: get_style_guide, check_vietnamese_rules, lookup_pattern.
Chạy tại máy, không gửi văn bản đi đâu.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from nv_core import RuleBook, format_rule

BOOK = RuleBook.from_file(Path(__file__).resolve().parent / "rules.json")
PROTOCOLS = ("2025-06-18", "2025-03-26", "2024-11-05")

GENRE = {
    "type": "string",
    "enum": ["general", *BOOK.genres],
    "description": "Thể loại: " + "; ".join(
        ["general = quy tắc chung"] + [f"{i} = {g['name']}" for i, g in BOOK.genres.items()]),
}
READ_ONLY = {"readOnlyHint": True, "openWorldHint": False}
TOOLS = [
    {
        "name": "get_style_guide",
        "description": "Lấy hướng dẫn viết tiếng Việt tự nhiên theo thể loại. Gọi trước khi viết hoặc dịch một bài tiếng Việt.",
        "inputSchema": {"type": "object", "properties": {"genre": GENRE}},
        "annotations": READ_ONLY,
    },
    {
        "name": "check_vietnamese_rules",
        "description": "Soi văn bản tiếng Việt, chỉ ra chỗ có dấu hiệu dịch thô, viết dư, sai hô ứng. Mức warning nên sửa, mức hint chỉ là gợi ý xem lại. Không có kết quả không có nghĩa là văn đã hay.",
        "inputSchema": {
            "type": "object",
            "required": ["text"],
            "properties": {
                "text": {"type": "string", "description": "Văn bản cần soi"},
                "genre": GENRE,
                "medium": {"type": "string", "enum": ["any", "written", "spoken"], "description": "Văn viết hay văn nói"},
            },
        },
        "annotations": READ_ONLY,
    },
    {
        "name": "lookup_pattern",
        "description": "Tra quy tắc và ví dụ liên quan tới một từ hay cụm từ, tiếng Việt hoặc tiếng Anh (vd: “đề cập đến”, “mà”, “clear with”).",
        "inputSchema": {
            "type": "object",
            "required": ["phrase"],
            "properties": {"phrase": {"type": "string", "description": "Từ hoặc cụm từ cần tra"}},
        },
        "annotations": READ_ONLY,
    },
]


def _text(args: dict, key: str) -> str:
    value = args.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Thiếu tham số “{key}”.")
    return value


def call_tool(name: str, args: dict) -> str:
    if name == "get_style_guide":
        return BOOK.style_guide(args.get("genre"))
    if name == "check_vietnamese_rules":
        found = BOOK.check(_text(args, "text"), args.get("genre"), args.get("medium") or "any")
        if not found:
            return "Không thấy mẫu lỗi nào trong kho quy tắc. Vẫn nên đọc lại để nghe nhịp câu."
        lines = [f"Có {len(found)} chỗ nên xem lại:"]
        lines += [f"- [{f['severity']}] dòng {f['line']}, {f['rule_id']}: “{f['excerpt']}”. {f['message']}" for f in found]
        return "\n".join(lines)
    if name == "lookup_pattern":
        phrase = _text(args, "phrase")
        rules = BOOK.lookup(phrase)
        return "\n\n".join(map(format_rule, rules)) or f"Chưa có quy tắc nào về “{phrase}”."
    raise KeyError(name)


def handle(msg: dict) -> dict | None:
    method, mid, params = msg.get("method"), msg.get("id"), msg.get("params") or {}
    if mid is None:  # thông báo, không cần trả lời
        return None

    def ok(result):
        return {"jsonrpc": "2.0", "id": mid, "result": result}

    def err(code, message):
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": code, "message": message}}

    if method == "initialize":
        asked = params.get("protocolVersion")
        return ok({
            "protocolVersion": asked if asked in PROTOCOLS else PROTOCOLS[0],
            "capabilities": {"tools": {}},
            "serverInfo": {"name": BOOK.name, "version": BOOK.version},
        })
    if method == "ping":
        return ok({})
    if method == "tools/list":
        return ok({"tools": TOOLS})
    if method == "tools/call":
        try:
            text, failed = call_tool(params.get("name"), params.get("arguments") or {}), False
        except KeyError:
            return err(-32602, f"Không có công cụ “{params.get('name')}”.")
        except ValueError as e:
            text, failed = str(e), True
        return ok({"content": [{"type": "text", "text": text}], "isError": failed})
    return err(-32601, f"Không hỗ trợ “{method}”.")


def main() -> None:
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            msg = json.loads(line)
            reply = handle(msg) if isinstance(msg, dict) else {
                "jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Yêu cầu không hợp lệ."}}
        except json.JSONDecodeError:
            reply = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "JSON hỏng."}}
        if reply is not None:
            print(json.dumps(reply, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
