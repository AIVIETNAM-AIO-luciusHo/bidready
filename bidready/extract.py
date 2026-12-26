"""Step 'structure the requirements': LLM output -> validated Requirement objects.
A result without a page number is discarded (Table 9, control column)."""
from __future__ import annotations
from .llm import LLM, parse_json_strict
from .schema import Op, Requirement

SYSTEM = ("You convert tender requirements into JSON. Return a JSON array only, no prose. "
          "Each item: req_id, item, attr, op (>=,<=,==,range), val, val_hi, unit, tol, req_page, mandatory, department.")


def structure_requirements(llm: LLM, page_text: dict[int, str], retries: int = 1) -> tuple[list[Requirement], list[str]]:
    """Returns (requirements, problems). Retries at most once, then gives up to the human reviewer."""
    problems: list[str] = []
    user = "\n\n".join(f"[page {p}]\n{t}" for p, t in sorted(page_text.items()))
    for attempt in range(retries + 1):
        try:
            data = parse_json_strict(llm.complete_json(SYSTEM, user))
            break
        except Exception as e:      # malformed JSON or call failure
            problems.append(f"attempt {attempt + 1}: {e}")
    else:
        return [], problems + ["giving up: send to human reviewer"]
    out = []
    for d in data:
        try:
            if not d.get("req_page"):
                raise ValueError("missing req_page")
            out.append(Requirement(
                req_id=d["req_id"], item=d["item"], attr=d["attr"], op=Op(d["op"]),
                val=d.get("val"), unit=d["unit"], req_page=int(d["req_page"]), val_hi=d.get("val_hi"),
                tol=float(d.get("tol") or 0), mandatory=bool(d.get("mandatory", True)),
                department=d.get("department", "technical")))
        except Exception as e:
            problems.append(f"discarded {d.get('req_id')}: {e}")
    return out, problems
