# Nhật ký tìm kiếm tài liệu (Chương 1, mục "Công trình liên quan và khoảng trống")

- **Ngày chạy:** 16/12/2026 (giờ UTC của từng yêu cầu: 07:22–07:27, ghi trong `search_log_2026-12-16.json`).
- **Công cụ:** `scripts/search_log.py` (chỉ dùng thư viện chuẩn Python). Chạy lại: `python3 scripts/search_log.py`.
- **Phản hồi gốc:** `raw/` (JSON của Semantic Scholar và Crossref, XML Atom của arXiv). Log màn hình: `run_2026-12-16.txt`.
- **User-Agent:** `lit-search-log/1.0 (python-urllib)`. Không gửi API key hay thông tin cá nhân nào.

## Ghi chú trung thực

1. Việc tìm tài liệu ban đầu của nhóm (khi viết Chương 1) không được ghi số liệu. Bản nhật ký này là **lần chạy lại ngày 16/12/2026** để có số liệu kiểm chứng được. Mọi con số dưới đây lấy trực tiếp từ phản hồi API hôm đó, không ước lượng.
2. Báo cáo có nhắc tới ACM Digital Library, IEEE Xplore, Scopus và Google Scholar. Nhóm có tra thủ công trên các nguồn này, nhưng chúng **không truy vấn tự động được** từ máy này (cần đăng nhập/thuê bao, hoặc không có API công khai; Google Scholar chặn truy cập tự động). Vì vậy **không có số kết quả** nào cho bốn nguồn đó.
3. "Giữ lại" = số bài thực sự được trích dẫn trong đoạn tương ứng của Chương 1. Đây không phải kết quả của một lượt sàng lọc từng bản ghi trên danh sách ngày 16/12: nhiều bài có được nhờ tra ngược (backward snowballing) từ danh mục của khảo sát `survey2026`. Để minh bạch, script đối chiếu tiêu đề của từng bài giữ lại với **toàn bộ** danh sách kết quả Semantic Scholar của mảng đó (đã tải đủ mọi trang): 11/21 bài khớp. Phép đối chiếu so 40 ký tự đầu của tiêu đề đã chuẩn hóa, nên có thể bỏ sót khi tiêu đề trên Semantic Scholar khác bản trích dẫn.
4. Ba bài giữ lại xuất bản trước 2015 (`ren2004chianti`, `dig2006apis`, `bacchelli2013review`) nằm ngoài khoảng năm của truy vấn. Đây là công trình nền, lấy bằng tra ngược, được giữ như ngoại lệ của tiêu chí năm.
5. Kết quả của các mảng có thể trùng nhau, nên không cộng dồn số liệu giữa các mảng.

## Cơ sở dữ liệu và cách đếm

| CSDL | Endpoint | Cú pháp truy vấn | Lọc năm | Trường lấy số |
|---|---|---|---|---|
| Semantic Scholar | `api.semanticscholar.org/graph/v1/paper/search/bulk` | boolean: `+` = AND, `\|` = OR, `"..."` = cụm từ; khớp tiêu đề + tóm tắt | `year=2015-2026` | `total` |
| arXiv | `export.arxiv.org/api/query` | `abs:` (tóm tắt), AND/OR, cụm từ trong ngoặc kép | `submittedDate:[201501010000 TO 202612312359]` | `opensearch:totalResults` |
| Crossref | `api.crossref.org/works?rows=0` | văn bản tự do; **không** hỗ trợ AND/OR hay cụm từ | `filter=from-pub-date:2015-01-01,until-pub-date:2026-12-31` | `message.total-results` |

- Semantic Scholar dùng endpoint `search/bulk` (thay cho `paper/search`) vì chỉ endpoint này áp dụng đúng toán tử boolean; `paper/search` coi chuỗi là văn bản tự do. API không khóa thường trả HTTP 429, nên script thử lại có giãn cách. Ở lần chạy cuối mọi yêu cầu đều trả HTTP 200.
- arXiv: script thử lại một lần nếu lỗi hoặc nếu tổng là 0/1. Lần chạy cuối cả 5 truy vấn thành công ngay lần đầu. Trong lúc thử tay, API có lúc trả về `totalResults` = 1 cho truy vấn rộng; các giá trị đó bị coi là không tin cậy và không dùng. Bộ lọc `submittedDate` có tác dụng: `abs:"program repair"` cho 568 bài khi không lọc, 562 bài với 2015–2026 và 6 bài trước 2015.
- Crossref đếm mọi bản ghi khớp **ít nhất một** từ, nên con số lên tới hàng triệu và **không** phản ánh độ liên quan. Cột Crossref chỉ để đối chiếu, không dùng để sàng lọc.

## Chuỗi truy vấn và số kết quả (trước sàng lọc)

### A1. Sửa lỗi bằng LLM/agent
- Chuỗi chuẩn: `("automated program repair" OR "program repair" OR "SWE-bench") AND ("large language model" OR LLM OR agent)`
- Semantic Scholar: `("automated program repair" | "program repair" | "SWE-bench") + ("large language model" | LLM | agent)` → **1.334**
- arXiv: `(abs:"automated program repair" OR abs:"program repair" OR abs:"SWE-bench") AND (abs:"large language model" OR abs:LLM OR abs:agent) AND submittedDate:[201501010000 TO 202612312359]` → **1.004**
- Crossref: `automated program repair program repair SWE-bench large language model LLM agent` → **2.382.461**
- Giữ lại: **6**: `swebench2024`, `yang2024sweagent`, `xia2025agentless`, `zhang2024autocoderover`, `bouzenia2025repairagent`, `xia2024chatrepair` (5/6 khớp danh sách Semantic Scholar; không khớp: `swebench2024`)

