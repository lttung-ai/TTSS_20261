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

### 4 — TV3: lập kế hoạch 4 ngày
- Thời gian: 15/12/2026
- Người sử dụng: Trần Thanh Tùng (TV3), GitHub `TrTung208`
- Công cụ: OpenAI Codex, ứng dụng Codex desktop
- Mục đích: Đọc kho GitHub, phân công và tài liệu bàn giao để lập kế hoạch 4 ngày cho TV3.
- Prompt/tóm tắt: "Đọc các tài liệu trong https://github.com/lttung-ai/TTSS_20261 và tạo kế hoạch trong 4 ngày để hoàn thành nhiệm vụ của thành viên thứ 3."
- Phần sử dụng: Lịch chuẩn bị dữ liệu, kiểm thử, benchmark, biểu đồ và hồ sơ báo cáo; phát hiện `main` chưa chứa các bản bàn giao, cần dùng tag/commit.
- Kiểm chứng: Đối chiếu `scripts/issues.csv`, README, bảng Progress_Tracker, tag `bai1-v1.0`, `v0.2` và tài liệu H09. Kế hoạch phụ thuộc TV1/TV2 phát hành `v1.0`.
- Chỉnh sửa của người dùng: Chỉ thực hiện ngày 1; ngày 2 làm trong phiên sau.
- Truy vết: Nhánh công việc TV3 và hồ sơ `docs/tv3/day1/`.

### 5 — TV3: thực hiện ngày 1
- Thời gian: 15–16/12/2026 (phiên bắt đầu tối 15/12, hoàn thiện hồ sơ sau 00:00; manifest/log ghi giờ +07:00)
- Người sử dụng: Trần Thanh Tùng (TV3), GitHub `TrTung208`
- Công cụ: OpenAI Codex; Git, Docker, GCC/OpenMP, Python và thư viện theo `docs/tv3/day1/evidence/machine.json`.
- Prompt/tóm tắt: "PLEASE IMPLEMENT THIS PLAN: Kế hoạch 4 ngày hoàn thành phần việc TV3"; sau đó "chỉ thực hiện công việc ngày 1 theo kế hoạch thôi nhé, ngày mai ta sẽ thực hiện ngày 2 sau". Người dùng cung cấp tài khoản GitHub và email để cấu hình tác giả commit.
- Phần sử dụng: Dockerfile và lệnh điều phối ngày 1; kiểm tra telemetry/thống kê; sinh dữ liệu bằng script gốc của nhóm; manifest; hồ sơ môi trường, audit, trạng thái và bàn giao.
- Chỉnh sửa/giới hạn: Chỉ chạy kiểm thử bài 1 và Huffman seq, không benchmark/par/sanitizer/Q16. Không sửa thuật toán TV1/TV2 hoặc tự phát hành `v1.0`. Khôi phục affinity tiến trình con sau khi import thư viện số.
- Kiểm chứng tự động: Build trên các clone sạch của đúng tag; chạy bộ kiểm thử gốc; đối chiếu math.fsum, SHA-256 round-trip và telemetry; unit test thống kê. Log và mã băm thực được lưu trong `docs/tv3/day1/evidence/`.
- Nguồn dữ liệu ngoài: Project Gutenberg eBook 11, URL/giấy phép/ngày tải/SHA-256 trong `evidence/public_source.json`. Không dùng AI tạo số liệu hoặc log.
- Kiểm chứng bởi con người: Chưa có review PASS từ TV1/TV2; TV3 cần đọc, hiểu và giải thích được các thay đổi trước khi nghiệm thu.
- Truy vết: Nhánh `codex/tv3-day1`; các commit liên quan xem phần TV3 trong CONTRIBUTIONS.md.

