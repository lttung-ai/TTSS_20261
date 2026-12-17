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
- Kiểm chứng: Đối chiếu tài liệu OpenMP chính thức, đặc tả file nén và danh sách Q08/Q09/Q11/Q13. Kiểm lại offset và byte đầu ra của ví dụ `pad`/`pack` bằng Python. Điểm cần TV1 xác nhận về giới hạn offset ở chế độ `pad` được ghi trong tài liệu.
- Tham chiếu: [Commit `d0d5ba0`](https://github.com/lttung-ai/TTSS_20261/commit/d0d5ba079ca3b305b2b66907c8626ea37db01412) · [Issue #31](https://github.com/lttung-ai/TTSS_20261/issues/31).

### 5

- Thời gian: 04/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-02 (TV2)
- Tóm tắt yêu cầu: Thực hiện bản thử nghiệm hai cách đếm tần suất byte bằng OpenMP.
- Phần đã sử dụng: Mảng đếm chung với cập nhật nguyên tử và mảng đếm riêng của từng luồng rồi cộng lại trong [histogram.cpp](bai2-huffman/src/par/histogram.cpp).
- Kiểm chứng: Build Huffman bằng GCC 14.2 và OpenMP. So sánh từng ô của hai histogram với bộ đếm tham chiếu độc lập trên 6 đầu vào, với số luồng mặc định và các mức 1, 2, 4, 8. Chạy lại với giới hạn 3 luồng để kiểm tra trường hợp OpenMP tạo ít luồng hơn yêu cầu. Đối chiếu với hàm tuần tự của dự án thuộc T2-03.
- Rà soát trước khi push: Kiểm tra cách đồng bộ và gộp bộ đếm. Build toàn bộ CLI với `-Werror`. Mỗi cách đếm khớp bộ đếm độc lập qua 660 lượt so sánh trên 22 đầu vào, kèm một ví dụ đếm tay ở mỗi lần chạy.
- Tham chiếu: [Commit `c768b41`](https://github.com/lttung-ai/TTSS_20261/commit/c768b4106ab4de3558781a405f5eb669ba629705) · [Issue #32](https://github.com/lttung-ai/TTSS_20261/issues/32).

### 6

- Thời gian: 05/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-03 (TV2)
- Tóm tắt yêu cầu: Hoàn thiện đối chiếu hai histogram OpenMP với bản tuần tự của dự án.
- Phần đã sử dụng: Cài riêng hàm đếm tuần tự để chạy Q08, rồi kiểm đồng thời bản tuần tự và hai cách đếm song song bằng CTest.
- Kiểm chứng: Build CMake với GCC 14.2, OpenMP và `-Werror`. Q08 đạt trên dữ liệu rỗng, một byte, phân phối đều và lệch với 1, 2, 4, 8 luồng; đạt khi chạy lại với `OMP_THREAD_LIMIT=3`.
- Tham chiếu: [Commit `360c795`](https://github.com/lttung-ai/TTSS_20261/commit/360c7953d9b6018cd644470d06d35d5ec871fbad) · [Issue #33](https://github.com/lttung-ai/TTSS_20261/issues/33).

### 7

- Thời gian: 05/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-04 (TV2)
- Tóm tắt yêu cầu: Tính số bit từng chunk, vị trí bit bắt đầu và kiểm lại bằng Q09.
- Phần đã sử dụng: Tính số bit mỗi chunk bằng OpenMP. Dùng một lượt cộng dồn tuần tự theo đề xuất T2-01 và kiểm tràn 64 bit trong cả `pad` lẫn `pack`.
- Kiểm chứng: Build CMake với GCC 14.2, OpenMP và `-Werror`. Q08 và Q09 đạt qua năm lần chạy và đạt thêm một lần với `OMP_THREAD_LIMIT=3`. Q09 kiểm ví dụ tính tay, file rỗng, chunk cuối ngắn và các giá trị 32/64 bit biên. CLI cũng build được với `BUILD_TESTING=OFF`.
- Tham chiếu: [Commit `4dd59fa`](https://github.com/lttung-ai/TTSS_20261/commit/4dd59fae4db0de9a13168537b502729981ae4119) · [Issue #34](https://github.com/lttung-ai/TTSS_20261/issues/34).

### P1-01

- Thời gian: 05/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: P1-01 (TV2)
- Tóm tắt yêu cầu: Chuyển mã tích vô hướng có sẵn vào kho, rà soát và push.
- Phần đã sử dụng: Chuyển các vòng lặp `Nhan_VoHuong` sang API của kho, bổ sung biến thể reduction cho CLI, giữ bộ sinh vector tất định và block mặc định 2048 phần tử. Dùng `std::size_t` và hỗ trợ file cũ có BOM.
- Kiểm chứng: Lượt build GCC 14.2 và OpenMP 4.5 trên Windows đạt 1.211 bài kiểm thử đơn vị, 64 cấu hình dữ liệu mẫu và 16 cấu hình dữ liệu sinh từ CLI. Kiểm thêm BOM, file rỗng, dữ liệu sai và block lớn hơn vector. Bản đóng băng sau đó được kiểm trên Debian ở P1-10.
- Tham chiếu: [Commit `d1180dc`](https://github.com/lttung-ai/TTSS_20261/commit/d1180dcf65bf006dc51765d8664ca2d5e6409d4c) · [Issue #1](https://github.com/lttung-ai/TTSS_20261/issues/1).

### P1-04

- Thời gian: 07/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: P1-04 (TV2)
- Tóm tắt yêu cầu: Rà soát `reduction`, `simd`, `block_simd`, kiểm block cuối và trường hợp số luồng lớn hơn số phần tử.
- Phần đã sử dụng: Chỉ tạo nhóm đa luồng khi có ít nhất hai block, thêm ca kiểm tra phần đuôi và ghi đề xuất về biến thể cộng bù `comp` để TV1 xem xét.
- Kiểm chứng: Build CMake trên Windows với GCC 14.2, OpenMP 4.5 và `-Werror`. Mỗi lượt với `OMP_THREAD_LIMIT=16` và `3` đạt 1.241/1.241 bài kiểm thử đơn vị. Cả 64 cấu hình CLI đạt `--verify` và khớp đáp án mẫu trong dung sai.
- Tham chiếu: [Commit `0bc6b2b`](https://github.com/lttung-ai/TTSS_20261/commit/0bc6b2b91fdec52405b420ba625745a99518af7f) · [Issue #4](https://github.com/lttung-ai/TTSS_20261/issues/4).

### P1-05

- Thời gian: 07/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: P1-05 (TV2)
- Tóm tắt yêu cầu: Khảo sát sơ bộ cách chọn kích thước block và lịch OpenMP.
- Phần đã sử dụng: Cho `block_simd` dùng lịch OpenMP lúc chạy, giữ mặc định CLI là `static` và đổi đồng hồ đo cho các phép đo ngắn trên Windows. Chạy script của kho và đối chiếu các CSV.
- Kiểm chứng: CMake Release với GCC 14.2, OpenMP và `-Werror`. Có 72 cấu hình và 1.080 mẫu thực đo, các tiến trình đều đạt `--verify`. Tính lại trung vị từ CSV thô để đối chiếu CSV tóm tắt. [Kết quả khảo sát](https://github.com/lttung-ai/TTSS_20261/blob/a7a0d521751db7bf27174d0c31bc5019a33d7e89/bai1-dot-product/docs/05_block_schedule_pilot.md).
- Tham chiếu: [Commit `a7a0d52`](https://github.com/lttung-ai/TTSS_20261/commit/a7a0d521751db7bf27174d0c31bc5019a33d7e89) · [Issue #5](https://github.com/lttung-ai/TTSS_20261/issues/5).

### T2-05

- Thời gian: 07/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-05 (TV2)
- Tóm tắt yêu cầu: Cài đặt mã hóa song song theo chunk, đánh giá kết quả rồi push.
- Phần đã sử dụng: Viết bộ ghi MSB trước cho `pad`, dùng offset của T2-04 để tách vùng ghi, kiểm giới hạn vùng đích và báo lỗi sau khi kết thúc vùng OpenMP.
- Kiểm chứng: Build Release bằng CMake với GCC 14.2, OpenMP và `-Werror`. Q08, Q09 và T2_05 đều đạt qua 5 lần lặp và khi giới hạn OpenMP còn 3 luồng. Test T2_05 cũng đạt dưới AddressSanitizer với Clang 19.1.7 và libomp trên Windows. Kiểm từng byte, dữ liệu rỗng, chunk cuối ngắn, mã 15 bit và offset sai.
- Tham chiếu: [Commit `1367146`](https://github.com/lttung-ai/TTSS_20261/commit/1367146644ab4e641522ae156d562719a0a9ad4f) · [Issue #35](https://github.com/lttung-ai/TTSS_20261/issues/35).

### P1-07

- Thời gian: 07/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: P1-07 (TV2)
- Tóm tắt yêu cầu: Hoàn tất TSan và ASan cho Bài 1, lưu log và cách chạy lại.
- Phần đã sử dụng: Chạy TSan + Archer trên Debian 12 với mã `a7a0d52`, rà soát log ASan trên Windows và ghi các giới hạn của phép kiểm.
- Kiểm chứng: Với mỗi lịch `static` và `dynamic,1`, từng bản TSan và ASan đạt 1.241 bài kiểm thử đơn vị và 64/64 ca CLI. [Ghi chú và log P1-07](https://github.com/lttung-ai/TTSS_20261/blob/8003208901d15567046e5c4bd03b841b8cc0a9c0/bai1-dot-product/docs/06_sanitizer_checks.md).
- Tham chiếu: [Commit `8003208`](https://github.com/lttung-ai/TTSS_20261/commit/8003208901d15567046e5c4bd03b841b8cc0a9c0) · [Issue #7](https://github.com/lttung-ai/TTSS_20261/issues/7).

### P1-10

- Thời gian: 08/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: P1-10 (TV2)
- Tóm tắt yêu cầu: Chạy lại bộ kiểm thử trên đúng phiên bản đóng băng và ghi mốc bàn giao cho TV3.
- Phần đã sử dụng: Chuẩn bị tag `bai1-v1.0`, đối chiếu SHA của commit, SHA-256 của gói mã và ghi cách dùng tag cho benchmark.
- Kiểm chứng: Release, ASan + UBSan và TSan + Archer trên Debian 12, mỗi bản chạy `static` và `dynamic,1`. Sáu lượt đều đạt 1.241/1.241 bài kiểm thử đơn vị và 64/64 cấu hình CLI mỗi lượt. [Mốc bàn giao](https://github.com/lttung-ai/TTSS_20261/blob/12b98727380dbe80751007f6b8644d79c910bf03/bai1-dot-product/docs/03_environment.md#mốc-bàn-giao-p1-10) · [Log P1-10](https://github.com/lttung-ai/TTSS_20261/blob/12b98727380dbe80751007f6b8644d79c910bf03/bai1-dot-product/results/p1_10_bai1_v1_0_checks.log).
- Tham chiếu: [Commit `12b9872`](https://github.com/lttung-ai/TTSS_20261/commit/12b98727380dbe80751007f6b8644d79c910bf03) · [Issue #10](https://github.com/lttung-ai/TTSS_20261/issues/10).

### T2-06

- Thời gian: 10/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-06 (TV2)
- Tóm tắt yêu cầu: Giải nén Huffman song song theo chunk, kiểm biên và nối với CLI.
- Phần đã sử dụng: Cài bảng tra giải mã từ mã chuẩn tắc, giải nén từng chunk theo offset bit 64-bit và nối với CLI sử dụng phần đọc header của TV1.
- Kiểm chứng: Build Release bằng GCC 14.2, OpenMP và `-Werror`. Cả bốn bài CTest đạt qua năm lần lặp và một lượt giới hạn ba luồng. Test `T2_06_decode` đạt dưới AddressSanitizer với Clang và LLVM OpenMP trên Windows. CLI giải nén song song khớp dữ liệu gốc và bản tuần tự qua 128 cấu hình `pad`, đồng thời báo lỗi đúng với ba file nén hỏng.
- Tham chiếu: [Commit cài đặt `cc7823b`](https://github.com/lttung-ai/TTSS_20261/commit/cc7823bb6d67d721f82395a6514f704334c65bfa) · [Commit kiểm thử `2f9bf18`](https://github.com/lttung-ai/TTSS_20261/commit/2f9bf18d5da974d9754daac42b5a63db915aa2cc) · [Issue #36](https://github.com/lttung-ai/TTSS_20261/issues/36).

### T2-07

- Thời gian: 10/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-07 (TV2)
- Tóm tắt yêu cầu: Thêm các tham số CLI cho bản song song và kiểm lại đường chạy đầy đủ.
- Phần đã sử dụng: Nối các bước nén song song theo định dạng `pad`, kiểm tra tham số CLI và áp dụng lịch `static` hoặc `dynamic` cho các vòng lặp theo chunk.
- Kiểm chứng: Build Release bằng GCC 14.2 và OpenMP với `-Werror`. Bốn bài CTest đạt qua năm lượt lặp và một lượt với `OMP_THREAD_LIMIT=3`. `scripts/run_tests.sh build/t207-review --big` đạt 203/203, gồm 24 lượt so từng byte của file nén tuần tự và song song, cùng lượt nén và giải nén file 600 MiB ở cả hai chế độ. Kiểm thêm offset, bảng thời gian CLI, kích thước chunk từ header khi giải nén và 9 bộ tham số sai.
- Tham chiếu: [Commit `e4bd8d3`](https://github.com/lttung-ai/TTSS_20261/commit/e4bd8d3437bd1f9122898cbf8e0dcd03bbc6dcad) · [Issue #37](https://github.com/lttung-ai/TTSS_20261/issues/37).

### T2-08

- Thời gian: 10/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-08 (TV2)
- Tóm tắt yêu cầu: Chạy sanitizer cho Huffman song song và lưu minh chứng.
- Phần đã sử dụng: Chuẩn bị máy ảo Debian, build và chạy TSan với Archer cùng ASan với UBSan và kiểm tra rò rỉ trên commit `e4bd8d3437bd1f9122898cbf8e0dcd03bbc6dcad`.
- Kiểm chứng: Đối chiếu SHA-256 của gói mã, mã thoát của từng bộ kiểm thử và log thô. Mỗi bản đạt 4/4 bài CTest và 201/201 ca CLI với cả hai lịch OpenMP, không có chẩn đoán sanitizer. Lệnh tái lập và minh chứng nằm trong [tài liệu kiểm thử](bai2-huffman/tests/README.md#t2-08--tái-lập-kiểm-thử-với-sanitizer).
- Tham chiếu: [Commit `9d9f8ae`](https://github.com/lttung-ai/TTSS_20261/commit/9d9f8ae170eabe9710d7310065d1b74bfa168d6b) · [Issue #38](https://github.com/lttung-ai/TTSS_20261/issues/38).

### T2-09

- Thời gian: 11/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-09 (TV2)
- Tóm tắt yêu cầu: Chốt tag `v0.2` và tài liệu bàn giao benchmark thử.
- Phần đã sử dụng: Đối chiếu Q01–Q12, xác minh kết quả trên commit sẽ gắn tag `v0.2` và soạn [bàn giao H05](bai2-huffman/docs/05_handoff_h05.md).
- Kiểm chứng: Chạy lại 4 bài CTest và 201 ca CLI trên bản clone sạch. Xác minh offset và thêm 40 lượt nén lặp theo số luồng và lịch OpenMP. Đối chiếu SHA trong log TSan/ASan và chạy thử kiểm tra tag của script benchmark.
- Tham chiếu: [Commit `dde7b3c`](https://github.com/lttung-ai/TTSS_20261/commit/dde7b3c17665c979c8662f8ea97c7f7e362a2ac6) · [Issue #39](https://github.com/lttung-ai/TTSS_20261/issues/39).

### T2-11

- Thời gian: 11/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-11 (TV2)
- Tóm tắt yêu cầu: Viết phần báo cáo về cài đặt song song, biên chunk, đồng bộ và bộ nhớ phụ.
- Phần đã sử dụng: Soạn [phần báo cáo cài đặt Huffman song song](bai2-huffman/deliverables/report/03_parallel.md) từ mã tại `v0.2`, đặc tả `HUFP` và các log đã có trong repo.
- Kiểm chứng: Đối chiếu thứ tự pha, phạm vi ghi theo chunk, phép gộp OpenMP và cách cấp bộ nhớ với mã nguồn. Kiểm các liên kết trong báo cáo và so số liệu với log Release, TSan và ASan của cùng commit. Chạy lại 4 bài CTest và xác nhận ví dụ `pad` bằng lệnh nén, giải nén trên checkout `v0.2`.
- Tham chiếu: [Commit `d4815a5`](https://github.com/lttung-ai/TTSS_20261/commit/d4815a550c66ce3115f1232dd8ad956964a8f742) · [Issue #41](https://github.com/lttung-ai/TTSS_20261/issues/41).

### Review T1-17

- Thời gian: 13/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: TV2 review PR #72 của TV1.
- Tóm tắt yêu cầu: Đối chiếu bảng tra của TV1 với giải mã song song, tập trung vào mã sát cuối chunk.
- Phần đã sử dụng: Bổ sung test hồi quy sát biên chunk và ghi [kết quả review tương thích](bai2-huffman/tests/README.md#t1-17--review-tương-thích-pr-72).
- Kiểm chứng: Ghép đúng bảng tra của commit `c47392e` với mã TV2. Release đạt 4/4 CTest, 11/11 ca bảng tra và 201/201 ca CLI. Test giải nén dùng cả hai lịch OpenMP và đạt khi chạy với AddressSanitizer. Đối chiếu lại đường giải nén tuần tự và điều kiện đọc ở biên chunk trong mã.
- Tham chiếu: [Commit `8f233fe`](https://github.com/lttung-ai/TTSS_20261/commit/8f233fecc71c6ca0dca99d8575bc125a0f13185d) · [PR #72](https://github.com/lttung-ai/TTSS_20261/pull/72) · [Issue #30](https://github.com/lttung-ai/TTSS_20261/issues/30).

### T2-13

- Thời gian: 13/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-13 (TV2)
- Tóm tắt yêu cầu: Chuẩn bị slide về phần cài đặt song song và kết quả đã kiểm chứng.
- Phần đã sử dụng: Soạn [slide Huffman song song](https://github.com/lttung-ai/TTSS_20261/blob/900e99013bc65a0f0727bf76c1b4761f7bc4cbd1/bai2-huffman/deliverables/slides/03_parallel_T2-13.pptx) từ báo cáo T2-11 và log bàn giao H05 của `v0.2`.
- Kiểm chứng: Đối chiếu ví dụ `pad`, bộ nhớ phụ và số ca đạt với mã và log. Rà bản render từng slide, bảng chỉnh sửa được và nguồn trong ghi chú thuyết trình. Lúc push, kiểm tra tệp PowerPoint và XML của cả 7 slide.
- Tham chiếu: [Commit `900e990`](https://github.com/lttung-ai/TTSS_20261/commit/900e99013bc65a0f0727bf76c1b4761f7bc4cbd1) · [Issue #43](https://github.com/lttung-ai/TTSS_20261/issues/43).

### T2-15

- Thời gian: 13/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-15 (TV2)
- Tóm tắt yêu cầu: Chuẩn bị hỏi đáp chéo, chạy thử ví dụ và soạn biên bản tổng duyệt.
- Phần đã sử dụng: Soạn [tài liệu hỏi đáp và biên bản tổng duyệt](bai2-huffman/deliverables/T2-15_tong_duyet.md) theo mã nguồn `bai1-v1.0` và `v0.2`. Biên bản ghi trạng thái chờ cho hai buổi hỏi đáp của nhóm.
- Kiểm chứng: Bài 1 đạt 1.241 bài kiểm thử đơn vị và 64/64 ca CLI so với dữ liệu mẫu. Bài 2 đạt 4/4 CTest và 56/56 ca CLI đối chiếu nén tuần tự, nén song song và giải nén. Kiểm lại offset, bit đệm của `BAACA` và ba đường báo lỗi đầu vào hỏng.
- Tham chiếu: [Commit `e181051`](https://github.com/lttung-ai/TTSS_20261/commit/e181051c82d453bbe3460da4dac6e4c8b498897b) · [Issue #45](https://github.com/lttung-ai/TTSS_20261/issues/45).

### T2-14

- Thời gian: 13/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-14 (TV2)
- Tóm tắt yêu cầu: Rà soát phần nhật ký AI của TV2 cho cả hai bài và tập hợp các mục đang nằm ở các nhánh khác nhau.
- Phần đã sử dụng: Đưa 5 mục Bài 1 và mục T2-13 từ các nhánh đã công bố vào bản có T2-15. Bổ sung tóm tắt yêu cầu và liên kết commit, issue, tài liệu hoặc log cho các mục TV2 đã có minh chứng.
- Kiểm chứng: Đối chiếu các mục với nhật ký trên nhánh gốc, commit và minh chứng đã ghi. Kiểm các đường dẫn Git và kiểm `git diff --check`. TV3 phụ trách review T2-14.
- Tham chiếu: [Issue #44](https://github.com/lttung-ai/TTSS_20261/issues/44).

### T2-10 — Chuẩn bị H09

- Thời gian: 14/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-10 (TV2)
- Tóm tắt yêu cầu: Kiểm trước phát hành Huffman từ mốc `v0.2` và chuẩn bị điều kiện bàn giao H09.
- Phần đã sử dụng: Soạn [dự thảo H09](https://github.com/lttung-ai/TTSS_20261/blob/9f2cfc50c947f05cdad22a3c5c102c8d3f438d64/bai2-huffman/docs/06_handoff_h09.md), đối chiếu tiêu chí Q01–Q18, kế hoạch nhóm và các điều kiện TV1 duyệt, TV3 nhận bàn giao.
- Kiểm chứng: Build sạch GCC 14.2 và OpenMP 4.5 với `-Werror` đạt 4/4 CTest và 203/203 ca CLI có file 600 MiB. Chạy thêm 15 lượt kiểm file hỏng, đọc offset thật vượt 32 bit, kiểm thử xuất CSV/JSON và xác nhận script chặn tag phát hành sai. Đối chiếu log TSan/ASan T2-08 trên cùng SHA. [Log kiểm tra](https://github.com/lttung-ai/TTSS_20261/blob/9f2cfc50c947f05cdad22a3c5c102c8d3f438d64/bai2-huffman/logs/t2_10_preflight.log).
- Tham chiếu: [Issue #40](https://github.com/lttung-ai/TTSS_20261/issues/40) · [Commit được kiểm tra](https://github.com/lttung-ai/TTSS_20261/commit/e4bd8d3437bd1f9122898cbf8e0dcd03bbc6dcad) · [Nhật ký gốc và commit 9f2cfc5](https://github.com/lttung-ai/TTSS_20261/commit/9f2cfc50c947f05cdad22a3c5c102c8d3f438d64).

### Review PR #74 — Kiểm thử và pilot của TV3

- Thời gian: 17/12/2026 (UTC+7)
- Công cụ: OpenAI Codex
- Nhiệm vụ: TV2 rà phần kiểm thử sanitizer, pilot Huffman và minh chứng Q16 của TV3 tại `4d8f68f`.
- Phần đã sử dụng: Review chỉ ra hai vấn đề ở điều kiện báo lỗi Q13 và cách truyền lỗi sanitizer ra runner.
- Kiểm chứng: Chạy 13/13 unit test, đối chiếu SHA-256 của 116 tệp và tính lại 48 nhóm từ 240 dòng pilot. Chạy lại Q16 600 MiB trên Windows Release tại `v0.2`, cấu hình `par dynamic` 8 luồng. Hash tệp và offset cuối khớp minh chứng của PR. Đối chiếu sanitizer ARM64 qua log đã công bố.
- Tham chiếu: [Review đã gửi trên GitHub](https://github.com/lttung-ai/TTSS_20261/pull/74#pullrequestreview-6376873386).

### T2-16

- Thời gian: 17/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-16 (TV2)
- Tóm tắt yêu cầu: Tối ưu Huffman theo benchmark thử của TV3, đo lại, kiểm thử rồi push.
- Phần đã sử dụng: Đọc CSV pilot, tối ưu `decode_chunk` bằng bộ đệm bit cục bộ và đo so với `v0.2` trên cùng tập file nén với hai lịch, nhiều mức luồng và kích thước chunk.
- Kiểm chứng: 200/200 lượt đo khớp SHA-256. Trung vị `t_decode` nhanh hơn 1,35–1,74 lần trong 20 cấu hình. Release đạt 4/4 CTest, 203/203 ca CLI và hai lượt Q16 600 MiB. TSan + Archer và ASan + UBSan đạt 4/4 CTest và 201/201 ca CLI mỗi bản, với 0 chẩn đoán sanitizer. [Báo cáo và minh chứng T2-16](https://github.com/lttung-ai/TTSS_20261/blob/beada83c5afb68f4bce0fc3b71b5f68dc3fab63c/bai2-huffman/docs/07_t2_16_decode_optimization.md).
- Tham chiếu: [Commit `fe6d808`](https://github.com/lttung-ai/TTSS_20261/commit/fe6d808e7f46e97a808bec204ee8e8a20bba3244) · [Issue #46](https://github.com/lttung-ai/TTSS_20261/issues/46) · [Pilot của TV3](https://github.com/lttung-ai/TTSS_20261/pull/74) · [Nhật ký gốc và commit beada83](https://github.com/lttung-ai/TTSS_20261/commit/beada83c5afb68f4bce0fc3b71b5f68dc3fab63c).

### T2-10 — Tích hợp ứng viên v1.0

- Thời gian: 17/12/2026
- Công cụ/mô hình: OpenAI Codex
- Nhiệm vụ và tóm tắt yêu cầu: T2-10 (TV2). Tích hợp bản Huffman song song và T2-16 trên `main`, kiểm đúng SHA ứng viên và soạn H09 để TV1 review.
- Phần đã sử dụng: Tích hợp mã OpenMP từ `v0.2` và bộ đệm giải mã T2-16, nối bảng tra từ PR #72, thêm các test hiện có của TV1 vào CTest và kiểm Q13 ở cả ba chế độ. Nhật ký trước đây của TV2 nằm trong [nhánh T2-16](https://github.com/lttung-ai/TTSS_20261/blob/beada83c5afb68f4bce0fc3b71b5f68dc3fab63c/AI_USAGE.md).
- Kiểm chứng: Checkout sạch của commit `5ffc4fc` đạt 7/7 CTest, 213/213 ca CLI Release có Q16 và 37/37 ca tuần tự. TSan + Archer và ASan + UBSan đều đạt 7/7 CTest, 211/211 ca CLI và 0 chẩn đoán runtime. Đối chiếu SHA-256 file nén 600 MiB với minh chứng Q16 của TV3 trên `v0.2`. Chạy thử kiểm thống kê, `env.json` và điều kiện tag của benchmark. [H09](https://github.com/lttung-ai/TTSS_20261/blob/fee1c9efc78d61fcb93ee93c0076a427df9af509/bai2-huffman/docs/06_handoff_h09.md).
- Tham chiếu: [Commit ứng viên](https://github.com/lttung-ai/TTSS_20261/commit/5ffc4fcadfbae572726493fce01d1e84f964bffe) · [Issue #40](https://github.com/lttung-ai/TTSS_20261/issues/40) · [Nhật ký gốc và commit fee1c9e](https://github.com/lttung-ai/TTSS_20261/commit/fee1c9efc78d61fcb93ee93c0076a427df9af509).

### Review PR #76 — Ứng viên và quy trình benchmark của TV3

- Thời gian: 18/12/2026 (UTC+7)
- Công cụ: OpenAI Codex
- Nhiệm vụ: TV2 đối chiếu ứng viên PR #75, pilot, khảo sát thử và điều kiện chạy benchmark chính thức của TV3 tại `19ec261`.
- Phần đã sử dụng: Gửi review yêu cầu thay đổi về xác minh nội dung log nghiệm thu, ràng buộc checkpoint với môi trường OpenMP và kiểm đầu vào trước khảo sát chính thức.
- Kiểm chứng: Đối chiếu 142 mã băm và log H09, Release, ASan, TSan với PR #75. Tính lại 60 lượt pilot và 320 lượt khảo sát thử, kiểm 190 lượt giải nén có cờ xác minh. Chạy đạt 23/23 unit test Python trên Windows với mô-đun thay thế cho khóa Linux ở các test thuần. Các số đo lấy từ hồ sơ Mac/Docker của TV3.
- Tham chiếu: [Review đã gửi trên GitHub](https://github.com/lttung-ai/TTSS_20261/pull/76#pullrequestreview-6396343975) · [PR #75](https://github.com/lttung-ai/TTSS_20261/pull/75).

### T2-12 — Phân tích hiệu năng Huffman

- Thời gian: 18/12/2026
- Công cụ/mô hình: OpenAI Codex
- Nhiệm vụ và tóm tắt yêu cầu: Viết phần phân tích tăng tốc, hiệu suất, thời gian I/O, dựng mã và giới hạn Amdahl của TV2. Rà soát trước khi đưa lên GitHub.
- Phần đã sử dụng: Tổng hợp cách đọc kết quả và tính lại các bảng từ dữ liệu pilot do TV3 đo. [Phân tích T2-12](https://github.com/lttung-ai/TTSS_20261/blob/58fb2369b9d2c043dd6e4ddc670e0f4098179f30/bai2-huffman/deliverables/report/04a_t2_12_speedup.md).
- Kiểm chứng: Đối chiếu SHA-256 của hai CSV với hồ sơ TV3, tính lại thống kê từ 60 lượt chạy, kiểm tra các vùng đo trong mã nguồn đúng SHA và ghi rõ phần chờ benchmark v1.0.
- Tham chiếu: [Issue #42](https://github.com/lttung-ai/TTSS_20261/issues/42) · [PR #76](https://github.com/lttung-ai/TTSS_20261/pull/76) · [Nhật ký gốc và commit 58fb236](https://github.com/lttung-ai/TTSS_20261/commit/58fb2369b9d2c043dd6e4ddc670e0f4098179f30).

### T2-15 — Rà soát trên ứng viên Huffman

- Thời gian: 18/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: Cập nhật câu hỏi tổng duyệt T2-15 của TV2 và đánh giá lại các ví dụ trên bản dựng Release mới.
- Phần đã sử dụng: Cập nhật câu hỏi về bộ đệm bit, cách giải thích speedup và hai ca kiểm đầu vào sai định dạng. [Tài liệu T2-15](https://github.com/lttung-ai/TTSS_20261/blob/ed45c0284e041730674c96c4125f412671a81610/bai2-huffman/deliverables/T2-15_tong_duyet.md).
- Kiểm chứng: Dựng lại `bai1-v1.0` và ứng viên Huffman `fee1c9e`. Bài 1 đạt 1.241 kiểm thử đơn vị và 64/64 ca CLI. Bài 2 đạt 7/7 CTest, 56/56 ca đối chiếu nén–giải nén và 15/15 lượt theo năm dạng Q13. Tái lập hai ca bổ sung mà `seq` chấp nhận còn `par` từ chối.
- Tham chiếu: [Issue #45](https://github.com/lttung-ai/TTSS_20261/issues/45) · [PR #75](https://github.com/lttung-ai/TTSS_20261/pull/75) · [Nhật ký gốc và commit ed45c02](https://github.com/lttung-ai/TTSS_20261/commit/ed45c0284e041730674c96c4125f412671a81610).

### T2-11 — Cập nhật báo cáo theo ứng viên Huffman

- Thời gian: 18/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-11 (TV2). Cập nhật mô tả bộ đệm bit, ranh giới chunk, đồng bộ và bộ nhớ phụ theo ứng viên ở PR #75.
- Phần đã sử dụng: [Báo cáo cài đặt song song](https://github.com/lttung-ai/TTSS_20261/blob/d18eaf30a896ba3acfee9c0204fcf0d09a73ecf8/bai2-huffman/deliverables/report/03_parallel.md), có liên kết mã theo SHA, kết quả kiểm thử ứng viên và hai ca cần TV1 rà soát từ T2-15.
- Kiểm chứng: So báo cáo với mã tại SHA đã kiểm, đối chiếu H09 và log Release/ASan/TSan, chạy lại CTest và ví dụ BAACA trên bản dựng ứng viên, kiểm đường dẫn Git và diff.
- Tham chiếu: [Issue #41](https://github.com/lttung-ai/TTSS_20261/issues/41) · [PR #75](https://github.com/lttung-ai/TTSS_20261/pull/75) · [Commit rà soát T2-15](https://github.com/lttung-ai/TTSS_20261/commit/ed45c0284e041730674c96c4125f412671a81610) · [Nhật ký gốc và commit d18eaf3](https://github.com/lttung-ai/TTSS_20261/commit/d18eaf30a896ba3acfee9c0204fcf0d09a73ecf8).

### T2-14 — Gom nhật ký cập nhật của TV2

- Thời gian: 18/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-14 (TV2). Gom các lần sử dụng AI đã xác minh sau lượt rà soát ngày 13/12.
- Phần đã sử dụng: Bổ sung kiểm tra H09 trước phát hành, tối ưu T2-16, tích hợp ứng viên T2-10, hai lượt review PR #74 và #76, phân tích T2-12, rà soát lại T2-15 và cập nhật T2-11. Các mục có liên kết tới commit, báo cáo hoặc review gốc.
- Kiểm chứng: So các mục với nhật ký nhánh gốc và review trên GitHub, kiểm đường dẫn theo SHA và rà trùng tiêu đề. Phần rà soát của TV3 chờ xác nhận ở issue T2-14.
- Tham chiếu: [Bản rà soát ngày 13/12](https://github.com/lttung-ai/TTSS_20261/commit/2639252f6478f7b9becab972ff87712abf076f43) · [Báo cáo T2-11 cập nhật](https://github.com/lttung-ai/TTSS_20261/commit/d18eaf30a896ba3acfee9c0204fcf0d09a73ecf8) · [Issue #44](https://github.com/lttung-ai/TTSS_20261/issues/44).

<!-- Sao chép khối "### N" ở trên cho mỗi lần dùng AI tiếp theo. -->

## Tuyên bố

Nhóm chịu trách nhiệm về tính đúng đắn, bản quyền, số liệu thực nghiệm và mọi nội dung đã nộp.
