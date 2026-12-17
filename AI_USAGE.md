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

### 4

- Thời gian: 04/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-01 (TV2)
- Tóm tắt yêu cầu: Hoàn thiện ghi chú nghiên cứu OpenMP cho Huffman, tự rà soát rồi đẩy lên GitHub.
- Phần đã sử dụng: Bản ghi chú về hai cách đếm tần suất, tổng tiền tố, byte biên và kế hoạch kiểm thử trong [03_parallel_notes.md](bai2-huffman/docs/03_parallel_notes.md).
- Kiểm chứng trong phiên: Đối chiếu tài liệu OpenMP chính thức, đặc tả file nén và danh sách Q08/Q09/Q11/Q13. Kiểm lại offset và byte đầu ra của ví dụ `pad`/`pack` bằng Python. Điểm cần TV1 xác nhận về giới hạn offset ở chế độ `pad` được ghi trong tài liệu.
- Commit liên quan: `docs(bai2/omp): hoàn thiện ghi chú T2-01`.

### 5

- Thời gian: 04/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-02 (TV2)
- Tóm tắt yêu cầu: Thực hiện bản thử nghiệm hai cách đếm tần suất byte bằng OpenMP.
- Phần đã sử dụng: Mảng đếm chung với cập nhật nguyên tử và mảng đếm riêng của từng luồng rồi cộng lại trong [histogram.cpp](bai2-huffman/src/par/histogram.cpp).
- Kiểm chứng trong phiên: Build Huffman bằng GCC 14.2 và OpenMP. So sánh từng ô của hai histogram với bộ đếm tham chiếu độc lập trên 6 đầu vào, với số luồng mặc định và các mức 1, 2, 4, 8. Chạy lại với giới hạn 3 luồng để kiểm tra trường hợp OpenMP tạo ít luồng hơn yêu cầu. Đối chiếu với hàm tuần tự của dự án thuộc T2-03.
- Rà soát trước khi push: Kiểm tra cách đồng bộ và gộp bộ đếm. Build toàn bộ CLI với `-Werror`. Mỗi cách đếm khớp bộ đếm độc lập qua 660 lượt so sánh trên 22 đầu vào, kèm một ví dụ đếm tay ở mỗi lần chạy.
- Commit liên quan: `feat(bai2/omp): thử nghiệm histogram song song T2-02`.

### 6

- Thời gian: 05/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-03 (TV2)
- Tóm tắt yêu cầu: Hoàn thiện đối chiếu hai histogram OpenMP với bản tuần tự của dự án.
- Phần đã sử dụng: Cài riêng hàm đếm tuần tự để chạy Q08, rồi kiểm đồng thời bản tuần tự và hai cách đếm song song bằng CTest.
- Kiểm chứng: Build CMake với GCC 14.2, OpenMP và `-Werror`. Q08 đạt trên dữ liệu rỗng, một byte, phân phối đều và lệch với 1, 2, 4, 8 luồng; đạt khi chạy lại với `OMP_THREAD_LIMIT=3`.
- Commit liên quan: `test(bai2/omp): đối chiếu histogram tuần tự và song song T2-03`.

### 7

- Thời gian: 05/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-04 (TV2)
- Tóm tắt yêu cầu: Tính số bit từng chunk, vị trí bit bắt đầu và kiểm lại bằng Q09.
- Phần đã sử dụng: Tính số bit mỗi chunk bằng OpenMP. Dùng một lượt cộng dồn tuần tự theo đề xuất T2-01 và kiểm tràn 64 bit trong cả `pad` lẫn `pack`.
- Kiểm chứng: Build CMake với GCC 14.2, OpenMP và `-Werror`. Q08 và Q09 đạt qua năm lần chạy và đạt thêm một lần với `OMP_THREAD_LIMIT=3`. Q09 kiểm ví dụ tính tay, file rỗng, chunk cuối ngắn và các giá trị 32/64 bit biên. CLI cũng build được với `BUILD_TESTING=OFF`.
- Commit liên quan: `feat(bai2/omp): tính số bit và offset theo chunk T2-04`.

