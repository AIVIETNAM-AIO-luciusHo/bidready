"""Combining rule (package label) and the one-way Critic (Section 4.2)."""
from __future__ import annotations
from .schema import Label, PackageLabel, RowResult


def package_label(rows: list[RowResult], hard_spec_ids: set[str] | None = None) -> PackageLabel:
    """Not Met on a mandatory hard specification -> Hard to Meet.
    Any other mandatory row that is not Met -> Needs Additions. All mandatory Met -> Eligible."""
    hard_spec_ids = hard_spec_ids if hard_spec_ids is not None else {r.req_id for r in rows}
    mand = [r for r in rows if r.mandatory]
    if any(r.label is Label.NOT_MET and r.req_id in hard_spec_ids for r in mand):
        return PackageLabel.HARD_TO_MEET
    if all(r.label is Label.MET for r in mand) and mand:
        return PackageLabel.ELIGIBLE
    return PackageLabel.NEEDS_ADDITIONS


_ORDER = {Label.MET: 0, Label.NOT_MET: 1, Label.NEEDS_CLARIFICATION: 2, Label.CONFLICT: 2, Label.NOT_VERIFIED: 2}


def critic_apply(row: RowResult, proposed: Label, why: str) -> RowResult:
    """The Critic may only move a label to Needs Clarification / Conflict, or lower Not Met to
    Needs Clarification. It can never raise anything to Met."""
    if proposed is Label.MET:
        row.log.append(f"critic tried to raise to Met: rejected ({why})")
        return row
    if proposed in (Label.NEEDS_CLARIFICATION, Label.CONFLICT) and row.label is not proposed:
        row.log.append(f"critic: {row.label.value} -> {proposed.value} ({why})")
        row.label = proposed
    return row
