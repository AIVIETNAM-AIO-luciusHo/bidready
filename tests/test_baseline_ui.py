from bidready.audit import per_agent_stats
from bidready.baseline import run_baseline, score
from bidready.llm import MockLLM
from bidready.orchestrator import run
from bidready.schema import Op, Requirement

REQ = [Requirement("R1", "t", "w", Op.GE, 560.0, "mm", 12), Requirement("R2", "t", "w", Op.GE, 1.0, "mm", 12)]


def test_baseline_invalid_or_missing_become_needs_clarification():
    llm = MockLLM(['[{"req_id":"R1","label":"Preliminarily Met","page":3},{"req_id":"R2","label":"Great","page":1}]'])
    out = run_baseline(llm, REQ, {3: "x"})
    assert out["R1"]["label"] == "Preliminarily Met" and out["R2"]["label"] == "Needs Clarification"
    s = score(out, {"R1": "Not Met", "R2": "Needs Clarification"})
    assert s["false_met"] == 1 and s["accuracy"] == 0.5
    assert run_baseline(MockLLM(["not json"]), REQ, {})["R1"]["label"] == "Needs Clarification"


def test_per_agent_stats():
    res = run([Requirement("T1", "t", "table_width_with_rails", Op.GE, 560.0, "mm", 1)], {"technical": {1: "Table width with rails: 550 mm"}})
    assert per_agent_stats(res) == {"technical": {"Not Met": 1}}


def test_ui_script_runs_without_files():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(__import__("pathlib").Path(__file__).resolve().parents[1] / "ui" / "app.py")).run(timeout=20)
    assert not at.exception and at.title[0].value.startswith("BidReady")
