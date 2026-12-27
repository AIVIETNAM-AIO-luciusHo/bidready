import json
from bidready.match import find_candidates
from bidready.crosscheck import cross_check
from bidready.evaluate import evaluate
from bidready.rules import check_row
from bidready.schema import Label, Op, Requirement
from bidready.__main__ import main

REQ = Requirement("R1", "operating_table", "table_width_with_rails", Op.GE, 560.0, "mm", 12)


def test_match_extracts_value_unit_tolerance_and_page():
    pages = {14: "Model SU-03.30\nTable width with rails: 550 mm ±5 mm\nWeight 120 kg", 15: "nothing here"}
    c = find_candidates(REQ, pages)
    assert len(c) == 1 and c[0].page == 14 and (c[0].value, c[0].unit, c[0].tol) == (550.0, "mm", 5.0)
    assert check_row(REQ, c[0]).label is Label.NOT_MET


def test_match_vietnamese_term_and_missing_number_not_invented():
    c = find_candidates(REQ, {3: "Chiều rộng mặt bàn: 600 mm", 4: "Chiều rộng mặt bàn theo yêu cầu khách"})
    assert c[0].value == 600.0 and c[1].value is None and c[1].confidence < 0.7
    assert check_row(REQ, c[1]).label is Label.NEEDS_CLARIFICATION


def test_crosscheck_flags_name_tax_id_mismatch_ignores_formatting():
    docs = {"dkkd": {"company_name": "Công ty TNHH Đại Phát", "tax_id": "0312-345-678"},
            "bctc": {"company_name": "CONG TY TNHH DAI PHAT", "tax_id": "0312345678"},
            "bao_lanh": {"company_name": "Cong ty TNHH Dai Phuc", "tax_id": "0312345678"}}
    f = cross_check(docs)
    assert [x["field"] for x in f] == ["company_name"] and f[0]["label"] == "Conflict"


def test_eval_metrics_and_upper_bound(capsys):
    r = evaluate("examples/testset_demo.json")
    assert r["n"] == 3 and r["accuracy"] == 1.0 and r["false_met"] == 0
    assert r["planted"] == 2 and r["upper95_if_zero_missed"] == 1.0
    main(["eval", "examples/testset_demo.json"])
    assert json.loads(capsys.readouterr().out)["n"] == 3
