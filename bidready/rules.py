"""Fixed, versioned rules (Equations (2)-(4) of the proposal). Pure functions, no model calls.

Offered value X +/- Delta is an interval; the requirement is an acceptable interval.
  Met             if the offered interval lies entirely inside the acceptable one
  Not Met         if the two intervals are disjoint
  Needs Clarification otherwise
Minimum requirement  X >= T  : acceptable [T - delta, +inf)
Maximum requirement  X <= T  : acceptable (-inf, T + delta]
Range [T1, T2]               : acceptable [T1 - delta, T2 + delta]
"""
from __future__ import annotations
import math
from datetime import date
from .schema import Evidence, Label, Op, Requirement, RowResult
from .units import convert

RULESET_VERSION = "2026-12-27"   # rules are configuration with an effective date


def _interval(req: Requirement) -> tuple[float, float]:
    d = req.tol
    if req.op is Op.GE:
        return req.val - d, math.inf
    if req.op is Op.LE:
        return -math.inf, req.val + d
    if req.op is Op.EQ:
        return req.val - d, req.val + d
    return req.val - d, req.val_hi + d


def compare_number(req: Requirement, ev: Evidence) -> tuple[Label, str, str]:
    """Return (label, reason, calc). A missing value or unit goes to Needs Clarification, never a guess."""
    if ev.value is None or not ev.unit:
        return Label.NEEDS_CLARIFICATION, "evidence has no numeric value or unit", ""
    try:
        x = convert(ev.value, ev.unit, req.unit)
        delta = convert(ev.tol, ev.unit, req.unit) if ev.tol else 0.0
    except (KeyError, ValueError) as e:
        return Label.NEEDS_CLARIFICATION, f"unit problem: {e}", ""
    lo, hi = _interval(req)
    a, b = x - delta, x + delta
    calc = f"offered [{a:g}, {b:g}] {req.unit} vs acceptable [{lo:g}, {hi:g}] {req.unit}"
    if lo <= a and b <= hi:
        return Label.MET, "offered interval inside the acceptable interval", calc
    if b < lo or a > hi:
        return Label.NOT_MET, "offered interval outside the acceptable interval", calc
    return Label.NEEDS_CLARIFICATION, "offered interval straddles the threshold", calc


def check_row(req: Requirement, ev: Evidence | None, low_conf: float = 0.7) -> RowResult:
    cites = [f"BD p.{req.req_page}"] + ([f"{ev.source} p.{ev.page}"] if ev else [])
    if ev is None:
        return RowResult(req.req_id, Label.NEEDS_CLARIFICATION, "no evidence found", "", cites, req.mandatory)
    if ev.confidence < low_conf:
        return RowResult(req.req_id, Label.NEEDS_CLARIFICATION, "low confidence evidence", "", cites, req.mandatory)
    label, reason, calc = compare_number(req, ev)
    return RowResult(req.req_id, label, reason, calc, cites, req.mandatory)


def check_validity(valid_from: date | None, valid_to: date | None, closing: date) -> Label:
    """Papers must be valid on the bid-closing date (Table 14)."""
    if valid_to is None:
        return Label.NOT_VERIFIED
    if valid_to < closing or (valid_from and valid_from > closing):
        return Label.NOT_MET
    return Label.MET


def match_model_code(required: str, offered: str) -> Label:
    norm = lambda s: "".join(ch for ch in s.upper() if ch.isalnum())
    return Label.MET if norm(required) == norm(offered) else Label.CONFLICT
