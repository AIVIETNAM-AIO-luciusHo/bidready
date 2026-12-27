"""Issue #14: cross-department consistency by fixed rule (name, tax id, address, representative).
A mismatch is labelled Conflict; Conflict counts as Needs Clarification when merging (labels.package_label)."""
from __future__ import annotations
import re
import unicodedata
from .schema import Label

_FIELDS = ("company_name", "tax_id", "address", "representative")


def _norm(s: str, digits_only=False) -> str:
    s = unicodedata.normalize("NFD", s.lower().replace("đ", "d"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return re.sub(r"\D", "", s) if digits_only else s


def cross_check(docs: dict[str, dict[str, str]]) -> list[dict]:
    """docs: {document name: {field: value}}. Returns one finding per field that differs across documents."""
    findings = []
    for f in _FIELDS:
        vals = {d: v[f] for d, v in docs.items() if v.get(f)}
        if len(vals) < 2:
            continue
        norm = {d: _norm(v, digits_only=(f == "tax_id")) for d, v in vals.items()}
        if len(set(norm.values())) > 1:
            findings.append({"field": f, "label": Label.CONFLICT.value, "values": vals})
    return findings
