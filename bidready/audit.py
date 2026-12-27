"""Issue #11: per-row trace so a reviewer (or a judge) can see why a row got its label."""
from __future__ import annotations


def to_markdown(result: dict) -> str:
    lines = [f"Ruleset {result['ruleset']} | Package label: **{result['package_label']}**", "",
             "| Req | Label | Reason | Calculation | Citations | Log |", "|---|---|---|---|---|---|"]
    for r in result["rows"]:
        lines.append("| " + " | ".join([r["req_id"], r["label"], r["reason"], r["calc"],
                                          "; ".join(r["citations"]), "; ".join(r["log"])]) + " |")
    return "\n".join(lines) + "\n"
