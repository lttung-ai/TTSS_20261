# AI_USAGE — Khai báo sử dụng AI

> Quy tắc nhóm: ghi vào đây **ngay sau mỗi lần dùng AI** (không dồn cuối kỳ); mỗi người tự commit phần của mình.
> Thành viên phải hiểu và bảo vệ được mọi dòng mã. Mã do AI gợi ý phải được kiểm thử, đo đạc và rà soát
> race condition, deadlock, sai số, rò rỉ tài nguyên. Không đưa dữ liệu cá nhân, khóa truy cập, mã riêng tư
> hay đề chưa công bố lên dịch vụ AI công cộng. Không dùng AI tạo số liệu, biểu đồ, log thực nghiệm hoặc trích dẫn giả.
> Các mục có dấu `[điền]` là việc người dùng phải tự hoàn thiện sau khi rà soát — **không để nguyên khi nộp**.

## Lịch sử

### 1
- Thời gian: 28/11/2026
- Người sử dụng: TV1 (Lê Thanh Tùng)
- Công cụ/mô hình: Claude (Anthropic), giao diện claude.ai
- Mục đích: Rà soát bản kế hoạch (Progress_Tracker) so với đề; sửa lịch và bổ sung task/test/bàn giao
- Prompt hoặc tóm tắt prompt: Đưa file đề và file Progress_Tracker, kiểm tra kế hoạch có phù hợp không; sau đó yêu cầu sửa file kế hoạch
- Kết quả: Danh sách vấn đề (benchmark chạy trước khi đóng băng mã, task test song song trước khi có giải nén, thiếu offset 64-bit và giới hạn độ dài mã, AI_USAGE dồn cuối kỳ, lệch tải tuần 3) và file Progress_Tracker_Huffman_Nhom_3TV_v2.xlsx
- Phần đã sử dụng: lịch mới và các mục bổ sung: ba ca kiểm thử Q16–Q18 (`bai2-huffman/tests/README.md`), các task T1-17, T2-16, T3-17…T3-20 trong danh sách issue; bản kế hoạch được lưu thành `Progress_Tracker_Huffman_Nhom_3TV_v3.xlsx`
- Chỉnh sửa của nhóm: file kế hoạch được tiếp tục chỉnh thành bản v3 sau bản v2 do AI sửa; lịch và nhiệm vụ cuối cùng nằm trong v3 và trong danh sách issue GitHub
- Kiểm chứng: các mục bổ sung đều có issue tương ứng (T1-17, T2-16, T3-17…T3-20) và có chủ ghi trong kế hoạch; ba ca Q16–Q18 đã được cài vào `scripts/run_tests.sh` và chạy đạt trên tag `v1.0`
- Commit/issue liên quan: commit `44b754d` (đưa `Progress_Tracker_Huffman_Nhom_3TV_v3.xlsx` vào kho), danh sách `scripts/issues.csv`

### 2
- Thời gian: 28/11/2026
- Người sử dụng: TV1 (Lê Thanh Tùng)
- Công cụ/mô hình: Claude (Anthropic), giao diện claude.ai
- Mục đích: Dựng khung kho GitHub: README, tài liệu mẫu (định dạng file nén, PCAM nháp), CMake, mã khung C++ (chưa có thuật toán), script sinh dữ liệu / chạy test / benchmark / vẽ biểu đồ, script tạo issue-milestone-label
- Prompt hoặc tóm tắt prompt: Yêu cầu prompt hướng dẫn tạo kho GitHub đủ các mục theo đề
- Kết quả: Toàn bộ cây thư mục và tệp khung trong kho này
- Phần đã sử dụng: toàn bộ khung 87 tệp trong commit `f4adf95`. Đến `v1.0`, cả 87 tệp vẫn còn trên `main`, trong đó 42 tệp đã được sửa lại và 37 tệp mới được thêm vào; không có tệp khung nào bị bỏ
- Chỉnh sửa của nhóm: các hàm lõi còn là `TODO` được nhóm viết thật (mã chuẩn tắc, nén và giải nén tuần tự, bảng tra, song song OpenMP, định dạng file nén có CRC-32); tài liệu mẫu (PCAM, đặc tả định dạng) được chốt lại; README, script và bộ test được sửa theo thực tế
- Kiểm chứng: build bằng CMake, chạy `scripts/run_tests.sh` (219/219 ca trên `v1.0`, có `--big`), `ctest` 4/4, chạy `gen_data.py` và `run_bench.py` trên tag `v1.0` (150/150 lần giải nén khớp SHA-256); `run_bench.py` từ chối chạy khi mã không đúng tag
- Commit/issue liên quan: commit `f4adf95` (khung kho ban đầu)

