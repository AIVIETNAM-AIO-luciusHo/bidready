"""Issue #10: measure the fixed rules on a labelled test set.
Test-set JSON: {"cases":[{"id","req":{...Requirement fields...},"evidence":{...}|null,"expected":"Not Met","planted":true}]}
Reports false Met (the costly error), false Not Met, accuracy, and the 95% upper bound ~3/n when no false Met is seen
on n planted errors. That bound is a target to observe, not a statistical conclusion about real tenders."""
from __future__ import annotations
import json
from .rules import check_row
from .schema import Evidence, Label, Op, Requirement


def evaluate(path: str) -> dict:
    cases = json.load(open(path, encoding="utf-8"))["cases"]
    n = ok = false_met = false_not_met = 0
    planted = planted_missed = 0
    errors = []
    for c in cases:
        r = c["req"]; req = Requirement(**{**r, "op": Op(r["op"])})
        ev = Evidence(**c["evidence"]) if c.get("evidence") else None
        got, exp = check_row(req, ev).label.value, c["expected"]
        n += 1; ok += got == exp
        fm = got == Label.MET.value and exp != Label.MET.value
        fn = got == Label.NOT_MET.value and exp != Label.NOT_MET.value
        false_met += fm; false_not_met += fn
        if c.get("planted"):
            planted += 1; planted_missed += fm
        if got != exp:
            errors.append({"id": c.get("id"), "expected": exp, "got": got})
    return {"n": n, "accuracy": ok / n if n else None, "false_met": false_met, "false_not_met": false_not_met,
            "planted": planted, "planted_missed": planted_missed,
            "upper95_if_zero_missed": min(1.0, 3 / planted) if planted and not planted_missed else None,
            "errors": errors}