### A2. Tính đúng & overfitting của bản vá
- Chuỗi chuẩn: `("patch correctness" OR "patch overfitting" OR "plausible patch" OR "test adequacy") AND "program repair"`
- Semantic Scholar: `("patch correctness" | "patch overfitting" | "plausible patch" | "test adequacy") + "program repair"` → **120**
- arXiv: `(abs:"patch correctness" OR abs:"patch overfitting" OR abs:"plausible patch" OR abs:"test adequacy") AND abs:"program repair" AND submittedDate:[201501010000 TO 202612312359]` → **48**
- Crossref: `patch correctness patch overfitting plausible patch test adequacy program repair` → **59.647**
- Giữ lại: **4**: `smith2015cure`, `qi2015analysis`, `xiong2018identifying`, `wang2020automated` (3/4 khớp; không khớp: `qi2015analysis`)

### A3. Sinh kiểm thử tái hiện lỗi
- Chuỗi chuẩn: `("bug reproduction" OR "reproduction test" OR "fail-to-pass") AND ("large language model" OR LLM OR "test generation")`
- Semantic Scholar: `("bug reproduction" | "reproduction test" | "fail-to-pass") + ("large language model" | LLM | "test generation")` → **98**
- arXiv: `(abs:"bug reproduction" OR abs:"reproduction test" OR abs:"fail-to-pass") AND (abs:"large language model" OR abs:LLM OR abs:"test generation") AND submittedDate:[201501010000 TO 202612312359]` → **70**
- Crossref: `bug reproduction reproduction test fail-to-pass large language model LLM test generation` → **547.661**
- Giữ lại: **2**: `kang2023libro`, `mundler2024swtbench` (1/2 khớp; không khớp: `mundler2024swtbench`)

### A4. Phân tích tác động & tiến hoá API
- Chuỗi chuẩn: `("change impact analysis" OR "breaking change" OR "API evolution")`
- Semantic Scholar: `("change impact analysis" | "breaking change" | "API evolution")` → **1.012**
- arXiv: `(abs:"change impact analysis" OR abs:"breaking change" OR abs:"API evolution") AND submittedDate:[201501010000 TO 202612312359]` → **97**
- Crossref: `change impact analysis breaking change API evolution` → **6.610.551**
- Giữ lại: **3**: `ren2004chianti`, `dig2006apis`, `brito2018apidiff` (1/3 khớp; hai bài trước 2015 nằm ngoài khoảng năm)

### A5. Triển khai APR trong doanh nghiệp & code review
- Chuỗi chuẩn: `"program repair" AND ("code review" OR "merge request" OR industrial OR industry)`
- Semantic Scholar: `"program repair" + ("code review" | "merge request" | industrial | industry)` → **94**
- arXiv: `abs:"program repair" AND (abs:"code review" OR abs:"merge request" OR abs:industrial OR abs:industry) AND submittedDate:[201501010000 TO 202612312359]` → **40**
- Crossref: `program repair code review merge request industrial industry` → **7.603.315**
- Giữ lại: **6**: `marginean2019sapfix`, `bader2019getafix`, `kirbas2021bloomberg`, `noller2022trust`, `bacchelli2013review`, `sadowski2018review` (1/6 khớp; hai bài code review không nói về sửa lỗi nên truy vấn này không bắt được, `bacchelli2013review` còn nằm ngoài khoảng năm)

### Tổng hợp

| Mảng | Semantic Scholar | arXiv | Crossref* | Giữ lại |
|---|---:|---:|---:|---:|
| Sửa lỗi bằng LLM/agent | 1.334 | 1.004 | 2.382.461 | 6 |
| Tính đúng & overfitting | 120 | 48 | 59.647 | 4 |
| Sinh kiểm thử tái hiện lỗi | 98 | 70 | 547.661 | 2 |
| Phân tích tác động | 1.012 | 97 | 6.610.551 | 3 |
| Review & triển khai | 94 | 40 | 7.603.315 | 6 |
| ACM DL / IEEE Xplore / Scopus / Google Scholar | không ghi số (tra thủ công, không truy vấn tự động được) | | | |

\* Crossref không hỗ trợ boolean; không dùng để sàng lọc.

Tổng số bài giữ lại: 21 (không trùng giữa các mảng). Bảng này cũng có trong báo cáo (Bảng `tab:searchlog`, Chương 1).

## Tiêu chí nhận / loại

Các tiêu chí dưới đây suy ra từ tập bài đã được trích dẫn, không phải một quy trình sàng lọc định trước được ghi lại từng bước.

**Nhận:**
- Bài có bình duyệt (hội nghị/tạp chí) hoặc bản arXiv.
- Xuất bản 2015–2026. Ngoại lệ: công trình nền lấy qua tra ngược (3 bài trước 2015, xem ghi chú 4).
- Nội dung thuộc một trong các chủ đề: sửa lỗi tự động hoặc bằng LLM/agent; tính đúng/overfitting của bản vá; kiểm thử tái hiện lỗi; phân tích tác động thay đổi/tiến hoá API; triển khai APR trong công nghiệp hoặc code review.
- Gắn với một quyết định thiết kế cụ thể của FixAssist (cổng 1, cổng 2, tách fixer/validator, chế độ chỉ-bình-luận).

**Loại:**
- Bài giới thiệu công cụ không có đánh giá thực nghiệm.
- Bài không viết bằng tiếng Anh hoặc tiếng Việt.
- Bản trùng (cùng công trình ở nhiều phiên bản/CSDL: chỉ giữ bản chính thức).
