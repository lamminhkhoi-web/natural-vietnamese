#!/usr/bin/env python3
"""Kiểm tra rules/ rồi sinh dist/ cho mọi nền tảng.

  python3 scripts/build_outputs.py            build dist/ từ quy tắc đã duyệt
  python3 scripts/build_outputs.py --preview  build dist-preview/, gồm cả quy tắc chờ duyệt
  python3 scripts/build_outputs.py --check    chỉ kiểm tra dữ liệu, không ghi file
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES = ROOT / "rules"
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))
from nv_core import RuleBook, format_rule  # noqa: E402

TYPES = {"object": dict, "array": list, "string": str, "integer": int}


class BuildError(Exception):
    pass


def read_json(path: Path) -> dict:
    try:
        return json.loads(unicodedata.normalize("NFC", path.read_text(encoding="utf-8")))
    except json.JSONDecodeError as e:
        raise BuildError(f"{path.relative_to(ROOT)}: JSON hỏng ở dòng {e.lineno}: {e.msg}")


def validate(value, schema: dict, where: str) -> list:
    """Kiểm tra theo phần JSON Schema mà dự án dùng."""
    kind = schema.get("type")
    if kind and (not isinstance(value, TYPES[kind]) or (kind == "integer" and isinstance(value, bool))):
        return [f"{where}: phải là {kind}"]
    errors = []
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{where}: “{value}” không nằm trong {schema['enum']}")
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            errors.append(f"{where}: quá ngắn")
        if len(value) > schema.get("maxLength", len(value)):
            errors.append(f"{where}: dài {len(value)} ký tự, tối đa {schema['maxLength']}")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errors.append(f"{where}: “{value}” không khớp {schema['pattern']}")
    if isinstance(value, int) and value < schema.get("minimum", value):
        errors.append(f"{where}: nhỏ hơn {schema['minimum']}")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            errors.append(f"{where}: cần ít nhất {schema['minItems']} mục")
        for i, item in enumerate(value):
            errors += validate(item, schema.get("items", {}), f"{where}[{i}]")
    if isinstance(value, dict):
        props = schema.get("properties", {})
        errors += [f"{where}: thiếu “{k}”" for k in schema.get("required", []) if k not in value]
        for k, v in value.items():
            if k in props:
                errors += validate(v, props[k], f"{where}.{k}")
            elif schema.get("additionalProperties") is False:
                errors.append(f"{where}: có trường lạ “{k}”")
    return errors


def load(include_review: bool = False) -> tuple:
    """Trả về (gói dữ liệu, danh sách id chờ duyệt). Có lỗi thì ném BuildError."""
    schema = read_json(RULES / "schema" / "rules-file.schema.json")
    meta = read_json(RULES / "meta.json")
    genres = read_json(RULES / "genres.json")["genres"]
    pillars = {p["id"] for p in meta["pillars"]}
    sources = {s["id"] for s in meta["sources"]}
    genre_ids = {g["id"] for g in genres} | {"all"}

    errors, rules, seen = [], [], {}
    files = sorted((RULES / "core").glob("*.json")) + sorted((RULES / "incoming").glob("*.json"))
    for path in files:
        if path.name.startswith(("_", ".")):
            continue
        rel = str(path.relative_to(ROOT))
        data = read_json(path)
        bad = validate(data, schema, rel)
        if bad:
            errors += bad
            continue
        for rule in data["rules"]:
            where = f"{rel} {rule['id']}"
            if rule["id"] in seen:
                errors.append(f"{where}: trùng id với {seen[rule['id']]}")
            seen[rule["id"]] = rel
            if rule["pillar"] not in pillars:
                errors.append(f"{where}: trụ cột lạ “{rule['pillar']}”")
            errors += [f"{where}: nguồn lạ “{s}”, thêm vào meta.json" for s in rule["sources"] if s not in sources]
            errors += [f"{where}: thể loại lạ “{g}”" for g in rule["genres"] if g not in genre_ids]
            for d in rule.get("detect", []):
                if ("pattern" in d) == ("max_sentence_words" in d):
                    errors.append(f"{where}: mỗi mục detect cần đúng một trong pattern, max_sentence_words")
                elif "pattern" in d:
                    try:
                        if re.compile(d["pattern"]).search(""):
                            errors.append(f"{where}: regex khớp cả chuỗi rỗng: {d['pattern']}")
                    except re.error as e:
                        errors.append(f"{where}: regex hỏng ({e}): {d['pattern']}")
            rules.append(rule)
    if errors:
        raise BuildError("\n".join(errors))

    waiting = [r["id"] for r in rules if r["status"] == "review"]
    if not include_review:
        rules = [r for r in rules if r["status"] == "approved"]
    bundle = {"name": meta["name"], "version": meta["version"], "license": meta["license"],
              "copyright": meta["copyright"], "pillars": meta["pillars"],
              "genres": genres, "sources": meta["sources"], "rules": rules}
    return bundle, waiting


def build_preset(book: RuleBook, platform: dict) -> str:
    variant = platform["variant"]
    out = [platform["intro"]]
    if variant == "full":
        common = [r for r in book.rules if "all" in r["genres"]]
        out += book.preset_sections(common, "full", heading="")
        out += ["", "Giọng văn theo thể loại:"]
        for g in book.genres.values():
            out.append(f"- {g['name']}: {g['tone']} Giữ: {g['keep']} Tránh: {g['avoid']}")
            out += [f"- Riêng thể loại này: {r['preset']['full']}" for r in book.rules
                    if g["id"] in r["genres"] and r.get("preset", {}).get("full")]
    else:
        out += [""] + [f"- {r['preset']['short']}" for r in book.rules if r.get("preset", {}).get("short")]
    if platform["outro"]:
        out += ["", platform["outro"]]
    text = "\n".join(out) + "\n"
    if len(text) > platform["max_chars"]:
        raise BuildError(f"Preset {platform['id']} dài {len(text)} ký tự, vượt mức {platform['max_chars']} "
                         "trong rules/platforms.json. Rút gọn hoặc bỏ bớt preset.")
    return text


SKILL = """---
name: {name}
description: Viết, dịch và biên tập tiếng Việt cho tự nhiên, đúng ngữ pháp, đúng thể loại, không còn mùi dịch từ tiếng Anh. Dùng mỗi khi câu trả lời, bài viết, bài giảng, email, bản tóm tắt hay truyện cần viết bằng tiếng Việt, hoặc khi người dùng muốn sửa văn bản tiếng Việt cho mượt hơn.
license: CC-BY-NC-SA-4.0
---

