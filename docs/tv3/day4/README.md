# Tái lập và bàn giao thực nghiệm

Huffman `v1.0` (`9c67da4`) đã hoàn tất benchmark và khảo sát chính thức trên Mac/Docker. Bộ slide dùng lần kiểm đúng trên tag và CSV chính thức của hai bài. [Tiến độ](STATUS.md) · [Kiểm chứng kết quả](../day3/AUDIT.md)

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

Ngày 20/12, TV3 lặp lại từ bản sao sạch của `f1f2f41`. Cả hai bài vẫn đạt, xuất đủ 17 hình và khớp SHA-256 cả 15 lượt giải nén trên Huffman. Hồ sơ mới giữ nguyên manifest, CSV, môi trường và log. Danh sách hình và mã băm nằm trong manifest; bộ hình của lượt ngày 19/12 đã được lưu riêng ở trên. [Manifest và log mới](evidence/rehearsal/) · [Đối chiếu với số liệu chính thức](evidence/rehearsal/handoff-checks.log)

Sau khi đồng bộ với `main` (`ec8870a`), lượt tái lập từ clone sạch ở `2d92f75` kết thúc lúc 23:29 ngày 20/12 (UTC+7). Bài 1 đạt 1.241 ca đơn vị và 64 ca CLI, đo 35 lượt và tạo 10 hình. Huffman đạt 4 CTest và 217 ca CLI, đo 30 lượt, kiểm đúng 15 lượt giải nén và tạo 7 hình. [Manifest và hiện vật](evidence/synced-2026-12-20/) · [Log P1-06](../../../bai1-dot-product/results/p1_06_bai1_v1_0_checks.log)

## Kiểm lại số liệu đã công bố

Từ gốc kho, kiểm lại hiện vật đã commit. Lệnh này đọc dữ liệu sẵn có và trả lỗi nếu có tệp thiếu hoặc khác mã băm đã ghi.

```bash
(cd bai1-dot-product/results/day2 && shasum -a 256 -c SHA256SUMS)
(cd bai2-huffman/results/day3/official_report && shasum -a 256 -c SHA256SUMS)
```

Có thể dùng `sha256sum -c SHA256SUMS` trong từng thư mục trên Linux. Để tính lại bảng và dựng thử hình Huffman từ CSV đã lưu, chạy `bash scripts/tv3/docker.sh day3 official_report` từ gốc kho. Runner đối chiếu lại 28 đợt đo và so đầu ra mới với báo cáo hiện có.

## Đo lại ma trận đầy đủ trên máy đã chốt

Máy đo của nhóm hiện là Mac M3 Pro với Docker Debian 12 aarch64, 11 vCPU. Xem cờ biên dịch, cấu hình OpenMP và giới hạn máy ảo trong [hồ sơ môi trường](../day2/ENVIRONMENT.md). Các lệnh dưới đây dùng thêm dung lượng đĩa cho bộ dữ liệu và các tệp tạm. Bước `prepare` cần tối thiểu 10 GiB đĩa trống và truy cập nguồn dữ liệu công khai nếu chưa có bản cục bộ.

Chạy phần này trong một clone riêng, ví dụ `TTSS_20261-remeasure`. Lệnh `day2 bai1` ghi trực tiếp CSV và hình vào `bai1-dot-product/results/day2/` của clone đang chạy. Giữ số liệu mới dưới dạng một đợt đo riêng khi bàn giao.

```bash
bash scripts/tv3/docker.sh prepare
bash scripts/tv3/docker.sh day2 bai1
```

Kiểm đầu vào Huffman theo manifest ngày 1. Hồ sơ H09 đã ghi tag, review và log bàn giao để runner đối chiếu. Chạy tuần tự theo [hướng dẫn ngày 3](../day3/README.md#tiếp-tục-khi-có-bản-đóng-băng):

```bash
git fetch origin --tags
bash scripts/tv3/docker.sh day3 refresh
bash scripts/tv3/docker.sh day3 official
bash scripts/tv3/docker.sh day3 params
bash scripts/tv3/docker.sh day3 official_report
```

Huffman tiếp tục từ checkpoint nếu SHA nguồn, đầu vào, binary, affinity và OpenMP khớp. Để thực hiện phép đo mới trong clone riêng, chuyển `official/`, `params/` và `official_report/` trong `bai2-huffman/results/day3/` sang thư mục lưu dưới `build/` trước khi chạy các bước trên. `official_report` ghi CSV, bảng speedup, hình và `SHA256SUMS` cho đợt mới. Giữ riêng số liệu cũ để đối chiếu.

## Bàn giao báo cáo

- [Bài 1: bản thảo và hình chính thức](../../../bai1-dot-product/deliverables/report/04_results.md).
- [Huffman: kết quả chính thức và giới hạn phép đo](../../../bai2-huffman/deliverables/report/04_results.md).
- [PowerPoint 6 slide để review](../../../bai2-huffman/deliverables/slides/04_experiments_TV3_draft.pptx). Slide 5 và 6 dùng số liệu benchmark và khảo sát trên `v1.0`. [Kiểm chứng tệp](evidence/official_slides.json).
- [Kịch bản trình bày và hỏi đáp](REHEARSAL.md).
- [Đối chiếu đóng góp và nhật ký AI](REVIEW.md).