### 6 — TV3: xác thực và công bố nhánh ngày 1
- Thời gian: 16/12/2026
- Người sử dụng: Trần Thanh Tùng (TV3), GitHub `TrTung208`
- Công cụ: OpenAI Codex, GitHub CLI ARM64 2.107.0 và Git.
- Prompt/tóm tắt: Hướng dẫn cấp quyền ghi GitHub; khắc phục lỗi cài GitHub CLI qua Homebrew; sau khi người dùng đăng nhập thành công, đẩy nhánh ngày 1 và tạo PR nháp.
- Phần sử dụng: Kiểm tra quyền tài khoản/kết nối; tải binary GitHub CLI ARM64 chính thức, đối chiếu SHA-256; dùng đăng nhập do người dùng thực hiện; dựng lại hai commit chưa công bố với GitHub noreply để xử lý GH007 và giữ chế độ riêng tư email.
- Kiểm chứng: Tài khoản CLI trả `TrTung208`, ID 199340318; phiên bản binary chạy được trên ARM64; tác giả commit giữ tên TV3 và email noreply gắn cùng tài khoản. Trạng thái push/PR được ghi trong `docs/tv3/day1/PUBLISH.md` sau khi xác minh.
- Kết quả công bố: Đã push nhánh và tạo https://github.com/lttung-ai/TTSS_20261/pull/73 ; xác minh PR mở, là draft và từ `codex/tv3-day1` vào `main`, tác giả `TrTung208`.
- Giới hạn: Chỉ công bố phần ngày 1; không thực hiện công việc ngày 2, không merge main, không thay đổi tag hoặc tắt bảo vệ email. Nhánh sao lưu lịch sử trước khi đổi email chỉ giữ cục bộ.

### 7 — TV3: thực hiện ngày 2
- Thời gian: 16/12/2026; các log/CSV ghi giờ +07:00.
- Người sử dụng: Trần Thanh Tùng, TV3, GitHub `TrTung208`.
- Công cụ: OpenAI Codex, Docker ngày 1, GCC 12/libgomp, Clang 16/LLVM OpenMP/Archer, Python và thư viện theo hồ sơ máy.
- Prompt/tóm tắt: "tiếp tục thực hiện các công việc ngày 2 theo kế hoạch". Khi được hỏi về máy cố định, người dùng chọn "Dùng máy Mac/Docker hiện tại".
- Phần sử dụng: Lệnh ngày 2 điều phối kiểm thử par, SHA/offset 64-bit file 600 MiB, tất định/file hỏng; đối chiếu log TV2 và chạy sanitizer riêng; pilot/benchmark bài 1 theo tag; validator thống kê độc lập, biểu đồ từ CSV thật và hồ sơ bàn giao.
- Chỉnh sửa của tác nhân: Giữ nguyên các clone/tag thuật toán, kiểm cả ma trận sau khi chia đợt theo kích thước; sửa nhãn KB/MB/GB thành KiB/MiB/GiB trong script vẽ khi chia theo lũy thừa 2. Không tự phát hành Huffman v1.0 hoặc tự xác nhận review của thành viên khác.
- Kiểm chứng: Chạy CTest/CLI và các lượt bổ sung trên v0.2; TSan+Archer/ASan+UBSan; đối chiếu source SHA/log gốc; kiểm thống kê từ các lần đo thật, đơn vị, số mẫu và SHA-256. CSV, JSON, log và ảnh trong các thư mục results/day2 và docs/tv3/day2; fixture unit test chỉ ở thư mục tạm, không đưa vào results.
- Giới hạn: Số liệu trên Mac/Docker và lõi hỗn hợp; speedup Huffman seq/par có khác biệt decoder. Bản chính thức Huffman vẫn phải nhận từ TV1/TV2, không dùng v0.2 để gắn nhãn số liệu v1.0. Phần đọc hiểu và nghiệm thu của TV3/TV1/TV2 còn cần review thật.
- Kiểm độ ổn định: Giữ nguyên 240 mẫu bài 1; sau khi thấy IQR/median cao ở hai cỡ nhỏ, đo thêm riêng seq và cấu hình nhanh nhất bằng 15 tiến trình/cấu hình (60 mẫu). Ghi rõ đây là chẩn đoán sau đo; không thay mẫu ban đầu.
- Truy vết: Nhánh `codex/tv3-day2`, tiếp nối PR #73 của ngày 1; đã công bố [PR nháp #74](https://github.com/lttung-ai/TTSS_20261/pull/74) với base `codex/tv3-day1`; không merge hoặc gửi tin nhắn cho thành viên khác.