### T2-05

- Thời gian: 07/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-05 (TV2)
- Tóm tắt yêu cầu: Cài đặt mã hóa song song theo chunk, đánh giá kết quả rồi push.
- Phần đã sử dụng: Viết bộ ghi MSB trước cho `pad`, dùng offset của T2-04 để tách vùng ghi, kiểm giới hạn vùng đích và báo lỗi sau khi kết thúc vùng OpenMP.
- Kiểm chứng: Build Release bằng CMake với GCC 14.2, OpenMP và `-Werror`. Q08, Q09 và T2_05 đều đạt qua 5 lần lặp và khi giới hạn OpenMP còn 3 luồng. Test T2_05 cũng đạt dưới AddressSanitizer với Clang 19.1.7 và libomp trên Windows. Kiểm từng byte, dữ liệu rỗng, chunk cuối ngắn, mã 15 bit và offset sai.
- Issue liên quan: #35.

### T2-06

- Thời gian: 10/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-06 (TV2)
- Phần đã sử dụng: Cài bảng tra giải mã từ mã chuẩn tắc, giải nén từng chunk theo offset bit 64-bit và nối với CLI sử dụng phần đọc header của TV1.
- Kiểm chứng: Build Release bằng GCC 14.2, OpenMP và `-Werror`. Cả bốn bài CTest đạt qua năm lần lặp và một lượt giới hạn ba luồng. Test `T2_06_decode` đạt dưới AddressSanitizer với Clang và LLVM OpenMP trên Windows. CLI giải nén song song khớp dữ liệu gốc và bản tuần tự qua 128 cấu hình `pad`, đồng thời báo lỗi đúng với ba file nén hỏng.
- Issue liên quan: #36.

### T2-07

- Thời gian: 10/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-07 (TV2)
- Phần đã sử dụng: Nối các bước nén song song theo định dạng `pad`, kiểm tra tham số CLI và áp dụng lịch `static` hoặc `dynamic` cho các vòng lặp theo chunk.
- Kiểm chứng: Build Release bằng GCC 14.2 và OpenMP với `-Werror`. Bốn bài CTest đạt qua năm lượt lặp và một lượt với `OMP_THREAD_LIMIT=3`. `scripts/run_tests.sh build/t207-review --big` đạt 203/203, gồm 24 lượt so từng byte của file nén tuần tự và song song, cùng lượt nén và giải nén file 600 MiB ở cả hai chế độ. Kiểm thêm offset, bảng thời gian CLI, kích thước chunk từ header khi giải nén và 9 bộ tham số sai.
- Issue liên quan: #37.

### T2-08

