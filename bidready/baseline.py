"""Issue #9: single-call baseline. The whole requirement list plus the catalogue text go to the model in ONE call
and it labels every row itself. Used only to compare against the fixed-rule engine on the same test set."""
from __future__ import annotations
from .llm import LLM, parse_json_strict
from .schema import Label, Requirement

SYSTEM = ("You check a bid against tender requirements. Return a JSON array only: "
          '[{"req_id": ..., "label": one of "Preliminarily Met","Not Met","Needs Clarification", "page": int}].')
_VALID = {l.value for l in Label}


def run_baseline(llm: LLM, reqs: list[Requirement], catalogue_pages: dict[int, str]) -> dict[str, dict]:
    """Returns {req_id: {"label", "page"}}. Missing or invalid answers become Needs Clarification (same rule as the engine)."""
    user = ("REQUIREMENTS:\n" + "\n".join(f"{r.req_id}: {r.attr} {r.op.value} {r.val} {r.unit} (BD p.{r.req_page})" for r in reqs)
            + "\n\nCATALOGUE:\n" + "\n\n".join(f"[page {p}]\n{t}" for p, t in sorted(catalogue_pages.items())))
    try:
        data = {d["req_id"]: d for d in parse_json_strict(llm.complete_json(SYSTEM, user))}
    except Exception:
        data = {}
    out = {}
    for r in reqs:
        d = data.get(r.req_id, {})
        lab = d.get("label") if d.get("label") in _VALID else Label.NEEDS_CLARIFICATION.value
        out[r.req_id] = {"label": lab, "page": d.get("page")}
    return out


def score(pred: dict[str, dict], expected: dict[str, str]) -> dict:
    n = len(expected)
    return {"n": n, "accuracy": sum(pred[k]["label"] == v for k, v in expected.items()) / n if n else None,
            "false_met": sum(pred[k]["label"] == Label.MET.value and v != Label.MET.value for k, v in expected.items()),
            "no_page": sum(pred[k]["page"] is None for k in expected)}
