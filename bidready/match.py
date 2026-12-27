"""Issue #6: find candidate evidence lines for a requirement (glossary + number/unit regex).
No model, no score from a model: confidence is a fixed signal from what the line contains."""
from __future__ import annotations
import re
import unicodedata
from .schema import Evidence, Requirement

# shortcut: tiny hand-made glossary; extend from the dev set, upgrade to bge-m3 for attrs outside it
GLOSSARY: dict[str, list[str]] = {
    "table_width_with_rails": ["chiều rộng mặt bàn", "độ rộng mặt bàn", "table width", "width with rails", "width"],
    "table_length": ["chiều dài mặt bàn", "table length", "length"],
    "weight": ["trọng lượng", "khối lượng", "weight"],
    "power": ["công suất", "power"],
    "voltage": ["điện áp", "voltage"],
    "noise": ["độ ồn", "tiếng ồn", "noise"],
}
_NUM = re.compile(r"(\d+(?:[.,]\d+)?)\s*(mm|cm|m|kg|g|kw|w|kv|v|db|°|deg|%|ml|l)\b", re.I)
_TOL = re.compile(r"(?:±|\+/-|\+-)\s*(\d+(?:[.,]\d+)?)")


def _norm(s: str) -> str:
    return unicodedata.normalize("NFC", s).lower()


def _f(x: str) -> float:
    return float(x.replace(",", "."))


def find_candidates(req: Requirement, pages: dict[int, str], source: str = "catalogue") -> list[Evidence]:
    syns = [_norm(s) for s in GLOSSARY.get(req.attr, [req.attr.replace("_", " ")])]
    out = []
    for pg, text in sorted(pages.items()):
        for line in text.splitlines():
            low = _norm(line)
            hit = next((s for s in syns if s in low), None)
            if not hit:
                continue
            m = _NUM.search(line)
            if not m:        # attribute named but no number: keep for the human, never invent a value
                out.append(Evidence(source, pg, line.strip(), None, None, None, 0.5, line.strip()))
                continue
            t = _TOL.search(line, m.end())
            out.append(Evidence(source, pg, line.strip(), _f(m.group(1)), m.group(2).lower(),
                                _f(t.group(1)) if t else None, 1.0 if hit == syns[0] else 0.8, line.strip()))
    return out
