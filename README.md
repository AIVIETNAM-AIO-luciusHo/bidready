# BidReady

Trợ lý AI đối chiếu từng yêu cầu của hồ sơ mời thầu với bằng chứng của doanh nghiệp, có trích số trang.
VNPT AI Hackathon 2026, Track 1, Đề số 6 (Đấu thầu).

Nguyên tắc: **AI đọc, quy tắc cố định kết luận, con người duyệt.**

## Trạng thái

Khung engine bậc 1 (phần mã thuần, chưa nối mô hình ngôn ngữ thật). Chưa có kết quả đo; xem `docs/PLAN.md`.

| Mô-đun | Việc |
|---|---|
| `bidready/schema.py` | Nhãn dòng, nhãn gói, cấu trúc yêu cầu và bằng chứng |
| `bidready/rules.py`, `units.py` | So số có dung sai, đổi đơn vị, hạn hiệu lực, khớp mã model |
| `bidready/labels.py` | Luật gộp nhãn gói; Phản biện một chiều (chỉ hạ nhãn) |
| `bidready/llm.py`, `extract.py` | Giao diện mô hình (mock; adapter VNPT chưa nối), cấu trúc hóa yêu cầu |
| `bidready/pipeline.py` | Luồng bậc 1: yêu cầu + bằng chứng → bảng đối chiếu và nhãn gói |

## Chạy thử

```bash
pip install pdfplumber pytest reportlab streamlit
pytest -q
```

Không có khóa API hay dữ liệu thật trong repo; đặt khóa qua biến môi trường, không commit.

Chạy ví dụ bàn mổ: `python -m bidready run examples/operating_table.json --md`

Giao diện tối thiểu: `pip install streamlit && streamlit run ui/app.py`
