"""Issue #12: pseudonymise personal data and blank the bid price before any text goes to a model.
Pseudonymisation is NOT anonymisation: the mapping stays local and the data remains personal data."""
from __future__ import annotations
import re

# shortcut: regexes cover common Vietnamese formats only; names need a list or NER, add when real files show misses
_PATTERNS = [
    ("CCCD", re.compile(r"(?<!\d)\d{12}(?!\d)")),
    ("PHONE", re.compile(r"(?<!\d)(?:\+84|0)\d{9}(?!\d)")),
    ("EMAIL", re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")),
    ("DOB", re.compile(r"(?<!\d)\d{1,2}/\d{1,2}/(?:19|20)\d{2}(?!\d)")),
]
_PRICE = re.compile(r"(?i)(giá\s+(?:chào|dự\s+thầu)[^\n:]{0,20}:?\s*)[\d.,]+(\s*(?:đồng|vnđ|vnd|tỷ|triệu)?)")


class Pseudonymizer:
    def __init__(self, names: list[str] | None = None):
        self.names = names or []        # known personal names (e.g. legal representative), supplied by the user
        self.map: dict[str, str] = {}   # token -> original, kept locally, never sent out

    def _tok(self, kind: str, val: str) -> str:
        for t, v in self.map.items():
            if v == val and t.startswith(kind + "_"):
                return f"[{t}]"
        t = f"{kind}_{sum(1 for k in self.map if k.startswith(kind + '_')) + 1:02d}"
        self.map[t] = val
        return f"[{t}]"

    def clean(self, text: str) -> str:
        text = _PRICE.sub(lambda m: m.group(1) + "[GIÁ_ĐÃ_CHE]" + m.group(2), text)
        for kind, rx in _PATTERNS:
            text = rx.sub(lambda m, k=kind: self._tok(k, m.group(0)), text)
        for n in self.names:
            text = text.replace(n, self._tok("NAME", n))
        return text

    def restore(self, text: str) -> str:
        for t, v in self.map.items():
            text = text.replace(f"[{t}]", v)
        return text
