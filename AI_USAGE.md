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

### T2-10 — Tích hợp ứng viên v1.0

- Thời gian: 17/12/2026
- Công cụ/mô hình: OpenAI Codex
- Nhiệm vụ và tóm tắt yêu cầu: T2-10 (TV2). Tích hợp bản Huffman song song và T2-16 trên `main`, kiểm đúng SHA ứng viên và soạn H09 để TV1 review.
- Phần đã sử dụng: Tích hợp mã OpenMP từ `v0.2` và bộ đệm giải mã T2-16, nối bảng tra từ PR #72, thêm các test hiện có của TV1 vào CTest và kiểm Q13 ở cả ba chế độ. Nhật ký trước đây của TV2 nằm trong [nhánh T2-16](https://github.com/lttung-ai/TTSS_20261/blob/beada83c5afb68f4bce0fc3b71b5f68dc3fab63c/AI_USAGE.md).
- Kiểm chứng: Checkout sạch của commit `5ffc4fc` đạt 7/7 CTest, 213/213 ca CLI Release có Q16 và 37/37 ca tuần tự. TSan + Archer và ASan + UBSan đều đạt 7/7 CTest, 211/211 ca CLI và 0 chẩn đoán runtime. Đối chiếu SHA-256 file nén 600 MiB với minh chứng Q16 của TV3 trên `v0.2`. Chạy thử kiểm thống kê, `env.json` và điều kiện tag của benchmark. [H09](bai2-huffman/docs/06_handoff_h09.md).
- Tham chiếu: [Commit ứng viên](https://github.com/lttung-ai/TTSS_20261/commit/5ffc4fcadfbae572726493fce01d1e84f964bffe) · [Issue #40](https://github.com/lttung-ai/TTSS_20261/issues/40).

### T2-10 — Hồi quy Q13

- Thời gian: 18/12/2026
- Công cụ/mô hình: OpenAI Codex
- Nhiệm vụ: Bổ sung hai ca kiểm thử hồi quy để TV1 chốt cách xử lý đầu vào sai định dạng của ứng viên Huffman.
- Phần đã sử dụng: Sinh hai mẫu từ file nén hợp lệ và dùng lại phép kiểm mã thoát cùng nội dung đầu ra của Q13 trong [runner CLI](bai2-huffman/scripts/run_tests.sh).
- Kiểm chứng: Bộ cũ đạt 211/211 ca CLI trên bản dựng Release của ứng viên `fee1c9e`. Bộ mới đạt 215 ca và báo đúng hai lỗi ở `seq`; `--seq-only` cũng báo đúng hai lỗi tương ứng. Kiểm đối chứng sáu lượt giải nén mẫu hợp lệ và xác nhận hai thay đổi byte không làm đổi header.
- Tham chiếu: [Ánh xạ Q13](bai2-huffman/tests/README.md#hồi-quy-q13-cho-t2-10) · [Issue #40](https://github.com/lttung-ai/TTSS_20261/issues/40).

<!-- Sao chép khối "### N" ở trên cho mỗi lần dùng AI tiếp theo. -->

## Tuyên bố

Nhóm chịu trách nhiệm về tính đúng đắn, bản quyền, số liệu thực nghiệm và mọi nội dung đã nộp.
