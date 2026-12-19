# Tái lập và bàn giao thực nghiệm

Huffman `v1.0` đã được gắn tag tại `9c67da4`. Phần đo chính thức còn chờ TV2 bàn giao H09. Tài liệu ngày 4 dùng kết quả Bài 1, benchmark thử Huffman và kiểm đúng trên tag phát hành. [Tiến độ](STATUS.md) · [Hồ sơ kiểm v1.0](../day3/updates/2026-12-19/README.md)

## Chạy nhanh từ checkout sạch

Cần Git và Docker đang chạy. Image Debian 12 trong `scripts/tv3/Dockerfile` cài GCC/OpenMP, CMake, Python, NumPy, pandas và Matplotlib. Các lệnh chạy từ gốc kho:

```bash
git clone --branch codex/tv3-day4-prep https://github.com/lttung-ai/TTSS_20261.git TTSS_20261-repro
cd TTSS_20261-repro
git fetch origin --tags
bash scripts/tv3/docker.sh build
bash scripts/tv3/docker.sh day4
```

Sau khi nhánh này được tích hợp, có thể clone nhánh chứa các commit ngày 4. Nếu Docker ngoài `PATH`, wrapper tự tìm Docker Desktop ở vị trí mặc định trên macOS hoặc dùng `DOCKER_BIN` đã đặt.

| Phần | Phiên bản mã | Kiểm đúng và trích mẫu |
|---|---|---|
| Bài 1 | `bai1-v1.0` (`6cf2ac0`) | Build Release, bộ unit/CLI gốc, vector `n=10⁶`, seed 1, 4 biến thể, luồng 1 và 2, block 4096, 5 lần mỗi cấu hình |
| Huffman | `v1.0` (`9c67da4`) | Build Release, CTest và CLI, sinh mẫu random 256 KiB seed 1, kiểm SHA-256, seq/par1/par2, chunk 64 KiB, static, pad, 5 lần mỗi cấu hình |

Lệnh in đường dẫn `build/tv3/day4-smoke-*/manifest.json` của lần chạy. Các thư mục `bai1/` và `bai2/` kèm log, CSV thô, CSV tổng hợp, env và PNG. Benchmark nhỏ kiểm khả năng tái lập quy trình. Đối chiếu số cấu hình, phiên bản, SHA đầu vào và kết quả kiểm đúng. Thời gian có thể thay đổi theo máy. Mỗi lần chạy dùng checkout và thư mục đầu ra mới.

Để tái lập lượt kiểm ngày 18/12 trên Huffman `v0.2`, chạy `bash scripts/tv3/docker.sh day4 --huffman-tag v0.2`. [Log và CSV ngày 18/12](evidence/)

Lượt kiểm ngày 19/12 dùng clone mới của `9014bf8`. Bài 1 đạt 35 lượt đo và xuất 10 hình. Huffman `v1.0` đạt 4 CTest và 217 ca CLI, đo 30 lượt, xác minh SHA-256 cả 15 lượt giải nén và xuất 7 hình. Đây là phép kiểm quy trình tái lập trên dữ liệu nhỏ. [Manifest và log ngày 19/12](evidence/v1.0/)

## Ma trận đầy đủ

Máy đo của nhóm hiện là Mac M3 Pro với Docker Debian 12 aarch64, 11 vCPU. Xem cờ biên dịch, cấu hình OpenMP và giới hạn máy ảo trong [hồ sơ môi trường](../day2/ENVIRONMENT.md). Các lệnh dưới đây dùng thêm dung lượng đĩa cho bộ dữ liệu và các tệp tạm. Bước `prepare` cần tối thiểu 10 GiB đĩa trống và truy cập nguồn dữ liệu công khai nếu chưa có bản cục bộ.

```bash
bash scripts/tv3/docker.sh prepare
bash scripts/tv3/docker.sh day2 bai1
```

Kiểm đầu vào Huffman theo manifest ngày 1. Sau khi TV1/TV2 bàn giao `v1.0`, đối chiếu tag, review và log trong [hướng dẫn tiếp tục ngày 3](../day3/README.md#tiếp-tục-khi-có-bản-đóng-băng), rồi chạy tuần tự:

```bash
git fetch origin --tags
bash scripts/tv3/docker.sh day3 refresh
bash scripts/tv3/docker.sh day3 official
bash scripts/tv3/docker.sh day3 params
bash scripts/tv3/docker.sh day3 official_report
```

`official_report` xuất `bench_raw.csv`, `bench_summary.csv`, `params.csv`, bảng speedup và hình từ CSV đã xác minh. Chạy `sha256sum -c SHA256SUMS` tại thư mục `bai2-huffman/results/day3/official_report/` sau khi có đầu ra. Trên macOS có thể dùng `shasum -a 256 -c SHA256SUMS`.

## Bàn giao báo cáo

- [Bài 1: bản thảo và hình chính thức](../../../bai1-dot-product/deliverables/report/04_results.md).
- [Huffman: bản thảo và giới hạn của số liệu thử](../../../bai2-huffman/deliverables/report/04_results.md).
- [Bản thảo PowerPoint 6 slide](../../../bai2-huffman/deliverables/slides/04_experiments_TV3_draft.pptx). Slide 3 dùng kết quả kiểm đúng `v1.0`. Slide 5 và 6 chờ số liệu hiệu năng chính thức.
- [Kịch bản trình bày và hỏi đáp](REHEARSAL.md).
- [Đối chiếu đóng góp và nhật ký AI](REVIEW.md).
