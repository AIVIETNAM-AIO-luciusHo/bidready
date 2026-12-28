"""Issue #15: rule-based Critic. One-way: it can only send a row to Needs Clarification (labels.critic_apply enforces it).
Checks: (1) 'Met' too close to the threshold, (2) the quoted evidence is not on the cited page,
(3) 'Not Met' whose cited page does not contain the matched value. No model call."""
from __future__ import annotations
from .labels import critic_apply
from .schema import Evidence, Label, Op, Requirement, RowResult


def _near(req: Requirement, ev: Evidence, rel: float) -> bool:
    if ev.value is None or req.val is None or req.unit != ev.unit:   # shortcut: only same-unit rows; others skip (rules already converted)
        return False
    edge = req.val_hi if (req.op is Op.LE) else req.val
    return abs(ev.value - edge) <= rel * abs(edge)


def review(req: Requirement, ev: Evidence | None, row: RowResult, pages: dict[int, str], rel: float = 0.02) -> RowResult:
    if ev is None or row.label is Label.NEEDS_CLARIFICATION:
        return row
    page_text = " ".join(pages.get(ev.page, "").split())
    quote = " ".join((ev.quote or "").split())
    if quote and quote not in page_text:
        return critic_apply(row, Label.NEEDS_CLARIFICATION, f"quote not found on cited page {ev.page}")
    if row.label is Label.MET and _near(req, ev, rel):
        return critic_apply(row, Label.NEEDS_CLARIFICATION, f"within {rel:.0%} of the threshold")
    if row.label is Label.NOT_MET and ev.value is not None and f"{ev.value:g}" not in page_text.replace(",", "."):
        return critic_apply(row, Label.NEEDS_CLARIFICATION, "cited page does not contain the matched value")
    return row
