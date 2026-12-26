import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from datetime import date
from bidready.schema import Evidence, Label, Op, PackageLabel, Requirement
from bidready.rules import check_row, check_validity, match_model_code
from bidready.labels import package_label, critic_apply
from bidready.pipeline import run_level1
from bidready.extract import structure_requirements
from bidready.llm import MockLLM


def req(op=Op.GE, val=560.0, unit="mm", **kw):
    return Requirement("R1", "operating_table", "width", op, val, unit, 12, **kw)


def ev(x, tol=None, unit="mm", conf=1.0):
    return Evidence("catalogue", 14, "t", x, unit, tol, conf)


def test_operating_table_example_is_not_met():          # 550 + 5 = 555 < 560 (Table 1, row 1)
    r = check_row(req(), ev(550, 5))
    assert r.label is Label.NOT_MET and "[545, 555]" in r.calc


def test_not_met_even_without_tolerance():                # 550 < 560, Delta = 0
    assert check_row(req(), ev(550)).label is Label.NOT_MET


def test_met_minimum():
    assert check_row(req(), ev(600, 5)).label is Label.MET


def test_straddling_threshold_needs_clarification():
    assert check_row(req(), ev(558, 5)).label is Label.NEEDS_CLARIFICATION


def test_maximum_requirement_reversed():                 # Eq. (3)
    m = req(Op.LE, 10.0, "kg")
    assert check_row(m, ev(12, 0.5, "kg")).label is Label.NOT_MET
    assert check_row(m, ev(9, 0.5, "kg")).label is Label.MET
    assert check_row(m, ev(10.2, 0.5, "kg")).label is Label.NEEDS_CLARIFICATION


def test_bd_tolerance_and_range():                       # Eq. (4)
    r = req(Op.EQ, 100.0, "mm", tol=5)
    assert check_row(r, ev(101, 2)).label is Label.MET
    assert check_row(r, ev(120, 2)).label is Label.NOT_MET
    rg = Requirement("R2", "x", "a", Op.RANGE, 40.0, "°", 3, val_hi=80.0)
    assert check_row(rg, ev(60, 5, "°")).label is Label.MET
    assert check_row(rg, ev(90, 5, "°")).label is Label.NOT_MET


def test_unit_conversion_by_code():
    assert check_row(req(), ev(60, 0.5, "cm")).label is Label.MET     # 600 mm


def test_missing_or_bad_evidence_never_guessed():
    assert check_row(req(), None).label is Label.NEEDS_CLARIFICATION
    assert check_row(req(), Evidence("bid", 1, "t")).label is Label.NEEDS_CLARIFICATION
    assert check_row(req(), ev(550, 5, "furlong")).label is Label.NEEDS_CLARIFICATION
    assert check_row(req(), ev(600, 5, conf=0.3)).label is Label.NEEDS_CLARIFICATION


def test_validity_on_closing_date():
    assert check_validity(date(2025, 1, 1), date(2027, 1, 1), date(2026, 12, 30)) is Label.MET
    assert check_validity(date(2025, 1, 1), date(2026, 12, 1), date(2026, 12, 30)) is Label.NOT_MET
    assert check_validity(None, None, date(2026, 12, 30)) is Label.NOT_VERIFIED


def test_model_code_match():
    assert match_model_code("SU-03.30", "su 03 30") is Label.MET
    assert match_model_code("SU-03.30", "SU-03.31") is Label.CONFLICT


def test_package_labels():
    from bidready.schema import RowResult
    rows = [RowResult("a", Label.MET, ""), RowResult("b", Label.MET, "")]
    assert package_label(rows) is PackageLabel.ELIGIBLE
    rows[1].label = Label.NEEDS_CLARIFICATION
    assert package_label(rows) is PackageLabel.NEEDS_ADDITIONS
    rows[1].label = Label.NOT_MET
    assert package_label(rows) is PackageLabel.HARD_TO_MEET
    rows[1].label = Label.NOT_VERIFIED
    assert package_label(rows) is PackageLabel.NEEDS_ADDITIONS


def test_critic_is_one_way():
    from bidready.schema import RowResult
    r = RowResult("a", Label.NEEDS_CLARIFICATION, "")
    assert critic_apply(r, Label.MET, "x").label is Label.NEEDS_CLARIFICATION       # cannot raise
    r2 = RowResult("b", Label.MET, "")
    assert critic_apply(r2, Label.NEEDS_CLARIFICATION, "near threshold").label is Label.NEEDS_CLARIFICATION
    r3 = RowResult("c", Label.NOT_MET, "")
    assert critic_apply(r3, Label.NEEDS_CLARIFICATION, "wrong row cited").label is Label.NEEDS_CLARIFICATION


def test_pipeline_level1_operating_table():
    out = run_level1([req()], {"R1": [ev(550, 5)]})
    assert out["package_label"] == "Hard to Meet" and out["rows"][0]["label"] == "Not Met"
    assert "BD p.12" in out["rows"][0]["citations"]


def test_pipeline_disagreeing_candidates_go_to_human():   # catalogue lists 550 mm with rails AND 500 mm without
    out = run_level1([req()], {"R1": [ev(550, 5), ev(600, 5)]})
    assert out["rows"][0]["label"] == "Needs Clarification"


def test_structure_requirements_validates_and_retries():
    good = '[{"req_id":"T1","item":"t","attr":"w","op":">=","val":560,"unit":"mm","req_page":12}]'
    llm = MockLLM(["not json", good])
    reqs, problems = structure_requirements(llm, {12: "width >= 560 mm"})
    assert len(reqs) == 1 and len(llm.calls) == 2 and problems
    nopage = '[{"req_id":"T2","item":"t","attr":"w","op":">=","val":1,"unit":"mm"}]'
    reqs, problems = structure_requirements(MockLLM([nopage]), {1: "x"})
    assert reqs == [] and "discarded" in problems[0]
    reqs, problems = structure_requirements(MockLLM(["bad", "bad"]), {1: "x"})
    assert reqs == [] and "human reviewer" in problems[-1]
