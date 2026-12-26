# Kế hoạch hoàn thành engine BidReady (MVP Vòng 2, hạn 02/01/2027)

Lập 27/12/2026. Quyết định của nhóm hôm nay: (1) chờ khóa VNPT, làm trước toàn bộ phần mã bằng dữ liệu giả và `MockLLM`; (2) bậc 1 chắc chắn, bậc 2 nếu kịp; (3) tôi viết khung, anh/chị duyệt.
Nguyên tắc: AI đọc, quy tắc cố định kết luận, người duyệt. Mọi thứ trong mục 4.2 của đề xuất đều có chỗ trong mã dưới đây.

## 1. Đã xong hôm nay (có test, 15/15 qua)

| Mô-đun | Nội dung | Ứng với đề xuất |
|---|---|---|
| `bidready/schema.py` | Nhãn dòng, nhãn gói, `Requirement`, `Evidence`, `RowResult` | Bảng "hợp đồng bằng chứng" |
| `bidready/units.py` | Đổi đơn vị bằng mã | Mục 4.2 |
| `bidready/rules.py` | So số có dung sai (công thức 2–4 gộp thành một phép so khoảng), hạn hiệu lực, khớp mã model | Công thức (2)–(4), Bảng 14 |
| `bidready/labels.py` | Luật gộp nhãn gói; Phản biện một chiều | Mục 4.2 "Agent Phản biện" |
| `bidready/llm.py` | Giao diện `LLM`, `MockLLM`, `VNPTSmartBot` (chưa nối) | Chỗ duy nhất gọi mô hình |
| `bidready/extract.py` | Cấu trúc hóa yêu cầu: JSON thuần, bỏ kết quả thiếu trang, thử lại một lần | Bảng 9, vai trò 2 |
| `bidready/pipeline.py` | Bậc 1: yêu cầu + bằng chứng, ra bảng đối chiếu và nhãn gói | Mục 5.3, bậc 1 |

Chạy test: `cd engine && .venv/bin/python -m pytest -q`.

## 2. Lịch 6 ngày (27/12 – 02/01)

| Ngày | Việc | Sản phẩm kiểm được | Ai |
|---|---|---|---|
| 27/12 (CN) | Khung mã và quy tắc cố định (xong); chốt kế hoạch này | 15 test qua | Claude / anh chị duyệt |
| 28/12 | Bộ thử: chọn 3 HSMT công khai thiết bị y tế, nhập tay 60–100 tiêu chí vào `data/` (JSON); 1 hồ sơ làm tập phát triển, 2 hồ sơ làm tập thử | `data/testset_*.json` | Anh/chị và thành viên (cần người), Claude dựng định dạng và bộ nạp |
| 29/12 | Đọc PDF bằng pdfplumber: tách trang, bảng, giữ số trang; ghép bằng chứng từ catalogue (từ điển thuật ngữ Việt–Anh + bge-m3 hoặc so chuỗi) | `bidready/reader.py`, `match.py` + test trên trang 14 datasheet FAMED | Claude |
| 29/12 | Công bố Top 20 (nếu vào, nhận khóa VNPT) | khóa API | — |
| 30/12 | Nối `VNPTSmartBot` và SmartReader nếu đã có khóa; nếu chưa, giữ `MockLLM` và chạy bằng catalogue có lớp chữ | adapter chạy thật hoặc ghi rõ "chưa nối" | Claude |
| 30/12 | Nhờ người ngoài nhóm cài lỗi vào tập thử (không cho nhóm kỹ thuật biết) | `data/testset_test.json` có lỗi cài | Anh/chị |
| 31/12 | Đo bậc 1: Đạt sai, Không đạt sai, độ chính xác trích dẫn; so với một lần gọi mô hình | `reports/level1.md` | Claude |
| 01/01 | Bậc 2 nếu kịp: Điều phối chạy song song, Pháp lý, Tài chính (dữ liệu giả); hai màn hình (bảng sàng 3–5 gói, ma trận chia đôi với trang PDF) | giao diện tối thiểu (Streamlit) | Claude |
| 02/01 | Đóng băng, viết README, quay clip chạy thử, nộp | gói nộp | Cả nhóm |

Việc không kịp trước 02/01 thì đo ở giai đoạn 2, đúng như đã ghi ở mục 5.3 của đề xuất.

## 3. Tiêu chí hoàn thành bậc 1 ("xong" nghĩa là gì)

1. Với 3 hồ sơ thử, mọi dòng có nhãn, trang HSMT và trang catalogue; không dòng nào thiếu trích dẫn.
2. Quy tắc cố định: 0 lỗi so sánh trên các ca đã có test (đã có 15 ca).
3. Báo cáo ghi rõ số "Đạt" sai và "Không đạt" sai đầu cuối trên tập thử, kèm n (số biến thể lỗi cài, mục tiêu tối thiểu 30) và cận 3/n. Chỉ ghi là mục tiêu quan sát, không nêu là kết luận thống kê.
4. So với nhánh "một lần gọi mô hình" (cùng bộ thử); so sánh ba nhánh chỉ thăm dò.
5. Chạy lại được từ đầu bằng một lệnh; có nhật ký từng dòng.

## 4. Rủi ro và cách xử lý

| Rủi ro | Xử lý |
|---|---|
| Chưa có khóa VNPT đến cuối 30/12 | Giữ `MockLLM` và đọc catalogue có lớp chữ bằng pdfplumber; ghi rõ "chưa đo SmartReader" |
| SmartBot nâng cao không có đầu ra JSON | Lược đồ JSON và thử lại nằm trong mã (`extract.py`); đầu ra sai thì dòng thành "Cần làm rõ" |
| Chuẩn bị bộ thử mất nhiều thời gian hơn dự kiến | Bắt đầu 28/12; nếu chỉ kịp 1–2 hồ sơ thì báo rõ n nhỏ và cận 3/n lớn |
| Kỳ nghỉ lễ, khó tìm người cài lỗi | Nhờ một người ngoài nhóm trong 30/12; nếu không được, cài lỗi bằng kịch bản và ghi rõ là do nhóm tự cài |
| Thời gian | Bậc 2 chỉ làm khi bậc 1 xong và có báo cáo |

## 5. Việc cần anh/chị quyết hoặc làm (tôi không tự quyết)

1. Chọn 3 HSMT công khai thiết bị y tế làm bộ thử (anh/chị hoặc thành viên chọn và đưa file; tôi không tự tải về).
2. Tìm một người ngoài nhóm cài lỗi vào tập thử.
3. Khi có khóa VNPT: gửi tôi tên biến môi trường, hạn mức, tài liệu API (không dán khóa vào tệp trong repo).
4. Có làm giao diện (hai màn hình) không, hay chỉ báo cáo và clip chạy bằng dòng lệnh nếu thiếu thời gian?
5. Đặt repo git ở đâu và ai được đẩy mã (hiện thư mục `engine/` chưa có `git init`).

## 6. Chưa kiểm được

- Chưa chạy với LLM thật, chưa nối SmartReader/SmartBot nâng cao.
- Quy tắc ghép bằng chứng (chọn đoạn catalogue nào ứng với yêu cầu nào) mới có logic "ứng viên bất đồng thì chuyển cho người", chưa có bộ ghép thật.
- Chất lượng trên bản scan chưa đo.
