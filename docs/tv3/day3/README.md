# TV3 — công việc ngày 3

Ngày 20/12/2026, TV3 đã nhận H09 và xác minh ba log của TV2 trên đúng tag `v1.0` (`9c67da4`). [H09 của TV2](https://github.com/lttung-ai/TTSS_20261/pull/105) · [Hồ sơ xác minh](evidence/release_acceptance.json) · [Kiểm thử độc lập ngày 19/12](updates/2026-12-19/README.md)

Tiếp nối [ngày 2](../day2/README.md) trên máy Mac M3 Pro/Docker đã chốt. Xem [PR/commit đã công bố](PUBLISH.md), [đối chiếu kế hoạch](AUDIT.md), [trạng thái hiện tại](STATUS.md), [bàn giao](HANDOFF.md), [tiến độ nhiệm vụ](TASKS.csv) và [snapshot GitHub](evidence/github_snapshot.json).

Ngày 17/12/2026 có ứng viên Huffman mới ở [PR #75](https://github.com/lttung-ai/TTSS_20261/pull/75). Khi kiểm, PR vẫn draft, chưa có review, remote chưa có tag v1.0. Không hoàn thành T3-10/T3-11/T3-13 bằng số đo thử.

[Cập nhật 18/12: hai lỗi Q13 đã tái hiện và đối chiếu T2-12](updates/2026-12-18/README.md). Kết quả PASS của bộ test cũ chưa bao phủ hai lỗi mới.

## Chạy lại phần độc lập

Chuẩn bị image và dữ liệu theo README ngày 1, từ gốc kho chạy lần lượt:

```bash
bash scripts/tv3/docker.sh day3 refresh
bash scripts/tv3/docker.sh day3 inventory
bash scripts/tv3/docker.sh day3 candidate
bash scripts/tv3/docker.sh day3 candidate_pilot
bash scripts/tv3/docker.sh day3 rehearsal
bash scripts/tv3/docker.sh day3 report
```

`refresh` đọc GitHub API công khai và tag remote; cần mạng. `candidate` khóa đúng SHA đã kiểm trong hồ sơ này, không tự chuyển sang HEAD nhánh có thể thay đổi. Nếu có ứng viên mới, cần đọc bàn giao/diff trước khi đổi SHA. `candidate_pilot` chỉ là thử nghiệm trên ứng viên, `rehearsal` là khảo sát thử trên v0.2. Không gắn chúng là số liệu chính thức.

`report` dựng lại hình chạy thử Huffman và bản thảo kết quả Bài 1 từ CSV có sẵn. Khi đã có ma trận chính thức, bản báo cáo và trạng thái Huffman được giữ khi chạy lại lệnh này. [Báo cáo Bài 1](../../../bai1-dot-product/deliverables/report/04_results.md) · [Báo cáo Huffman](../../../bai2-huffman/deliverables/report/04_results.md)

## Ma trận và kiểm dữ liệu

[Ma trận dự kiến](evidence/measurement_plan.json): chính thức 12 file × (seq1 + par1/2/4/8/11) × 2 thao tác × 5 lần = 720 mẫu/144 nhóm, chunk1MiB/static/pad. Khảo sát 2 file100MiB × 4 chunk64/256/1024/4096KiB × 2 schedule × (seq1 + par11) × 2 thao tác × 5 lần = 320 mẫu/64 nhóm. Các mẫu 256KiB không được tính vào 12 file chính thức.

Mỗi đợt có file/chunk/schedule riêng, env.json và validation.json. SHA đầu vào phải khớp manifest ngày 1. Validator độc lập kiểm đủ ma trận, reps, median/min/max/Q1/Q3/IQR/sample std, throughput/ratio và mọi dòng giải nén verified=yes. Runner gốc kiểm SHA từng lần giải nén, nhưng chỉ giải nén file của lần nén cuối; không tuyên bố đã round-trip riêng cả 5 file nén.

Đợt có checkpoint hợp lệ được kiểm lại mã băm/thống kê và dùng tiếp, không ghi đè số liệu đã thành công. Đợt lỗi giữ scratch trong build và log riêng; các lần thử tiếp theo ghi tên run_001.log/run_002.log... CSV đã sinh bởi phiên bản đầu có run.log được giữ nguyên. Không sửa hàng CSV để thay một lượt lỗi. Cùng khóa measurement.lock với ngày 1/2, không chạy các job đo/sanitizer/test đồng thời.

`report` tạo SHA256SUMS cho evidence và results/day3. Kiểm bằng `sha256sum -c SHA256SUMS` trong từng thư mục. Log upstream được chép nguyên byte từ commit TV2, tách với log TV3 tự chạy; không chỉnh whitespace hoặc nội dung log gốc.

## Tiếp tục khi có bản đóng băng

Đọc [HANDOFF.md](HANDOFF.md) trước khi đo. Kho đã có chỉ mục bằng chứng và ba log bàn giao của TV2. Lấy tag từ `origin` để runner đối chiếu SHA local, SHA remote và SHA đã kiểm trong từng log.

```bash
git fetch origin --tags
bash scripts/tv3/docker.sh day3 refresh
bash scripts/tv3/docker.sh day3 official
bash scripts/tv3/docker.sh day3 params
bash scripts/tv3/docker.sh day3 official_report
bash scripts/tv3/docker.sh day3 histogram
```

`official` đối chiếu tag remote/local, review TV1 trên GitHub, code diff với SHA được review và log Release/ASan/TSan đúng SHA phát hành. Lệnh chạy bộ kiểm đúng rồi đo bằng runner gốc với `--require-tag v1.0`. `params` chạy sau khi `official` đạt. `official_report` đọc lại đủ 12 đợt benchmark và 16 đợt khảo sát, kiểm SHA nguồn, SHA đầu vào, số lượt, thống kê và cờ xác minh giải nén. Lệnh xuất bảng, CSV và biểu đồ vào `bai2-huffman/results/day3/official_report/`. Dùng bảng này và CSV theo pha để chốt nhận xét về độ phân tán, bão hòa và I/O trong bản thảo sau khi có dữ liệu thật.

`histogram` đo trực tiếp hai hàm của TV2 trong tag sau khi kiểm lại đủ ma trận khảo sát. Mỗi hàm được khởi động một lần, sau đó đo 5 lần trên buffer đã đọc vào RAM, luân phiên hàm chạy trước và đối chiếu 256 bộ đếm với mốc tuần tự từng lượt. Dữ liệu riêng nằm ở `bai2-huffman/results/day3/histogram/`. Đây là phép đo pha của TV3. CLI phát hành dùng histogram cục bộ và boundary `pad` xuyên suốt các ma trận chính. [Hai hàm của TV2](https://github.com/lttung-ai/TTSS_20261/pull/84)
