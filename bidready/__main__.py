"""Issue #17: `python -m bidready run input.json [--md]` where input.json = {"requirements": [...], "evidence": {req_id: [...]}}."""
from __future__ import annotations
import argparse, json, sys
from .audit import to_markdown
from .pipeline import run_level1
from .schema import Evidence, Op, Requirement


def load(path: str):
    d = json.load(open(path, encoding="utf-8"))
    reqs = [Requirement(**{**r, "op": Op(r["op"])}) for r in d["requirements"]]
    ev = {k: [Evidence(**e) for e in v] for k, v in d.get("evidence", {}).items()}
    return reqs, ev


def main(argv=None):
    ap = argparse.ArgumentParser(prog="bidready")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run"); r.add_argument("input"); r.add_argument("--md", action="store_true")
    e = sub.add_parser("eval"); e.add_argument("testset")
    a = ap.parse_args(argv)
    if a.cmd == "eval":
        from .evaluate import evaluate
        sys.stdout.write(json.dumps(evaluate(a.testset), ensure_ascii=False, indent=2) + "\n")
        return
    result = run_level1(*load(a.input))
    sys.stdout.write(to_markdown(result) if a.md else json.dumps(result, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