- Thời gian: 10/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-08 (TV2)
- Phần đã sử dụng: Chuẩn bị máy ảo Debian, build và chạy TSan với Archer cùng ASan với UBSan và kiểm tra rò rỉ trên commit `e4bd8d3437bd1f9122898cbf8e0dcd03bbc6dcad`.
- Kiểm chứng: Đối chiếu SHA-256 của gói mã, mã thoát của từng bộ kiểm thử và log thô. Mỗi bản đạt 4/4 bài CTest và 201/201 ca CLI với cả hai lịch OpenMP, không có chẩn đoán sanitizer. Lệnh tái lập và minh chứng nằm trong [tài liệu kiểm thử](bai2-huffman/tests/README.md#t2-08--tái-lập-kiểm-thử-với-sanitizer).
- Issue liên quan: #38.

### T2-09

- Thời gian: 11/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-09 (TV2)
- Phần đã sử dụng: Đối chiếu Q01–Q12, xác minh kết quả trên commit sẽ gắn tag `v0.2` và soạn [bàn giao H05](bai2-huffman/docs/05_handoff_h05.md).
- Kiểm chứng: Chạy lại 4 bài CTest và 201 ca CLI trên bản clone sạch. Xác minh offset và thêm 40 lượt nén lặp theo số luồng và lịch OpenMP. Đối chiếu SHA trong log TSan/ASan và chạy thử kiểm tra tag của script benchmark.
- Issue liên quan: #39.

### T2-11

- Thời gian: 11/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-11 (TV2)
- Phần đã sử dụng: Soạn [phần báo cáo cài đặt Huffman song song](bai2-huffman/deliverables/report/03_parallel.md) từ mã tại `v0.2`, đặc tả `HUFP` và các log đã có trong repo.
- Kiểm chứng: Đối chiếu thứ tự pha, phạm vi ghi theo chunk, phép gộp OpenMP và cách cấp bộ nhớ với mã nguồn. Kiểm các liên kết trong báo cáo và so số liệu với log Release, TSan và ASan của cùng commit. Chạy lại 4 bài CTest và xác nhận ví dụ `pad` bằng lệnh nén, giải nén trên checkout `v0.2`.
- Issue liên quan: #41.

### Review T1-17

- Thời gian: 13/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: TV2 review PR #72 của TV1.
- Phần đã sử dụng: Bổ sung test hồi quy sát biên chunk và ghi [kết quả review tương thích](bai2-huffman/tests/README.md#t1-17--review-tương-thích-pr-72).
- Kiểm chứng: Ghép đúng bảng tra của commit `c47392e` với mã TV2. Release đạt 4/4 CTest, 11/11 ca bảng tra và 201/201 ca CLI. Test giải nén dùng cả hai lịch OpenMP và đạt khi chạy với AddressSanitizer. Đối chiếu lại đường giải nén tuần tự và điều kiện đọc ở biên chunk trong mã.
- Issue liên quan: #30.

### T2-15

- Thời gian: 13/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-15 (TV2)
- Phần đã sử dụng: Soạn [tài liệu hỏi đáp và biên bản tổng duyệt](bai2-huffman/deliverables/T2-15_tong_duyet.md) theo mã nguồn `bai1-v1.0` và `v0.2`. Biên bản ghi trạng thái chờ cho hai buổi hỏi đáp của nhóm.
- Kiểm chứng: Bài 1 đạt 1.241 bài kiểm thử đơn vị và 64/64 ca CLI so với dữ liệu mẫu. Bài 2 đạt 4/4 CTest và 56/56 ca CLI đối chiếu nén tuần tự, nén song song và giải nén. Kiểm lại offset, bit đệm của `BAACA` và ba đường báo lỗi đầu vào hỏng.
- Issue liên quan: #45.

### T2-15 — Rà soát trên ứng viên Huffman

- Thời gian: 18/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: Cập nhật câu hỏi tổng duyệt T2-15 của TV2 và đánh giá lại các ví dụ trên bản dựng Release mới.
- Phần đã sử dụng: Cập nhật câu hỏi về bộ đệm bit, cách giải thích speedup và hai ca kiểm đầu vào sai định dạng. [Tài liệu T2-15](bai2-huffman/deliverables/T2-15_tong_duyet.md).
- Kiểm chứng: Dựng lại `bai1-v1.0` và ứng viên Huffman `fee1c9e`. Bài 1 đạt 1.241 kiểm thử đơn vị và 64/64 ca CLI. Bài 2 đạt 7/7 CTest, 56/56 ca đối chiếu nén–giải nén và 15/15 lượt theo năm dạng Q13. Tái lập hai ca bổ sung mà `seq` chấp nhận còn `par` từ chối.
- Tham chiếu: [Issue #45](https://github.com/lttung-ai/TTSS_20261/issues/45) · [PR #75](https://github.com/lttung-ai/TTSS_20261/pull/75).

<!-- Sao chép khối "### N" ở trên cho mỗi lần dùng AI tiếp theo. -->

## Tuyên bố

Nhóm chịu trách nhiệm về tính đúng đắn, bản quyền, số liệu thực nghiệm và mọi nội dung đã nộp.
