# AI_USAGE — Khai báo sử dụng AI

> Quy tắc nhóm: ghi vào đây **ngay sau mỗi lần dùng AI** (không dồn cuối kỳ); mỗi người tự commit phần của mình.
> Thành viên phải hiểu và bảo vệ được mọi dòng mã. Mã do AI gợi ý phải được kiểm thử, đo đạc và rà soát
> race condition, deadlock, sai số, rò rỉ tài nguyên. Không đưa dữ liệu cá nhân, khóa truy cập, mã riêng tư
> hay đề chưa công bố lên dịch vụ AI công cộng. Không dùng AI tạo số liệu, biểu đồ, log thực nghiệm hoặc trích dẫn giả.
> Các mục có dấu `[điền]` là việc người dùng phải tự hoàn thiện sau khi rà soát — **không để nguyên khi nộp**.

## Lịch sử

### 1
- Thời gian: 28/11/2026
- Người sử dụng: [điền — TV nào]
- Công cụ/mô hình: Claude (Anthropic), giao diện claude.ai
- Mục đích: Rà soát bản kế hoạch (Progress_Tracker) so với đề; sửa lịch và bổ sung task/test/bàn giao
- Prompt hoặc tóm tắt prompt: Đưa file đề và file Progress_Tracker, yêu cầu bỏ qua bài tích vô hướng, tập trung chủ đề 11 và kiểm tra kế hoạch có phù hợp không; sau đó yêu cầu sửa file kế hoạch
- Kết quả: Danh sách vấn đề (benchmark chạy trước khi đóng băng mã, task test song song trước khi có giải nén, thiếu offset 64-bit và giới hạn độ dài mã, AI_USAGE dồn cuối kỳ, lệch tải tuần 3) và file Progress_Tracker_Huffman_Nhom_3TV_v2.xlsx
- Phần đã sử dụng: [điền — ví dụ: toàn bộ lịch mới, 3 test Q16–Q18, task T1-17/T2-16/T3-17..20]
- Chỉnh sửa của nhóm: [điền — nhóm đã đổi/bỏ gì]
- Kiểm chứng: [điền — ví dụ: cả nhóm đối chiếu từng thay đổi với đề (mục B, B.1, B.2) và với sheet Thay_doi_v2]
- Commit/issue liên quan: [điền]

### 2
- Thời gian: 28/11/2026
- Người sử dụng: [điền]
- Công cụ/mô hình: Claude (Anthropic), giao diện claude.ai
- Mục đích: Dựng khung kho GitHub: README, tài liệu mẫu (định dạng file nén, PCAM nháp), CMake, mã khung C++ (chưa có thuật toán), script sinh dữ liệu / chạy test / benchmark / vẽ biểu đồ, script tạo issue-milestone-label
- Prompt hoặc tóm tắt prompt: Yêu cầu prompt hướng dẫn tạo kho GitHub đủ các mục theo đề, sau đó yêu cầu viết luôn các tệp
- Kết quả: Toàn bộ cây thư mục và tệp khung trong kho này
- Phần đã sử dụng: [điền — liệt kê tệp giữ nguyên / tệp sửa / tệp bỏ]
- Chỉnh sửa của nhóm: [điền]
- Kiểm chứng: [điền — ví dụ: tự build bằng CMake, chạy scripts/run_tests.sh, chạy thử gen_data.py và run_bench.py trên dữ liệu mẫu; rà từng script trước khi dùng]
- Commit/issue liên quan: [điền]

### 3
- Thời gian: 29/11/2026
- Người sử dụng: [điền]
- Công cụ/mô hình: Claude (Anthropic), giao diện claude.ai (có kết nối Google Drive)
- Mục đích: Mở rộng khung kho thành 2 phần (bài 1 tích vô hướng + bài 2 Huffman): mã khung C++, test, script, tài liệu, danh sách issue bài 1
- Prompt hoặc tóm tắt prompt: Yêu cầu bộ khung kho gồm phần 1 (tích vô hướng 2 vector, tài liệu trong thư mục TTSS_20261 trên Drive) và phần 2 (chủ đề 11), phần 1 dù đã có mã vẫn phải có khung như phần 2
- Kết quả: Thư mục `bai1-dot-product/` (CMake, CLI `dotprod`, thư viện sinh vector tất định và đáp án tham chiếu, test đơn vị, gen_vectors/run_tests/run_bench/plot, docs), cập nhật README gốc, CONTRIBUTING, setup_github
- Lưu ý về dữ liệu đưa cho AI: AI đã ĐỌC tệp `test_dot_product.cpp` (mã của nhóm) từ Drive để lấy tên hàm/cách đo; không có dữ liệu cá nhân hay khóa truy cập. [nhóm xác nhận lại]
- Phần đã sử dụng: [điền]
- Chỉnh sửa của nhóm: [điền]
- Kiểm chứng: [điền — ví dụ: tự build, chạy `scripts/run_tests.sh`, đối chiếu với mã đã có; kiểm tra các biến thể với TSan/ASan]
- Commit/issue liên quan: [điền]

### T2-12 — Phân tích hiệu năng Huffman

- Thời gian: 18/12/2026
- Công cụ/mô hình: OpenAI Codex
- Nhiệm vụ và tóm tắt yêu cầu: Viết phần phân tích tăng tốc, hiệu suất, thời gian I/O, dựng mã và giới hạn Amdahl của TV2. Rà soát trước khi đưa lên GitHub.
- Phần đã sử dụng: Tổng hợp cách đọc kết quả và tính lại các bảng từ dữ liệu pilot do TV3 đo. [Phân tích T2-12](bai2-huffman/deliverables/report/04a_t2_12_speedup.md).
- Kiểm chứng: Đối chiếu SHA-256 của hai CSV với hồ sơ TV3, tính lại thống kê từ 60 lượt chạy, kiểm tra các vùng đo trong mã nguồn đúng SHA và ghi rõ phần chờ benchmark v1.0.
- Tham chiếu: [Issue #42](https://github.com/lttung-ai/TTSS_20261/issues/42) · [PR #76](https://github.com/lttung-ai/TTSS_20261/pull/76).

### T2-13

- Thời gian: 13/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-13 (TV2)
- Phần đã sử dụng: Soạn [slide Huffman song song](bai2-huffman/deliverables/slides/03_parallel_T2-13.pptx) về cách triển khai OpenMP và kết quả kiểm thử `v0.2`, dựa trên báo cáo T2-11 và log bàn giao H05.
- Kiểm chứng: Đối chiếu ví dụ `pad`, dung lượng bộ nhớ phụ và số ca đạt với mã và log. Rà bản render của từng slide, bảng có thể chỉnh sửa và nguồn trong ghi chú thuyết trình.
- Issue liên quan: #43.

<!-- Sao chép khối "### N" ở trên cho mỗi lần dùng AI tiếp theo. -->

## Tuyên bố

Nhóm chịu trách nhiệm về tính đúng đắn, bản quyền, số liệu thực nghiệm và mọi nội dung đã nộp.
