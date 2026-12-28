"""Issue #16 (minimal): screen 1 = package label, screen 2 = row table with page citations, reviewer decision.
Run: streamlit run ui/app.py"""
import json
import streamlit as st
from bidready.audit import per_agent_stats
from bidready.orchestrator import run
from bidready.reader import page_texts, read_pdf
from bidready.schema import Op, Requirement

COLORS = {"Preliminarily Met": "🟢", "Not Met": "🔴", "Needs Clarification": "🟡", "Conflict": "🟠", "Could Not Be Verified": "⚪"}
LABEL_VI = {"Preliminarily Met": "Đạt sơ bộ", "Not Met": "Không đạt", "Needs Clarification": "Cần làm rõ", "Conflict": "Mâu thuẫn",
            "Could Not Be Verified": "Chưa kiểm được"}
PKG_VI = {"Preliminarily Eligible": "Đủ điều kiện sơ bộ", "Needs Additions": "Cần bổ sung", "Hard to Meet": "Khó đáp ứng"}

st.title("BidReady: đối chiếu hồ sơ thầu")
reqs_file = st.file_uploader("Yêu cầu (JSON)", type="json")
pdf_file = st.file_uploader("Catalogue (PDF có lớp chữ)", type="pdf")
if reqs_file and pdf_file:
    reqs = [Requirement(**{**r, "op": Op(r["op"])}) for r in json.load(reqs_file)["requirements"]]
    with open("/tmp/bidready_upload.pdf", "wb") as f:      # shortcut: fixed temp path, single user, local only
        f.write(pdf_file.read())
    pages = read_pdf("/tmp/bidready_upload.pdf")
    texts = page_texts(pages)
    if len(texts) < len(pages):
        st.warning(f"{len(pages) - len(texts)} trang không có lớp chữ (cần OCR), chưa được đọc.")
    res = run(reqs, {d: texts for d in {r.department for r in reqs}})
    st.header(f"Nhãn gói: {PKG_VI[res['package_label']]}")
    st.caption("Kết luận sơ bộ, người duyệt quyết định.")
    for r in res["rows"]:
        with st.expander(f"{COLORS[r['label']]} {r['req_id']}: {LABEL_VI[r['label']]}"):
            st.write(r["reason"]); st.code(r["calc"] or "-"); st.write("Trích dẫn: " + "; ".join(r["citations"]))
            st.radio("Quyết định của người duyệt", ["Giữ nhãn", "Chấp nhận", "Sửa thủ công"], key=r["req_id"], horizontal=True)
    st.json(per_agent_stats(res))
