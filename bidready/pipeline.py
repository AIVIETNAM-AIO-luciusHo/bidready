"""Level 1: one Technical agent + fixed rules -> a cross-checking table with page citations."""
from __future__ import annotations
from dataclasses import asdict
from .labels import package_label
from .rules import RULESET_VERSION, check_row
from .schema import Evidence, Requirement


def rows_level1(reqs: list[Requirement], evidence: dict[str, list[Evidence]]) -> list:
    """evidence maps req_id -> candidate passages. Rule: if candidates disagree, the strictest wins and
    the row is marked for clarification when conclusions differ (never silently pick the best-looking one)."""
    rows = []
    for r in reqs:
        cands = evidence.get(r.req_id, [])
        results = [check_row(r, e) for e in cands] or [check_row(r, None)]
        labels = {x.label for x in results}
        if len(labels) > 1:
            row = results[0]
            row.label = type(row.label).NEEDS_CLARIFICATION
            row.reason = "candidate passages disagree: " + ", ".join(sorted(l.value for l in labels))
            row.citations = sorted({c for x in results for c in x.citations})
        else:
            row = results[0]
        rows.append(row)
    return rows


def run_level1(reqs: list[Requirement], evidence: dict[str, list[Evidence]]) -> dict:
    rows = rows_level1(reqs, evidence)
    return {"ruleset": RULESET_VERSION, "package_label": package_label(rows).value,
            "rows": [{**asdict(x), "label": x.label.value} for x in rows]}
