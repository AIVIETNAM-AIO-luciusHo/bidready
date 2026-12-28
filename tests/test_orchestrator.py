from bidready.critic import review
from bidready.orchestrator import run
from bidready.rules import check_row
from bidready.schema import Evidence, Label, Op, Requirement


def R(i, dept="technical", val=560.0, attr="table_width_with_rails"):
    return Requirement(i, "t", attr, Op.GE, val, "mm", 12, department=dept)


PAGES = {14: "Table width with rails: 550 mm ±5 mm"}


def test_parallel_departments_least_privilege_and_package_label():
    out = run([R("T1"), R("L1", "legal", attr="weight", val=1)], {"technical": PAGES, "legal": {}})
    by = {r["req_id"]: r for r in out["rows"]}
    assert by["T1"]["label"] == "Not Met" and "agent:technical" in by["T1"]["log"]
    assert by["L1"]["label"] == "Needs Clarification"      # legal agent cannot see the technical pages
    assert out["package_label"] == "Hard to Meet"


def test_crosscheck_conflict_blocks_eligible():
    pages = {1: "Table width with rails: 700 mm"}
    clean = run([R("T1")], {"technical": pages}, {"a": {"tax_id": "1"}, "b": {"tax_id": "1"}})
    assert clean["package_label"] == "Preliminarily Eligible"
    bad = run([R("T1")], {"technical": pages}, {"a": {"tax_id": "1"}, "b": {"tax_id": "2"}})
    assert bad["package_label"] == "Needs Additions" and bad["rows"][-1]["label"] == "Conflict"


def test_critic_downgrades_near_threshold_but_never_raises():
    req = R("T1"); ev = Evidence("c", 14, "t", 565, "mm", 0, 1.0, "")
    row = review(req, ev, check_row(req, ev), {14: "width 565 mm"})
    assert row.label is Label.NEEDS_CLARIFICATION and any("critic" in x for x in row.log)
    bad = Evidence("c", 14, "t", 550, "mm", 0, 1.0, "")
    row2 = review(req, bad, check_row(req, bad), {14: "completely different page"})   # Not Met, value not on page
    assert row2.label is Label.NEEDS_CLARIFICATION


def test_critic_rejects_quote_not_on_page():
    req = R("T1"); ev = Evidence("c", 14, "t", 700, "mm", 0, 1.0, "width 700 mm")
    row = review(req, ev, check_row(req, ev), {14: "width 600 mm"})
    assert row.label is Label.NEEDS_CLARIFICATION


def test_agent_failure_goes_to_human(monkeypatch):
    import bidready.orchestrator as o
    monkeypatch.setattr(o, "find_candidates", lambda *a, **k: 1 / 0)
    out = run([R("T1")], {"technical": PAGES})
    assert out["rows"][0]["label"] == "Needs Clarification" and "failed" in out["rows"][0]["reason"]