# Viết tiếng Việt tự nhiên

Nguyên tắc gốc: cắt lối dịch thô, nhưng giữ đủ hư từ để câu tròn. Câu cụt như ghi chú cũng là lỗi.

## Cách làm

1. Xác định thể loại và người đọc, chọn giọng ở bảng dưới, chốt cách xưng hô.
2. Viết theo ý, không dịch từng chữ từ tiếng Anh.
3. Đọc lại một lượt theo các quy tắc bên dưới. Câu nghe như dịch thì viết lại cả câu, đừng chỉ thay một chữ.
4. Khi sửa bài của người khác, giữ ý và giọng của họ, chỉ sửa chỗ có lý do.

Cần ví dụ đúng sai và ngoại lệ của từng quy tắc thì mở [references/rules.md](references/rules.md).

## Giọng văn theo thể loại

| Thể loại | Giọng | Giữ | Tránh |
|---|---|---|---|
{genres}

Bài không thuộc thể loại nào ở trên thì dùng các quy tắc chung.
{rules}
"""


def build_skill(book: RuleBook) -> tuple:
    genres = "\n".join(f"| {g['name']} | {g['tone']} | {g['keep']} | {g['avoid']} |" for g in book.genres.values())
    common = [r for r in book.rules if "all" in r["genres"]]
    lines = book.preset_sections(common, "full", heading="## ")
    for g in book.genres.values():
        own = [r["preset"]["full"] for r in book.rules if g["id"] in r["genres"] and r.get("preset", {}).get("full")]
        if own:
            lines += ["", f"## Riêng cho {g['name']}", ""] + [f"- {x}" for x in own]
    skill = SKILL.format(name=book.name, genres=genres, rules="\n".join(lines))

    ref = [f"# Quy tắc chi tiết ({book.name} {book.version})"]
    for p in book.pillars:
        ref += ["", f"## {p['title']}", "", p["summary"]]
        for r in book.rules:
            if r["pillar"] == p["id"]:
                ref += ["", format_rule(r)]
    return skill, "\n".join(ref) + "\n"


MCP_README = """# natural-vietnamese: MCP Server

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
"""


def build(out: Path, book: RuleBook, bundle: dict) -> list:
    """Dựng mọi thứ trong bộ nhớ trước, có lỗi thì bản dist cũ vẫn còn nguyên."""
    files = {}
    platforms = read_json(RULES / "platforms.json")["platforms"]
    readme = ["# Preset dán nhanh", "", "| File | Dán vào | Số ký tự |", "|---|---|---:|"]
    for p in platforms:
        text = build_preset(book, p)
        files[f"presets/{p['id']}.txt"] = text
        readme.append(f"| `{p['id']}.txt` | {p['name']}: {p['where']} | {len(text)} |")
    files["presets/README.md"] = "\n".join(readme) + "\n"
    skill, ref = build_skill(book)
    files["natural-vietnamese/SKILL.md"] = skill
    files["natural-vietnamese/references/rules.md"] = ref
    files["mcp-server/server.py"] = (SRC / "mcp_server.py").read_text(encoding="utf-8")
    files["mcp-server/nv_core.py"] = (SRC / "nv_core.py").read_text(encoding="utf-8")
    files["mcp-server/rules.json"] = json.dumps(bundle, ensure_ascii=False, indent=1) + "\n"
    files["mcp-server/README.md"] = MCP_README
    mit, cc = ((ROOT / "LICENSES" / n).read_text(encoding="utf-8") for n in ("MIT.txt", "CC-BY-NC-SA-4.0.txt"))
    files["mcp-server/LICENSE"] = mit
    files["mcp-server/LICENSE-RULES"] = cc
    files["natural-vietnamese/LICENSE"] = cc
    files["presets/LICENSE"] = cc

    for sub in ("presets", "natural-vietnamese", "mcp-server"):
        shutil.rmtree(out / sub, ignore_errors=True)
    for rel, text in files.items():
        path = out / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return sorted(files)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--preview", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = ap.parse_args()
    try:
        bundle, waiting = load(include_review=args.preview)
        book = RuleBook(bundle)
        print(f"{len(book.rules)} quy tắc hợp lệ.")
        if waiting:
            print(f"Chờ duyệt ({len(waiting)}): {', '.join(waiting)}")
        for md in sorted((RULES / "incoming").glob("*.md")):
            print(f"Chưa chuyển sang JSON, không được build: {md.relative_to(ROOT)}")
        if not args.check:
            out = ROOT / ("dist-preview" if args.preview else "dist")
            for rel in build(out, book, bundle):
                print(f"  {out.name}/{rel}")
    except BuildError as e:
        print(f"Dừng lại, chưa ghi file nào:\n{e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
