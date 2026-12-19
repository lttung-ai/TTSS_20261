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

<!-- Sao chép khối "### N" ở trên cho mỗi lần dùng AI tiếp theo. -->

### P1-01

- Thời gian: 05/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: P1-01 (TV2)
- Tóm tắt yêu cầu: Chuyển mã tích vô hướng vào repo, rà soát và đẩy lên GitHub.
- Phần đã sử dụng: Chuyển các vòng lặp trong mã cũ `Nhan_VoHuong` sang API hiện có, bổ sung biến thể reduction cho CLI và giữ block mặc định 2048 phần tử. Giữ bộ sinh vector tất định của repo, dùng `std::size_t` và đọc được file có BOM của bộ ghi cũ.
- Kiểm chứng: Build CMake trên Windows với GCC 14.2 và OpenMP 4.5. Đạt 1211 kiểm thử đơn vị, 64 cấu hình dữ liệu mẫu và 16 cấu hình dữ liệu sinh từ CLI. Kiểm thêm file cũ có BOM, file rỗng, input sai và block lớn hơn chiều dài vector. Cần xác nhận build trên Linux.
- Commit liên quan: `feat(bai1/omp): chuyển mã tích vô hướng P1-01`.

### P1-04

- Thời gian: 07/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: P1-04 (TV2)
- Tóm tắt yêu cầu: Rà soát ba biến thể OpenMP, kiểm các trường hợp biên rồi push kết quả.
- Phần đã sử dụng: Điều chỉnh `block_simd` để chỉ tạo nhóm đa luồng khi có từ hai block. Bổ sung ca kiểm tra phần đuôi và trường hợp số luồng lớn hơn số phần tử. Ghi đề xuất về biến thể tùy chọn `comp` để TV1 duyệt.
- Kiểm chứng: Build CMake trên Windows với GCC 14.2, OpenMP 4.5 và `-Werror`. Đạt 1241/1241 kiểm thử đơn vị ở mỗi lượt với `OMP_THREAD_LIMIT=16` và `3`. Cả 64 cấu hình CLI đạt `--verify` và khớp đáp án mẫu trong dung sai quy định.
- Issue liên quan: #4.

### P1-05

- Thời gian: 07/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: P1-05 (TV2)
- Phần đã sử dụng: Cho `block_simd` đọc lịch từ OpenMP, giữ mặc định CLI là `static` và đổi đồng hồ đo để xử lý các lần chạy ngắn trên Windows. Codex chạy script của repo và đối chiếu các CSV.
- Kiểm chứng: CMake Release với GCC 14.2/OpenMP và `-Werror`. CSV cuối gồm 72 cấu hình, 1080 mẫu thực đo và tất cả tiến trình đều qua `--verify`. Tính lại median từ CSV thô để đối chiếu với CSV tóm tắt.
- Issue liên quan: #5.

### P1-07

- Thời gian: 07/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: P1-07 (TV2)
- Tóm tắt yêu cầu: Hoàn tất kiểm tra ThreadSanitizer và AddressSanitizer cho Bài 1.
- Phần đã sử dụng: Chuẩn bị máy ảo Debian, chạy TSan và Archer trên bản mã `a7a0d52`, rà soát log ASan đã tạo trên Windows và ghi cách tái lập.
- Kiểm chứng: Với từng lịch `static` và `dynamic,1`, cả TSan và ASan đều đạt 1.241 kiểm thử đơn vị và 64 cấu hình CLI. TSan chạy với Clang 16.0.6 và Archer trên Debian 12. Kết quả và giới hạn của mỗi lượt được ghi trong [ghi chú P1-07](bai1-dot-product/docs/06_sanitizer_checks.md).
- Issue liên quan: #7.

### P1-10

- Thời gian: 08/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: P1-10 (TV2)
- Phần đã sử dụng: Chuẩn bị mốc `bai1-v1.0`, chạy lại bộ test Bài 1 trên commit được chọn và ghi hướng dẫn bàn giao cho TV3.
- Kiểm chứng: Đối chiếu SHA của commit và SHA-256 của gói mã. Chạy Release, ASan + UBSan, TSan + Archer trên Debian 12 với cả hai lịch OpenMP. Sáu lượt đạt 1.241/1.241 test đơn vị và 64/64 cấu hình CLI mỗi lượt. Ghi kết quả và điều kiện build trong [tài liệu môi trường Bài 1](bai1-dot-product/docs/03_environment.md#mốc-bàn-giao-p1-10).
- Issue liên quan: #10.

## Tuyên bố

Nhóm chịu trách nhiệm về tính đúng đắn, bản quyền, số liệu thực nghiệm và mọi nội dung đã nộp.
