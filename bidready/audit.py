"""Issue #11: per-row trace so a reviewer (or a judge) can see why a row got its label."""
from __future__ import annotations


def to_markdown(result: dict) -> str:
    lines = [f"Ruleset {result['ruleset']} | Package label: **{result['package_label']}**", "",
             "| Req | Label | Reason | Calculation | Citations | Log |", "|---|---|---|---|---|---|"]
    for r in result["rows"]:
        lines.append("| " + " | ".join([r["req_id"], r["label"], r["reason"], r["calc"],
                                          "; ".join(r["citations"]), "; ".join(r["log"])]) + " |")
    return "\n".join(lines) + "\n"


def per_agent_stats(result: dict) -> dict[str, dict[str, int]]:
    """Issue #11: label counts per agent (from the 'agent:<dept>' log tag), to see where wrong Met rows come from."""
    out: dict[str, dict[str, int]] = {}
    for r in result["rows"]:
        agent = next((x.split(":", 1)[1] for x in r["log"] if x.startswith("agent:")), "orchestrator")
        out.setdefault(agent, {}).setdefault(r["label"], 0)
        out[agent][r["label"]] += 1
    return out
