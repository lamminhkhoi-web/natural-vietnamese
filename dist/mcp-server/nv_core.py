"""Lõi của natural-vietnamese: soi văn bản, tra quy tắc, lấy hướng dẫn theo thể loại.

Chỉ dùng thư viện chuẩn, chạy được từ Python 3.9. Dữ liệu vào là gói rules.json do
scripts/build_outputs.py sinh ra.
"""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

SEVERITIES = ("warning", "hint")
_SENTENCE = re.compile(r"[^.!?…\n]+")


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def fold(text: str) -> str:
    """Bỏ dấu và viết thường, để tra được cả khi gõ không dấu."""
    text = unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
    return "".join(c for c in text if not unicodedata.combining(c))


class RuleBook:
    def __init__(self, bundle: dict):
        self.name = bundle["name"]
        self.version = bundle["version"]
        self.pillars = bundle["pillars"]
        self.genres = {g["id"]: g for g in bundle["genres"]}
        self.rules = bundle["rules"]
        self._detectors = []
        for rule in self.rules:
            for d in rule.get("detect", []):
                regex = re.compile(nfc(d["pattern"]), re.IGNORECASE | re.MULTILINE) if "pattern" in d else None
                self._detectors.append((rule, d, regex))

    @classmethod
    def from_file(cls, path) -> "RuleBook":
        return cls(json.loads(Path(path).read_text(encoding="utf-8")))

    def resolve_genre(self, genre: str | None) -> str | None:
        """Nhận id hoặc tên gọi tiếng Việt. None hoặc "general" là chỉ lấy quy tắc chung."""
        if not genre or genre.strip().lower() == "general":
            return None
        wanted = fold(nfc(genre).strip())
        for gid, g in self.genres.items():
            if wanted in [gid, fold(g["name"])] + [fold(a) for a in g["aliases"]]:
                return gid
        raise ValueError(f"Không có thể loại “{genre}”. Chọn: general, {', '.join(self.genres)}.")

    def rules_for(self, genre: str | None) -> list:
        gid = self.resolve_genre(genre)
        return [r for r in self.rules if "all" in r["genres"] or gid in r["genres"]]

    def check(self, text: str, genre: str | None = None, medium: str = "any") -> list:
        """Trả về các chỗ nên xem lại, theo thứ tự xuất hiện."""
        text = nfc(text)
        active = {r["id"] for r in self.rules_for(genre)}
        found = []
        for rule, d, regex in self._detectors:
            if rule["id"] not in active:
                continue
            if medium != "any" and rule["medium"] not in ("any", medium):
                continue
            if regex is not None:
                spans = [m.span() for m in regex.finditer(text)]
            else:
                spans = [m.span() for m in _SENTENCE.finditer(text)
                         if len(m.group().split()) > d["max_sentence_words"]]
            for start, end in spans:
                excerpt = " ".join(text[start:end].split())
                found.append({
                    "rule_id": rule["id"],
                    "title": rule["title"],
                    "severity": d["severity"],
                    "line": text.count("\n", 0, start) + 1,
                    "start": start,
                    "excerpt": excerpt if len(excerpt) <= 120 else excerpt[:117] + "…",
                    "message": d["message"],
                })
        return sorted(found, key=lambda f: (f["start"], SEVERITIES.index(f["severity"])))

    def lookup(self, phrase: str, limit: int = 5) -> list:
        """Tìm quy tắc liên quan tới một từ hay cụm từ. Khớp đúng dấu được ưu tiên."""
        phrase = nfc(phrase).strip().lower()
        if not phrase:
            return []
        scored = []
        for rule in self.rules:
            score = 0
            # Chỉ so không dấu khi người dùng gõ không dấu, kẻo “đề” lẫn với “để”.
            for transform, weight in ((str.lower, 2), (fold, 1)) if phrase == fold(phrase) else ((str.lower, 2),):
                p = transform(phrase)
                word = re.compile(r"(?<!\w)" + re.escape(p) + r"(?!\w)")
                keywords = [transform(nfc(k)) for k in rule.get("keywords", [])]
                examples = " ".join(v for e in rule["examples"] for v in e.values())
                if p in keywords:
                    score += 10 * weight
                elif any(word.search(k) or re.search(r"(?<!\w)" + re.escape(k) + r"(?!\w)", p) for k in keywords):
                    score += 4 * weight
                if word.search(transform(nfc(rule["title"] + " " + rule["statement"]))):
                    score += 3 * weight
                if word.search(transform(nfc(examples))):
                    score += weight
            if score:
                scored.append((score, rule))
        scored.sort(key=lambda s: -s[0])
        return [r for _, r in scored[:limit]]

    def style_guide(self, genre: str | None = None) -> str:
        gid = self.resolve_genre(genre)
        out = [f"# Hướng dẫn viết tiếng Việt tự nhiên ({self.name} {self.version})"]
        if gid:
            g = self.genres[gid]
            out += ["", f"## Giọng văn: {g['name']}", "", f"- Giọng: {g['tone']}",
                    f"- Giữ: {g['keep']}", f"- Tránh: {g['avoid']}"]
        out += self.preset_sections(self.rules_for(genre), "full", heading="## ")
        return "\n".join(out) + "\n"

    def preset_sections(self, rules: list, variant: str, heading: str) -> list:
        out = []
        for p in self.pillars:
            lines = [r["preset"][variant] for r in rules
                     if r["pillar"] == p["id"] and r.get("preset", {}).get(variant)]
            if lines:
                out += ["", f"{heading}{p['title']}", ""] if heading.startswith("#") else ["", f"{heading}{p['title']}:"]
                out += [f"- {line}" for line in lines]
        return out


def format_rule(rule: dict) -> str:
    out = [f"### {rule['id']}. {rule['title']}", "", rule["statement"], ""]
    for e in rule["examples"]:
        note = f" ({e['note'].rstrip('.')})" if e.get("note") else ""
        if e.get("bad"):
            out.append(f"- ❌ {e['bad']}")
            out.append(f"  ✅ {e['good']}{note}")
        else:
            out.append(f"- ✅ {e['good']}{note}")
    for x in rule.get("exceptions", []):
        out.append(f"- Ngoại lệ: {x}")
    return "\n".join(out)