### 3
- Thời gian: 29/11/2026
- Người sử dụng: TV1 (Lê Thanh Tùng)
- Công cụ/mô hình: Claude (Anthropic), giao diện claude.ai (có kết nối Google Drive)
- Mục đích: Mở rộng khung kho thành 2 phần (bài 1 tích vô hướng + bài 2 Huffman): mã khung C++, test, script, tài liệu, danh sách issue bài 1
- Prompt hoặc tóm tắt prompt: Yêu cầu bộ khung kho gồm phần 1 (tích vô hướng 2 vector) và phần 2 (chủ đề 11)
- Kết quả: Thư mục `bai1-dot-product/` (CMake, CLI `dotprod`, thư viện sinh vector tất định và đáp án tham chiếu, test đơn vị, gen_vectors/run_tests/run_bench/plot, docs), cập nhật README gốc, CONTRIBUTING, setup_github
- Lưu ý về dữ liệu đưa cho AI: AI đã ĐỌC tệp `test_dot_product.cpp` (mã của nhóm) từ Drive để lấy tên hàm/cách đo; không có dữ liệu cá nhân hay khóa truy cập. [nhóm xác nhận lại]
- Phần đã sử dụng: thư mục `bai1-dot-product/` dạng khung (CMake, CLI `dotprod`, bộ sinh vector tất định, đáp án tham chiếu, test đơn vị, script, docs), README gốc, `CONTRIBUTING.md`, `scripts/setup_github.py`
- Chỉnh sửa của nhóm: mã tích vô hướng thật được TV2 tích hợp vào khung (PR #78, P1-01); các biến thể được rà soát và khảo sát thêm (PR #79, #80); TV2 bổ sung minh chứng sanitizer và đóng băng `bai1-v1.0` (PR #81, #82)
- Kiểm chứng: trên tag `bai1-v1.0` bộ test đạt 1.241/1.241 ca và 64/64 cấu hình CLI ở bản Release, ASan + UBSan và TSan + Archer (log `bai1-dot-product/results/p1_07_*.log`, `p1_10_bai1_v1_0_checks.log`); TV1 chạy lại bộ test trên Linux
- Commit/issue liên quan: commit `f4adf95`; PR #78–#82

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

### 14 — TV3 đo chính thức Huffman v1.0
- Ngày 20/12/2026. Trần Thanh Tùng dùng OpenAI Codex với yêu cầu cập nhật công việc ngày 3 theo GitHub, tiếp tục sau bàn giao Huffman `v1.0` và hoàn thành việc đã đủ điều kiện.
- Đã dùng Codex để đối chiếu H09, tổ chức chạy nối tiếp trên Docker, tổng hợp CSV, sinh biểu đồ, viết phần thực nghiệm và cập nhật hồ sơ bàn giao. Đo trực tiếp hai hàm histogram của TV2 bằng chương trình nhỏ riêng, trên cùng SHA phát hành.
- Kiểm chứng bằng ba SHA-256 log bàn giao, 29 unit test, 28 checkpoint, 520 phép đối chiếu SHA-256 giải nén và checksum của bộ biểu đồ. Mỗi lượt đo histogram đối chiếu 256 bộ đếm với mốc tuần tự. Review nhóm còn chờ.
- Tham chiếu [H09](https://github.com/lttung-ai/TTSS_20261/pull/105), [PR #76](https://github.com/lttung-ai/TTSS_20261/pull/76) và [hồ sơ kiểm chứng](docs/tv3/day3/AUDIT.md).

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
- Kiểm chứng: Checkout sạch của commit `5ffc4fc` đạt 7/7 CTest, 213/213 ca CLI Release có Q16 và 37/37 ca tuần tự. TSan + Archer và ASan + UBSan đều đạt 7/7 CTest, 211/211 ca CLI và 0 chẩn đoán runtime. Đối chiếu SHA-256 file nén 600 MiB với minh chứng Q16 của TV3 trên `v0.2`. Chạy thử kiểm thống kê, `env.json` và điều kiện tag của benchmark. [H09](bai2-huffman/docs/06_handoff_h09.md).
- Tham chiếu: [Commit ứng viên](https://github.com/lttung-ai/TTSS_20261/commit/5ffc4fcadfbae572726493fce01d1e84f964bffe) · [Issue #40](https://github.com/lttung-ai/TTSS_20261/issues/40).

### T2-10 — Hồi quy Q13

- Thời gian: 18/12/2026
- Công cụ/mô hình: OpenAI Codex
- Nhiệm vụ: Bổ sung hai ca kiểm thử hồi quy để TV1 chốt cách xử lý đầu vào sai định dạng của ứng viên Huffman.
- Phần đã sử dụng: Sinh hai mẫu từ file nén hợp lệ và dùng lại phép kiểm mã thoát cùng nội dung đầu ra của Q13 trong [runner CLI](bai2-huffman/scripts/run_tests.sh).
- Kiểm chứng: Bộ cũ đạt 211/211 ca CLI trên bản dựng Release của ứng viên `fee1c9e`. Bộ mới đạt 215 ca và báo đúng hai lỗi ở `seq`; `--seq-only` cũng báo đúng hai lỗi tương ứng. Kiểm đối chứng sáu lượt giải nén mẫu hợp lệ và xác nhận hai thay đổi byte không làm đổi header.
- Tham chiếu: [Ánh xạ Q13](bai2-huffman/tests/README.md#hồi-quy-q13-cho-t2-10) · [Issue #40](https://github.com/lttung-ai/TTSS_20261/issues/40).
- Kiểm chứng: Checkout sạch của commit `5ffc4fc` đạt 7/7 CTest, 213/213 ca CLI Release có Q16 và 37/37 ca tuần tự. TSan + Archer và ASan + UBSan đều đạt 7/7 CTest, 211/211 ca CLI và 0 chẩn đoán runtime. Đối chiếu SHA-256 file nén 600 MiB với minh chứng Q16 của TV3 trên `v0.2`. Chạy thử kiểm thống kê, `env.json` và điều kiện tag của benchmark. [H09](https://github.com/lttung-ai/TTSS_20261/blob/fee1c9efc78d61fcb93ee93c0076a427df9af509/bai2-huffman/docs/06_handoff_h09.md).
- Tham chiếu: [Commit ứng viên](https://github.com/lttung-ai/TTSS_20261/commit/5ffc4fcadfbae572726493fce01d1e84f964bffe) · [Issue #40](https://github.com/lttung-ai/TTSS_20261/issues/40) · [Nhật ký gốc và commit fee1c9e](https://github.com/lttung-ai/TTSS_20261/commit/fee1c9efc78d61fcb93ee93c0076a427df9af509).

### T2-10 — Kiểm thử và bàn giao Huffman v1.0

- Thời gian: 20/12/2026
- Công cụ/mô hình: OpenAI Codex
- Nhiệm vụ: TV2 chạy kiểm thử trên đúng tag `v1.0` và hoàn thiện H09 cho TV3.
- Phần đã sử dụng: Dùng lại quy trình build và kiểm thử hiện có. Bổ sung ba log kết quả, SHA-256 của log và hồ sơ bàn giao tương thích công cụ benchmark ngày 3 của TV3. [H09](bai2-huffman/docs/06_handoff_h09.md).
- Kiểm chứng: Release đạt 4/4 CTest và 219/219 CLI có hai lượt Q16. TSan + Archer và ASan + UBSan đều đạt 4/4 CTest và 217/217 CLI, mỗi lượt có đủ 21 ca Q13 và 0 chẩn đoán runtime. Đối chiếu SHA của tag với PR #104, kiểm lại nội dung và SHA-256 của log bằng điều kiện bàn giao của TV3.
- Tham chiếu: [Issue #40](https://github.com/lttung-ai/TTSS_20261/issues/40) · [TV1 gộp H09 cho bản phát hành](https://github.com/lttung-ai/TTSS_20261/pull/104).

### T2-10 — Xác nhận TV3 đã nhận bàn giao H09

- Thời gian: 20/12/2026
- Công cụ/mô hình: OpenAI Codex
- Nhiệm vụ: Đồng bộ PR #105 với `main`, ghi nhận TV3 đã nhận H09 và hoàn thiện hồ sơ để TV1 duyệt.
- Phần đã sử dụng: Cập nhật [H09](bai2-huffman/docs/06_handoff_h09.md) từ xác nhận của TV3. Hợp nhất nhật ký kiểm thử của TV2 với các mục trên `main`.
- Kiểm chứng: Đối chiếu manifest của TV3 với manifest PR #105 và xác minh SHA-256 của cả ba log. Hồ sơ benchmark chính thức ghi `PASS` trên cùng SHA phát hành và có 12 tệp.
- Tham chiếu: [PR #105](https://github.com/lttung-ai/TTSS_20261/pull/105) · [Xác nhận bàn giao ở PR #76](https://github.com/lttung-ai/TTSS_20261/pull/76) · [Issue #40](https://github.com/lttung-ai/TTSS_20261/issues/40).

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

### T2-15 — Rà soát trên ứng viên Huffman

- Thời gian: 18/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: Cập nhật câu hỏi tổng duyệt T2-15 của TV2 và đánh giá lại các ví dụ trên bản dựng Release mới.
- Phần đã sử dụng: Cập nhật câu hỏi về bộ đệm bit, cách giải thích speedup và hai ca kiểm đầu vào sai định dạng. [Tài liệu T2-15](bai2-huffman/deliverables/T2-15_tong_duyet.md).
- Kiểm chứng: Dựng lại `bai1-v1.0` và ứng viên Huffman `fee1c9e`. Bài 1 đạt 1.241 kiểm thử đơn vị và 64/64 ca CLI. Bài 2 đạt 7/7 CTest, 56/56 ca đối chiếu nén–giải nén và 15/15 lượt theo năm dạng Q13. Tái lập hai ca bổ sung mà `seq` chấp nhận còn `par` từ chối.
- Tham chiếu: [Issue #45](https://github.com/lttung-ai/TTSS_20261/issues/45) · [PR #75](https://github.com/lttung-ai/TTSS_20261/pull/75).

### T2-16

- Thời gian: 17/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-16 (TV2)
- Tóm tắt yêu cầu: Tối ưu Huffman theo benchmark thử của TV3, đo lại, kiểm thử rồi push.
- Phần đã sử dụng: Đọc CSV pilot, tối ưu `decode_chunk` bằng bộ đệm bit cục bộ và đo so với `v0.2` trên cùng tập file nén với hai lịch, nhiều mức luồng và kích thước chunk.
- Kiểm chứng: 200/200 lượt đo khớp SHA-256. Trung vị `t_decode` nhanh hơn 1,35–1,74 lần trong 20 cấu hình. Release đạt 4/4 CTest, 203/203 ca CLI và hai lượt Q16 600 MiB. TSan + Archer và ASan + UBSan đạt 4/4 CTest và 201/201 ca CLI mỗi bản, với 0 chẩn đoán sanitizer. [Báo cáo và minh chứng T2-16](bai2-huffman/docs/07_t2_16_decode_optimization.md).
- Tham chiếu: [Commit `fe6d808`](https://github.com/lttung-ai/TTSS_20261/commit/fe6d808e7f46e97a808bec204ee8e8a20bba3244) · [Issue #46](https://github.com/lttung-ai/TTSS_20261/issues/46) · [Pilot của TV3](https://github.com/lttung-ai/TTSS_20261/pull/74).

### T2-07

- Thời gian: 10/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-07 (TV2)
- Phần đã sử dụng: Nối các bước nén song song theo định dạng `pad`, kiểm tra tham số CLI và áp dụng lịch `static` hoặc `dynamic` cho các vòng lặp theo chunk.
- Kiểm chứng: Build Release bằng GCC 14.2 và OpenMP với `-Werror`. Bốn bài CTest đạt qua năm lượt lặp và một lượt với `OMP_THREAD_LIMIT=3`. `scripts/run_tests.sh build/t207-review --big` đạt 203/203, gồm 24 lượt so từng byte của file nén tuần tự và song song, cùng lượt nén và giải nén file 600 MiB ở cả hai chế độ. Kiểm thêm offset, bảng thời gian CLI, kích thước chunk từ header khi giải nén và 9 bộ tham số sai.
- Issue liên quan: #37.

### 13 — TV3 xử lý review và hoàn tất kiểm tái lập
- Ngày 19/12/2026. Trần Thanh Tùng dùng OpenAI Codex để xử lý review của TV2, đồng bộ chuỗi PR với `main` và chạy kiểm tái lập từ clone sạch trên hai tag phát hành.
- Đã chạy lại ASan/UBSan và TSan/Archer trên `v0.2` với log thô. Bổ sung kiểm thử log bàn giao sai nội dung, checkpoint khác môi trường và ma trận thiếu. Kiểm tái lập `v1.0` đạt 217/217 CLI và 15/15 lượt giải nén mẫu khớp SHA-256. Slide kiểm thử dùng log đúng tag.
- [Minh chứng ngày 4](docs/tv3/day4/README.md) · [Yêu cầu review của TV1](https://github.com/lttung-ai/TTSS_20261/pull/77#issuecomment-7866147842).

### Claude Code — sửa lỗi Q13 ở giải nén tuần tự

- Thời gian: 19/12/2026
- Người sử dụng: TV1 (Lê Thanh Tùng)
- Công cụ/mô hình: Claude (Anthropic), Claude Code (mô hình Sonnet 5.5)
- Mục đích: `--mode seq` chấp nhận hai file nén sai mà `par` từ chối (bit đệm cuối chunk khác 0; file rỗng còn payload thừa)
- Phần đã sử dụng: mã sửa trong `bai2-huffman/src/seq/seq_codec.cpp` (từ chối bit đệm cuối chunk khác 0 và payload thừa của file rỗng), commit `3efb99e`
- Chỉnh sửa của nhóm: [TV1 ghi những gì đã đọc, sửa hoặc bỏ]
- Kiểm chứng: `scripts/run_tests.sh` từ PASS=215 FAIL=2 trên `main` lên PASS=217 FAIL=0; `ctest` 4/4; sau khi gộp, Release 219/219 có `--big`, ASan + UBSan 217/217
- Commit/issue liên quan: PR #103

### Claude Code — rà soát mã PR của TV2 và kiểm tra trên main

- Thời gian: 19/12/2026
- Người sử dụng: TV1 (Lê Thanh Tùng)
- Công cụ/mô hình: Claude (Anthropic), Claude Code (mô hình Sonnet 5.5)
- Mục đích: rà soát mã song song của TV2 (PR #86 mã hóa theo chunk, #87 giải nén song song, #99 tối ưu giải mã), hướng dẫn gộp các PR chồng nhau vào `main` và kiểm tra bản `main` trước khi gắn tag
- Phần đã sử dụng: nhận xét review và thứ tự gộp PR; các lượt kiểm tra trên `main`: fuzz 2.700 file nén bị làm hỏng (không có lỗi bộ nhớ), ASan + UBSan, bài 1 1.241/1.241; kết quả ghi vào `bai2-huffman/docs/06_handoff_h09.md`
- Chỉnh sửa của nhóm: [TV1 ghi những gì đã đọc, sửa hoặc bỏ]
- Kiểm chứng: TV1 đọc lại các điểm bị nêu trong PR; các lượt kiểm tra có log; TSan + Archer chưa chạy lại trên `v1.0` ở lượt này (TV2 chạy ở PR #105)
- Commit/issue liên quan: PR #86, #87, #99 (review), PR #104

### Claude Code — chương trình đo hiệu năng và số liệu cho slide, báo cáo

- Thời gian: 20/12/2026
- Người sử dụng: TV1 (Lê Thanh Tùng)
- Công cụ/mô hình: Claude (Anthropic), Claude Code (mô hình Sonnet 5.5)
- Mục đích: chạy benchmark trên tag đóng băng và tổng hợp số liệu cho slide và báo cáo LaTeX
- Phần đã sử dụng: script tổng hợp CSV thành bảng LaTeX và một chương trình C++ nhỏ so histogram atomic với bộ đếm riêng (đo ở mục 2.6.7 của báo cáo); các script này nằm ngoài kho, trong thư mục làm việc của phiên
- Chỉnh sửa của nhóm: [TV1 ghi những gì đã đọc, sửa hoặc bỏ]
- Kiểm chứng: số đo chạy trên đúng tag `v1.0` (150/150 lần giải nén khớp SHA-256) và `bai1-v1.0` trên máy ảo 2 vCPU (`bai2-huffman/docs/04_environment.md`, mục máy đo bổ sung); mỗi số trong slide và báo cáo được đối chiếu với bảng tổng hợp
- Commit/issue liên quan: không có commit trong kho (số liệu ở slide và báo cáo)

### Claude Code — soạn slide và báo cáo LaTeX

- Thời gian: 20/12/2026
- Người sử dụng: TV1 (Lê Thanh Tùng)
- Công cụ/mô hình: Claude (Anthropic), Claude Code (mô hình Sonnet 5.5)
- Mục đích: dựng slide Beamer và báo cáo LaTeX theo cấu trúc báo cáo mẫu của nhóm khóa trước
- Phần đã sử dụng: văn bản, bố cục và bảng của slide (27 trang) và báo cáo (32 trang)
- Chỉnh sửa của nhóm: [TV1 ghi những gì đã đọc, sửa hoặc bỏ]
- Kiểm chứng: biên dịch sạch bằng XeLaTeX từ gói zip; số liệu đối chiếu với kết quả đo và log kiểm thử; các hạn chế (máy 2 luồng, dữ liệu tổng hợp, TSan chưa chạy lại trên `v1.0`) ghi trong báo cáo
- Commit/issue liên quan: không có commit trong kho

### Claude Code — điền các mục còn trống trong tài liệu

- Thời gian: 20/12/2026
- Người sử dụng: TV1 (Lê Thanh Tùng)
- Công cụ/mô hình: Claude (Anthropic), Claude Code (mô hình Sonnet 5.5)
- Mục đích: điền `CONTRIBUTIONS.md`, `THIRD_PARTY.md`, hai tệp môi trường và README bài 2 từ lịch sử Git, danh sách PR và thông tin máy
- Phần đã sử dụng: toàn bộ nội dung điền trong PR #107
- Chỉnh sửa của nhóm: [TV1 ghi những gì đã đọc, sửa hoặc bỏ]
- Kiểm chứng: số commit và PR đối chiếu với `git shortlog` và danh sách PR trên GitHub; thông tin máy lấy từ `env.json` của lần đo và từ hồ sơ máy của TV3
- Commit/issue liên quan: PR #107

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

### 15 — TV3 cập nhật slide bằng số liệu Huffman v1.0
- Ngày 20/12/2026. Trần Thanh Tùng dùng OpenAI Codex để hoàn thiện slide thực nghiệm sau khi có số đo chính thức và cập nhật các liên kết bàn giao.
- Codex đọc bảng thống kê đã kiểm, cập nhật PowerPoint hiện có, đối chiếu số liệu và nguồn trong ghi chú. Đã kiểm tra cấu trúc tệp, bố cục, 6 slide, 6 phần ghi chú và mã băm của tệp xuất.
- Tham chiếu [PR #77](https://github.com/lttung-ai/TTSS_20261/pull/77) và [minh chứng kiểm tệp](docs/tv3/day4/evidence/official_slides.json).

### 16 — TV3 rà review và chuẩn bị tổng duyệt
- Ngày 20/12/2026. Trần Thanh Tùng dùng OpenAI Codex theo yêu cầu kiểm tra review PR #76 và #77, xử lý góp ý đã có và chuẩn bị phần tổng duyệt hai bài.
- Codex đối chiếu ba luồng góp ý với bản sửa, so kết quả trên slide với CSV, soạn kịch bản trình bày và hỏi đáp, chạy lại hướng dẫn từ bản sao sạch rồi chạy thử demo hai tag.
- Kiểm chứng: 29 unit test đạt; 12 checkpoint benchmark và 16 checkpoint khảo sát khớp môi trường. Bản sao sạch chạy đủ build, test và 65 lượt benchmark nhỏ. Demo tích vô hướng đạt `verify=PASS`, `BAACA` khớp hai lượt `cmp`, Q16 ghi offset vượt 2³² và SHA-256 khớp. Hai lượt họp của nhóm và review xác nhận còn chờ.
- Tham chiếu [PR #76](https://github.com/lttung-ai/TTSS_20261/pull/76) · [PR #77](https://github.com/lttung-ai/TTSS_20261/pull/77) · [Kịch bản tổng duyệt](docs/tv3/day4/REHEARSAL.md).

### 17 — TV3 tự rà soát hai PR sau tổng hợp ngày 4
- Ngày 20/12/2026. Trần Thanh Tùng dùng OpenAI Codex để tự rà soát PR #76 và #77 trong lúc TV2 bận.
- Kiểm lại log bàn giao, checkpoint, CSV, mã băm, số liệu trên slide và các lựa chọn chunk. Đã sửa README gốc và tách hướng dẫn kiểm số liệu sẵn có khỏi các bước đo lại trong clone riêng.
- Kiểm chứng bằng 29 unit test và đối chiếu 28 đợt đo cùng 520 lượt giải nén đã xác minh. [Biên bản tự rà soát](docs/tv3/day4/REVIEW.md#tự-rà-soát-của-tv3-ngày-20122026)

### 18 — TV3 đối chiếu nhật ký AI theo lịch sử Git
- Ngày 20/12/2026. Trần Thanh Tùng dùng OpenAI Codex để rà T3-17 đến T3-20 và các mục còn thiếu trước khi bàn giao ngày 4.
- Đối chiếu phần khai báo hiện tại với commit gốc và các issue theo tuần. Khôi phục 12 mục của TV2 từ đúng commit mà TV2 tự ghi.
- Kiểm chứng bằng tác giả commit, đối chiếu nguyên văn từng mục đã khôi phục và kiểm liên kết nguồn. Mốc tuần dùng để rà là ngày commit khởi tạo kho. [Bảng đối chiếu](docs/tv3/day4/REVIEW.md#rà-nhật-ký-cuối-tuần-t3-17-đến-t3-20) · [PR #77](https://github.com/lttung-ai/TTSS_20261/pull/77)

## Nhật ký TV2 khôi phục từ lịch sử Git

Các mục dưới đây giữ nguyên nội dung khai báo do TV2 tự ghi trong commit gốc. Tiêu đề có thêm ngày để đối chiếu với các phiên cập nhật sau.

### T2-01 — TV2, 04/12/2026

- Thời gian: 04/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-01 (TV2)
- Tóm tắt yêu cầu: Hoàn thiện ghi chú nghiên cứu OpenMP cho Huffman, tự rà soát rồi đẩy lên GitHub.
- Phần đã sử dụng: Bản ghi chú về hai cách đếm tần suất, tổng tiền tố, byte biên và kế hoạch kiểm thử trong [03_parallel_notes.md](bai2-huffman/docs/03_parallel_notes.md).
- Kiểm chứng trong phiên: Đối chiếu tài liệu OpenMP chính thức, đặc tả file nén và danh sách Q08/Q09/Q11/Q13. Kiểm lại offset và byte đầu ra của ví dụ `pad`/`pack` bằng Python. Điểm cần TV1 xác nhận về giới hạn offset ở chế độ `pad` được ghi trong tài liệu.
- Commit liên quan: `docs(bai2/omp): hoàn thiện ghi chú T2-01`.

[Ghi chép do TV2 tự commit](https://github.com/lttung-ai/TTSS_20261/commit/d0d5ba079ca3b305b2b66907c8626ea37db01412)

### T2-02 — TV2, 04/12/2026

- Thời gian: 04/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-02 (TV2)
- Tóm tắt yêu cầu: Thực hiện bản thử nghiệm hai cách đếm tần suất byte bằng OpenMP.
- Phần đã sử dụng: Mảng đếm chung với cập nhật nguyên tử và mảng đếm riêng của từng luồng rồi cộng lại trong [histogram.cpp](bai2-huffman/src/par/histogram.cpp).
- Kiểm chứng trong phiên: Build Huffman bằng GCC 14.2 và OpenMP. So sánh từng ô của hai histogram với bộ đếm tham chiếu độc lập trên 6 đầu vào, với số luồng mặc định và các mức 1, 2, 4, 8. Chạy lại với giới hạn 3 luồng để kiểm tra trường hợp OpenMP tạo ít luồng hơn yêu cầu. Đối chiếu với hàm tuần tự của dự án thuộc T2-03.
- Rà soát trước khi push: Kiểm tra cách đồng bộ và gộp bộ đếm. Build toàn bộ CLI với `-Werror`. Mỗi cách đếm khớp bộ đếm độc lập qua 660 lượt so sánh trên 22 đầu vào, kèm một ví dụ đếm tay ở mỗi lần chạy.
- Commit liên quan: `feat(bai2/omp): thử nghiệm histogram song song T2-02`.

[Ghi chép do TV2 tự commit](https://github.com/lttung-ai/TTSS_20261/commit/c768b4106ab4de3558781a405f5eb669ba629705)

### T2-03 — TV2, 05/12/2026

- Thời gian: 05/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-03 (TV2)
- Tóm tắt yêu cầu: Hoàn thiện đối chiếu hai histogram OpenMP với bản tuần tự của dự án.
- Phần đã sử dụng: Cài riêng hàm đếm tuần tự để chạy Q08, rồi kiểm đồng thời bản tuần tự và hai cách đếm song song bằng CTest.
- Kiểm chứng: Build CMake với GCC 14.2, OpenMP và `-Werror`. Q08 đạt trên dữ liệu rỗng, một byte, phân phối đều và lệch với 1, 2, 4, 8 luồng; đạt khi chạy lại với `OMP_THREAD_LIMIT=3`.
- Commit liên quan: `test(bai2/omp): đối chiếu histogram tuần tự và song song T2-03`.

[Ghi chép do TV2 tự commit](https://github.com/lttung-ai/TTSS_20261/commit/360c7953d9b6018cd644470d06d35d5ec871fbad)

### T2-04 — TV2, 05/12/2026

- Thời gian: 05/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-04 (TV2)
- Tóm tắt yêu cầu: Tính số bit từng chunk, vị trí bit bắt đầu và kiểm lại bằng Q09.
- Phần đã sử dụng: Tính số bit mỗi chunk bằng OpenMP. Dùng một lượt cộng dồn tuần tự theo đề xuất T2-01 và kiểm tràn 64 bit trong cả `pad` lẫn `pack`.
- Kiểm chứng: Build CMake với GCC 14.2, OpenMP và `-Werror`. Q08 và Q09 đạt qua năm lần chạy và đạt thêm một lần với `OMP_THREAD_LIMIT=3`. Q09 kiểm ví dụ tính tay, file rỗng, chunk cuối ngắn và các giá trị 32/64 bit biên. CLI cũng build được với `BUILD_TESTING=OFF`.
- Commit liên quan: `feat(bai2/omp): tính số bit và offset theo chunk T2-04`.

[Ghi chép do TV2 tự commit](https://github.com/lttung-ai/TTSS_20261/commit/4dd59fae4db0de9a13168537b502729981ae4119)

### T2-05 — TV2, 07/12/2026

- Thời gian: 07/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-05 (TV2)
- Tóm tắt yêu cầu: Cài đặt mã hóa song song theo chunk, đánh giá kết quả rồi push.
- Phần đã sử dụng: Viết bộ ghi MSB trước cho `pad`, dùng offset của T2-04 để tách vùng ghi, kiểm giới hạn vùng đích và báo lỗi sau khi kết thúc vùng OpenMP.
- Kiểm chứng: Build Release bằng CMake với GCC 14.2, OpenMP và `-Werror`. Q08, Q09 và T2_05 đều đạt qua 5 lần lặp và khi giới hạn OpenMP còn 3 luồng. Test T2_05 cũng đạt dưới AddressSanitizer với Clang 19.1.7 và libomp trên Windows. Kiểm từng byte, dữ liệu rỗng, chunk cuối ngắn, mã 15 bit và offset sai.
- Issue liên quan: #35.

[Ghi chép do TV2 tự commit](https://github.com/lttung-ai/TTSS_20261/commit/1367146644ab4e641522ae156d562719a0a9ad4f)

### T2-06 — TV2, 10/12/2026

- Thời gian: 10/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-06 (TV2)
- Phần đã sử dụng: Cài bảng tra giải mã từ mã chuẩn tắc, giải nén từng chunk theo offset bit 64-bit và nối với CLI sử dụng phần đọc header của TV1.
- Kiểm chứng: Build Release bằng GCC 14.2, OpenMP và `-Werror`. Cả bốn bài CTest đạt qua năm lần lặp và một lượt giới hạn ba luồng. Test `T2_06_decode` đạt dưới AddressSanitizer với Clang và LLVM OpenMP trên Windows. CLI giải nén song song khớp dữ liệu gốc và bản tuần tự qua 128 cấu hình `pad`, đồng thời báo lỗi đúng với ba file nén hỏng.
- Issue liên quan: #36.

[Ghi chép do TV2 tự commit](https://github.com/lttung-ai/TTSS_20261/commit/2f9bf18d5da974d9754daac42b5a63db915aa2cc)

### T2-08 — TV2, 10/12/2026

- Thời gian: 10/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-08 (TV2)
- Phần đã sử dụng: Chuẩn bị máy ảo Debian, build và chạy TSan với Archer cùng ASan với UBSan và kiểm tra rò rỉ trên commit `e4bd8d3437bd1f9122898cbf8e0dcd03bbc6dcad`.
- Kiểm chứng: Đối chiếu SHA-256 của gói mã, mã thoát của từng bộ kiểm thử và log thô. Mỗi bản đạt 4/4 bài CTest và 201/201 ca CLI với cả hai lịch OpenMP, không có chẩn đoán sanitizer. Lệnh tái lập và minh chứng nằm trong [tài liệu kiểm thử](bai2-huffman/tests/README.md#t2-08--tái-lập-kiểm-thử-với-sanitizer).
- Issue liên quan: #38.

[Ghi chép do TV2 tự commit](https://github.com/lttung-ai/TTSS_20261/commit/9d9f8ae170eabe9710d7310065d1b74bfa168d6b)

### T2-09 — TV2, 11/12/2026

- Thời gian: 11/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-09 (TV2)
- Phần đã sử dụng: Đối chiếu Q01–Q12, xác minh kết quả trên commit sẽ gắn tag `v0.2` và soạn [bàn giao H05](bai2-huffman/docs/05_handoff_h05.md).
- Kiểm chứng: Chạy lại 4 bài CTest và 201 ca CLI trên bản clone sạch. Xác minh offset và thêm 40 lượt nén lặp theo số luồng và lịch OpenMP. Đối chiếu SHA trong log TSan/ASan và chạy thử kiểm tra tag của script benchmark.
- Issue liên quan: #39.

[Ghi chép do TV2 tự commit](https://github.com/lttung-ai/TTSS_20261/commit/dde7b3c17665c979c8662f8ea97c7f7e362a2ac6)

### T2-11 — TV2, 11/12/2026

- Thời gian: 11/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-11 (TV2)
- Phần đã sử dụng: Soạn [phần báo cáo cài đặt Huffman song song](bai2-huffman/deliverables/report/03_parallel.md) từ mã tại `v0.2`, đặc tả `HUFP` và các log đã có trong repo.
- Kiểm chứng: Đối chiếu thứ tự pha, phạm vi ghi theo chunk, phép gộp OpenMP và cách cấp bộ nhớ với mã nguồn. Kiểm các liên kết trong báo cáo và so số liệu với log Release, TSan và ASan của cùng commit. Chạy lại 4 bài CTest và xác nhận ví dụ `pad` bằng lệnh nén, giải nén trên checkout `v0.2`.
- Issue liên quan: #41.

[Ghi chép do TV2 tự commit](https://github.com/lttung-ai/TTSS_20261/commit/d4815a550c66ce3115f1232dd8ad956964a8f742)

### Review T1-17 — TV2, 13/12/2026

- Thời gian: 13/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: TV2 review PR #72 của TV1.
- Phần đã sử dụng: Bổ sung test hồi quy sát biên chunk và ghi [kết quả review tương thích](bai2-huffman/tests/README.md#t1-17--review-tương-thích-pr-72).
- Kiểm chứng: Ghép đúng bảng tra của commit `c47392e` với mã TV2. Release đạt 4/4 CTest, 11/11 ca bảng tra và 201/201 ca CLI. Test giải nén dùng cả hai lịch OpenMP và đạt khi chạy với AddressSanitizer. Đối chiếu lại đường giải nén tuần tự và điều kiện đọc ở biên chunk trong mã.
- Issue liên quan: #30.

[Ghi chép do TV2 tự commit](https://github.com/lttung-ai/TTSS_20261/commit/8f233fecc71c6ca0dca99d8575bc125a0f13185d)

### T2-14 — TV2, 13/12/2026

- Thời gian: 13/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-14 (TV2)
- Tóm tắt yêu cầu: Rà soát phần nhật ký AI của TV2 cho cả hai bài và tập hợp các mục đang nằm ở các nhánh khác nhau.
- Phần đã sử dụng: Đưa 5 mục Bài 1 và mục T2-13 từ các nhánh đã công bố vào bản có T2-15. Bổ sung tóm tắt yêu cầu và liên kết commit, issue, tài liệu hoặc log cho các mục TV2 đã có minh chứng.
- Kiểm chứng: Đối chiếu các mục với nhật ký trên nhánh gốc, commit và minh chứng đã ghi. Kiểm các đường dẫn Git và kiểm `git diff --check`. TV3 phụ trách review T2-14.
- Tham chiếu: [Issue #44](https://github.com/lttung-ai/TTSS_20261/issues/44).

[Ghi chép do TV2 tự commit](https://github.com/lttung-ai/TTSS_20261/commit/2639252f6478f7b9becab972ff87712abf076f43)

### T2-15 — TV2, 13/12/2026

- Thời gian: 13/12/2026
- Công cụ: OpenAI Codex
- Nhiệm vụ: T2-15 (TV2)
- Phần đã sử dụng: Soạn [tài liệu hỏi đáp và biên bản tổng duyệt](bai2-huffman/deliverables/T2-15_tong_duyet.md) theo mã nguồn `bai1-v1.0` và `v0.2`. Biên bản ghi trạng thái chờ cho hai buổi hỏi đáp của nhóm.
- Kiểm chứng: Bài 1 đạt 1.241 bài kiểm thử đơn vị và 64/64 ca CLI so với dữ liệu mẫu. Bài 2 đạt 4/4 CTest và 56/56 ca CLI đối chiếu nén tuần tự, nén song song và giải nén. Kiểm lại offset, bit đệm của `BAACA` và ba đường báo lỗi đầu vào hỏng.
- Issue liên quan: #45.

[Ghi chép do TV2 tự commit](https://github.com/lttung-ai/TTSS_20261/commit/e181051c82d453bbe3460da4dac6e4c8b498897b)

## TV3 — Đồng bộ và bàn giao, 20/12/2026

- Người sử dụng và công cụ: Trần Thanh Tùng, OpenAI Codex.
- Yêu cầu: “hoàn thành tất cả các công việc còn dang dở” theo các issue và mục nghiệm thu của Thành viên 3.
- Phần sử dụng: đồng bộ chuỗi nhánh với `main`, xử lý xung đột tài liệu, điền dữ liệu môi trường Bài 1 từ CSV và `env.json`, đối chiếu nhật ký và đóng góp với lịch sử Git, cập nhật tracker theo minh chứng.
- Kiểm chứng: rà diff từng nhánh, kiểm 29/29 unit test công cụ TV3, mở lại tracker và chạy tái lập từ clone sạch trên hai tag. [Log tái lập](docs/tv3/day4/evidence/synced-2026-12-20/manifest.json).
- Tham chiếu: [PR #73](https://github.com/lttung-ai/TTSS_20261/pull/73), [#74](https://github.com/lttung-ai/TTSS_20261/pull/74), [#76](https://github.com/lttung-ai/TTSS_20261/pull/76), [#77](https://github.com/lttung-ai/TTSS_20261/pull/77).

### TV3 đối chiếu hồ sơ H09 và T2-12, 21/12/2026

- Người sử dụng và công cụ: Trần Thanh Tùng, OpenAI Codex.
- Yêu cầu: tiếp tục hoàn thành các việc của TV3 sau khi TV2 cập nhật H09 và phân tích chính thức Huffman.
- Phần sử dụng: tính lại các bảng T2-12 từ CSV, kiểm ba blob log của H09, đối chiếu lịch sử Git cho T1-16 và sắp xếp các quy tắc `.gitattributes` để xử lý việc gộp PR theo hai thứ tự.
- Kiểm chứng: 144 trung vị, 120 dòng scaling, 30 giá trị tổng hợp và 24 ô Amdahl khớp CSV. Ba log H09 và chỉ mục khớp từng byte. [Đối chiếu T3-10 và T3-13](docs/tv3/day3/AUDIT.md) · [Đối chiếu T1-16](docs/tv3/day4/REHEARSAL.md#kiểm-lịch-sử-git-cho-t1-16)
- Tham chiếu: [PR #105](https://github.com/lttung-ai/TTSS_20261/pull/105), [PR #108](https://github.com/lttung-ai/TTSS_20261/pull/108), [PR #76](https://github.com/lttung-ai/TTSS_20261/pull/76).

### TV3 kiểm lại ví dụ README, 21/12/2026

- Người sử dụng và công cụ: Trần Thanh Tùng, OpenAI Codex.
- Yêu cầu: chốt hướng dẫn tái lập hai bài theo các tag đã phát hành.
- Phần sử dụng: cập nhật đường dẫn số liệu Bài 1, sửa ví dụ Huffman để tự sinh mẫu trong `build/` và đo trên checkout sạch.
- Kiểm chứng: chạy nguyên hai khối lệnh của README trong Docker tại `v1.0`. Cả hai tệp giải nén khớp đầu vào. Benchmark ghi 30 dòng đo, 6 dòng thống kê và 7 hình. Checkout vẫn sạch. [PR #77](https://github.com/lttung-ai/TTSS_20261/pull/77)

## Tuyên bố

Nhóm chịu trách nhiệm về tính đúng đắn, bản quyền, số liệu thực nghiệm và mọi nội dung đã nộp.