### 8 — TV3: công việc ngày 3 theo tiến độ GitHub mới
- Thời gian: 17/12/2026; log ghi +07:00.
- Người sử dụng: Trần Thanh Tùng (TV3), GitHub TrTung208.
- Công cụ: OpenAI Codex, Git/GitHub API/CLI, Docker Debian12 aarch64/GCC12/OpenMP, Python/Matplotlib theo hồ sơ máy.
- Prompt/tóm tắt: "tiếp tục thực hiện các công việc ngày thứ 3 theo kế hoạch (công việc phải cập nhật tiến độ mới nhất dựa vào link github mà tôi đã cung cấp)".
- Phần sử dụng: Đối chiếu tag/PR/review/H09 mới; kiểm ứng viên PR75; pipeline lưu checkpoint, kiểm nguồn/SHA và gate chính thức; pilot ứng viên, chạy thử khảo sát v0.2; biểu đồ từ CSV thật, thống kê độc lập và bản thảo thực nghiệm hai bài.
- Chỉnh sửa/giới hạn: Không tự tạo v1.0, merge PR hoặc xác nhận review. Không dùng 60 mẫu pilot ứng viên/320 mẫu khảo sát thử thay số liệu chính thức; giữ 240+60 mẫu bài 1 ngày 2. Không sửa thuật toán hoặc thêm cấu hình CLI chưa hỗ trợ. Không nhận log TV2 là log tự chạy của TV3.
- Kiểm chứng: CTest7/7 và CLI211/211 trên head ứng viên; so code/tests/scripts/CMake với SHA TV2 đã kiểm; lưu log upstream nguyên byte; SHA từng lần giải nén, CSV/env/ma trận/thống kê/checksum; unit test các điều kiện từ chối release sai/thiếu bằng chứng. Không chạy lại sanitizer/Q16 ngày 3.
- Đọc hiểu/review con người: TV3 cần tự đọc và giải thích mã; TV1/TV2 review thật còn chờ. T3-10/T3-11/T3-13 chưa hoàn tất vì thiếu v1.0/hồ sơ cuối.
- Truy vết: nhánh codex/tv3-day3, hồ sơ docs/tv3/day3 và bản thảo deliverables/report/04_results.md của hai bài; đã công bố [PR nháp #76](https://github.com/lttung-ai/TTSS_20261/pull/76) với base codex/tv3-day2, chưa merge.

### 9 — TV3: tiếp tục ngày3 theo cập nhật GitHub 18/12
- Thời gian: 18/12/2026; log ghi +07:00.
- Người sử dụng: Trần Thanh Tùng (TV3), GitHub TrTung208.
- Công cụ: OpenAI Codex, Git/GitHub API/CLI, Docker GCC12/OpenMP và Python theo máy Mac/Docker đã chọn.
- Prompt/tóm tắt: Người dùng kích hoạt lại mục tiêu ngày3; yêu cầu tiếp tục theo tiến độ GitHub mới nhất.
- Phần sử dụng: Tải nhánh hồi quy Q13 và phân tích T2-12 mới của TV2, tái hiện file hỏng độc lập trên checkout sạch, đối chiếu52 ô số với CSV pilot, bổ sung cổng kiểm đúng trước benchmark và cập nhật bản thảo/tiến độ.
- Kiểm chứng: CTest7/7 PASS nhưng bộ CLI mở rộng215PASS/2FAIL (seq chấp nhận hai file hỏng). Sáu control hợp lệ đạt; bốn ca hỏng par đạt, hai ca hỏng seq không đạt. LogFAIL/exit1 được giữ đúng. Code production giống head ứng viên fee1c9e. Gate mới đã chặn ứng viên với BLOCKED_Q13_CORRECTNESS. Không chạy benchmark mới, không tự sửa thuật toán TV1/TV2 hoặc phát hành tag.
- Phạm vi số liệu: 52 ô số của T2-12 khớp trong độ làm tròn; dữ liệu vẫn thuộc pilot ứng viên, mô hình Amdahl chỉ minh họa. Hồ sơ ngày17 được giữ riêng, thông báo kết quả cũ211/211 chưa bao phủ lỗi mới.
- Truy vết: nhánh codex/tv3-day3, PRnháp76; docs/tv3/day3/updates/2026-12-18 và mã q13_contract.py/day3_followup.py. Review con người còn chờ; T3-10/T3-11/T3-13 chưa hoàn tất.

### 10 — TV3 bổ sung bước xuất kết quả Huffman chính thức
- Ngày 18/12/2026. Trần Thanh Tùng dùng OpenAI Codex để tiếp tục nhiệm vụ ngày 3 theo trạng thái GitHub.
- Codex bổ sung `official_report` để kiểm đủ ma trận, nguồn, mã băm và các lượt giải nén trước khi xuất bảng, CSV và hình.
- Kiểm chứng trong Docker bằng dữ liệu tổng hợp đặt trong thư mục tạm. Lệnh từ chối khi thiếu tag, thiếu đợt đo hoặc có sai lệch mã băm. Trường hợp kiểm thử đủ 720 + 320 dòng cho 35 hình và kiểm mã băm thành công. 23 unit test hiện có đạt. Số liệu thực trên `v1.0` còn chờ bàn giao.
- Truy vết trong [PR #76](https://github.com/lttung-ai/TTSS_20261/pull/76) và [hướng dẫn ngày 3](docs/tv3/day3/README.md).

### 11 — TV3 chuẩn bị trước các phần ngày 4
- Ngày 18/12/2026. Trần Thanh Tùng dùng OpenAI Codex để chuẩn bị tài liệu bàn giao trong lúc nhóm chờ Huffman `v1.0`.
- Codex hỗ trợ viết README, bổ sung lệnh tái lập, làm bản thảo 6 slide bằng Artifact Tool và chuẩn bị nội dung hỏi đáp. Slide dùng CSV và log đã lưu. Phần kết quả Huffman ghi phiên bản của từng phép thử.
- Kiểm từ một clone mới của commit `9daf44b` trong Docker. Build, kiểm thử, benchmark nhỏ và sinh hình đạt với `bai1-v1.0` và Huffman `v0.2`. Phần rà soát theo tuần và xác nhận của TV1/TV2 còn chờ từng thành viên.
- Nguồn và truy vết trong [hồ sơ chuẩn bị ngày 4](docs/tv3/day4/README.md).

### 12 — TV3 kiểm tag Huffman v1.0 đã phát hành
- Ngày 19/12/2026. Trần Thanh Tùng dùng OpenAI Codex để đối chiếu tag và H09 trên GitHub rồi kiểm trước phép đo trên máy Mac/Docker của nhóm.
- Codex điều phối build Release, ASan/UBSan, TSan/Archer và kiểm SHA đầu vào. Release đạt 219/219 CLI gồm Q16, mỗi build sanitizer đạt 217/217 CLI. Hai ca Q13 và đối chứng đều đạt trong phép kiểm riêng. Cả 12 tệp dữ liệu đúng SHA-256.
- Bổ sung cách xác minh review của TV1 qua PR H09 đã merge vào tag. Bước benchmark chính thức vẫn chờ log bàn giao TV2. [Log và kết quả](docs/tv3/day3/updates/2026-12-19/README.md).

<!-- Sao chép khối "### N" ở trên cho mỗi lần dùng AI tiếp theo. -->

## Tuyên bố

Nhóm chịu trách nhiệm về tính đúng đắn, bản quyền, số liệu thực nghiệm và mọi nội dung đã nộp.
