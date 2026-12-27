"""Issue #5: PDF with a text layer -> pages, paragraphs and tables, each keeping its page number."""
from __future__ import annotations
from dataclasses import dataclass, field
import pdfplumber

MIN_CHARS = 30   # shortcut: a page with fewer characters is treated as a scan; tune on real files


@dataclass
class Page:
    page: int                      # 1-based, as printed by a PDF viewer
    text: str
    tables: list[list[list[str]]] = field(default_factory=list)
    needs_ocr: bool = False        # no usable text layer -> route to SmartReader/OCR, never pass an empty string on


def read_pdf(path: str) -> list[Page]:
    out = []
    with pdfplumber.open(path) as pdf:
        for i, p in enumerate(pdf.pages, 1):
            text = (p.extract_text() or "").strip()
            tables = [[[(c or "").strip() for c in row] for row in t] for t in p.extract_tables()]
            out.append(Page(i, text, tables, needs_ocr=len(text) < MIN_CHARS))
    return out


def page_texts(pages: list[Page]) -> dict[int, str]:
    """Input for extract.structure_requirements; scanned pages are left out (they need OCR first)."""
    return {p.page: p.text for p in pages if not p.needs_ocr}
