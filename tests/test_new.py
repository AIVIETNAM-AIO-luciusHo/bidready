import json, subprocess, sys
from reportlab.pdfgen import canvas
from bidready.reader import read_pdf, page_texts
from bidready.pii import Pseudonymizer
from bidready.audit import to_markdown
from bidready.__main__ import main


def make_pdf(path):
    c = canvas.Canvas(str(path))
    c.drawString(72, 750, "Table width with rails: 550 mm, +/-5 mm, operating table SU-03.30 catalogue page")
    c.showPage(); c.showPage()      # page 2 is blank = scan-like
    c.drawString(72, 750, "Page three text with enough characters to count as a text layer.")
    c.save()


def test_reader_keeps_page_numbers_and_flags_blank_pages(tmp_path):
    p = tmp_path / "a.pdf"; make_pdf(p)
    pages = read_pdf(str(p))
    assert [x.page for x in pages] == [1, 2, 3]
    assert "550 mm" in pages[0].text and not pages[0].needs_ocr
    assert pages[1].needs_ocr
    assert set(page_texts(pages)) == {1, 3}


def test_pii_pseudonymised_price_blanked_and_reversible():
    z = Pseudonymizer(names=["Nguyễn Văn A"])
    src = "Đại diện Nguyễn Văn A, CCCD 012345678901, ĐT 0912345678, a@b.vn, sinh 01/02/1980.\nGiá chào: 1.200.000.000 đồng"
    out = z.clean(src)
    for leak in ["Nguyễn Văn A", "012345678901", "0912345678", "a@b.vn", "01/02/1980", "1.200.000.000"]:
        assert leak not in out
    assert "[CCCD_01]" in out and "[GIÁ_ĐÃ_CHE]" in out
    assert z.clean("CCCD 012345678901").count("[CCCD_01]") == 1      # same value, same token
    assert "012345678901" in z.restore(out)


def test_cli_and_audit(capsys):
    main(["run", "examples/operating_table.json"])
    out = json.loads(capsys.readouterr().out)
    assert out["package_label"] == "Hard to Meet"
    main(["run", "examples/operating_table.json", "--md"])
    md = capsys.readouterr().out
    assert "Not Met" in md and "[545, 555]" in md and "BD p.12" in md
