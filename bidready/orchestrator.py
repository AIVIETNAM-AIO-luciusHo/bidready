"""Issue #13: Orchestrator (plain code, not a model). Departments run in parallel on their own slice only
(least privilege); each gets one retry, then Needs Clarification; Critic runs after; cross-check adds Conflict rows.
Level 1 = one department; level 2 = several; level 3 = + Critic."""
from __future__ import annotations
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from .audit import to_markdown
from .critic import review
from .crosscheck import cross_check
from .labels import package_label
from .match import find_candidates
from .pipeline import rows_level1
from .rules import RULESET_VERSION
from .schema import Label, Requirement, RowResult


def _agent(dept: str, reqs: list[Requirement], pages: dict[int, str], critic: bool) -> list[RowResult]:
    last = None
    for _ in range(2):                      # at most one retry
        try:
            evidence = {r.req_id: find_candidates(r, pages) for r in reqs}
            rows = rows_level1(reqs, evidence)
            if critic:
                for r, row in zip(reqs, rows):
                    cands = evidence[r.req_id]
                    review(r, cands[0] if len(cands) == 1 else None, row, pages)
            for row in rows:
                row.log.append(f"agent:{dept}")
            return rows
        except Exception as e:              # shortcut: broad catch on purpose, any failure goes to a human
            last = e
    return [RowResult(r.req_id, Label.NEEDS_CLARIFICATION, f"agent {dept} failed: {last}", "", [], r.mandatory) for r in reqs]


def run(reqs: list[Requirement], pages_by_dept: dict[str, dict[int, str]],
        docs: dict[str, dict[str, str]] | None = None, critic: bool = True) -> dict:
    depts = sorted({r.department for r in reqs})
    with ThreadPoolExecutor(max_workers=max(1, len(depts))) as ex:
        futs = {d: ex.submit(_agent, d, [r for r in reqs if r.department == d], pages_by_dept.get(d, {}), critic) for d in depts}
        rows = [row for d in depts for row in futs[d].result()]
    for f in cross_check(docs or {}):
        rows.append(RowResult(f"XC_{f['field']}", Label.CONFLICT, f"{f['field']} differs across documents",
                              "", [f"{k}: {v}" for k, v in f["values"].items()], True))
    return {"ruleset": RULESET_VERSION, "package_label": package_label(rows).value,
            "rows": [{**asdict(x), "label": x.label.value} for x in rows]}


def run_markdown(*a, **k) -> str:
    return to_markdown(run(*a, **k))
