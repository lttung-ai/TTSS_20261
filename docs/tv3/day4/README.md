# Tái lập và bàn giao thực nghiệm

Phần chuẩn bị ngày 4 dùng kết quả đã xác minh của Bài 1 và số liệu thử Huffman. Bản phát hành Huffman `v1.0` còn chờ bàn giao. [Tiến độ](STATUS.md) · [Hồ sơ ngày 3](../day3/STATUS.md)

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
| Huffman | `v0.2` (`e4bd8d3`) | Build Release, CTest và CLI, sinh mẫu random 256 KiB seed 1, kiểm SHA-256, seq/par1/par2, chunk 64 KiB, static, pad, 5 lần mỗi cấu hình |

Lệnh in đường dẫn `build/tv3/day4-smoke-*/manifest.json` của lần chạy. Các thư mục `bai1/` và `bai2/` kèm log, CSV thô, CSV tổng hợp, env và PNG. Benchmark nhỏ kiểm khả năng tái lập quy trình. Đối chiếu số cấu hình, phiên bản, SHA đầu vào và kết quả kiểm đúng. Thời gian có thể thay đổi theo máy. Mỗi lần chạy dùng checkout và thư mục đầu ra mới.

Lượt kiểm ngày 18/12 dùng một clone mới của commit `9daf44b`, build bằng Dockerfile của kho. Bài 1 có 35 lượt đo qua 7 cấu hình, xuất 10 hình. Huffman có 30 lượt đo qua 6 cấu hình, 15 lượt giải nén khớp SHA-256, xuất 7 hình. [Manifest](evidence/manifest.json) · [Log và CSV kiểm thử](evidence/)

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
- [Bản thảo PowerPoint 6 slide](../../../bai2-huffman/deliverables/slides/04_experiments_TV3_draft.pptx). Slide 3, 5 và 6 có ghi chú cập nhật khi nhận `v1.0`.
- [Kịch bản trình bày và hỏi đáp](REHEARSAL.md).
- [Đối chiếu đóng góp và nhật ký AI](REVIEW.md).
