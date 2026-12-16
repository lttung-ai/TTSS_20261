# Bài 1 — Môi trường thực nghiệm

> Chủ sở hữu: TV3. **Chỉ điền giá trị thật đo từ máy benchmark chính thức** (không điền theo trí nhớ). Nếu cùng máy với bài 2,
> chép giá trị giống `bai2-huffman/docs/04_environment.md` để mỗi bài tự đủ. `scripts/run_bench.py` tự ghi một phần vào `results/env.json`.

| Mục | Giá trị |
|---|---|
| Máy (tên/loại, laptop hay máy chủ) | [điền] |
| CPU (hãng, model) | [điền] |
| Số lõi vật lý / số luồng logic (SMT bật?) | [điền] |
| Xung nhịp cơ bản / turbo, CPU governor / chế độ nguồn | [điền] |
| Cache L1/L2/L3 | [điền] |
| RAM (dung lượng, loại, số kênh, tốc độ) | [điền] |
| Băng thông bộ nhớ lý thuyết (nếu biết) / đo được (ví dụ STREAM) | [điền] |
| GPU | Không dùng |
| Hệ điều hành + kernel | [điền] |
| Compiler + phiên bản | [điền] |
| CMake + phiên bản | [điền] |
| Cờ biên dịch (đúng như `build/CMakeCache.txt`) | [điền] |
| Thư viện OpenMP + phiên bản | [điền] |
| Python + numpy/pandas/matplotlib (cho script) | [điền] |
| Biến môi trường OpenMP (`OMP_PROC_BIND`, `OMP_PLACES`, `OMP_NUM_THREADS`) | [điền] |
| Tiến trình nền đã tắt / chế độ hiệu năng | [điền] |
| Commit/tag của mã khi đo | [điền — phải là `bai1-v1.0`] |
| Ngày đo | [điền] |

## Giới hạn đã biết
- [điền: ví dụ laptop giảm xung khi nóng, số lõi ít, ...]

## Cập nhật ngày 2 — máy đo đã được TV3 chọn

Ngày 16/12/2026, người dùng xác nhận dùng Mac M3 Pro/Docker hiện tại cho cả hai bài. Cấu hình thực, giới hạn của VM, cờ compile hiệu lực và cache policy ở [ENVIRONMENT ngày 2](../../docs/tv3/day2/ENVIRONMENT.md). Số đo trên đúng tag nằm trong [results/day2](../results/day2/), kèm env từng kích thước. Bảng trống ban đầu ở trên và ghi chú quan sát ngày 1 là lịch sử khung; dùng hồ sơ ngày 2 làm nguồn cấu hình đã đo.

## Quan sát TV3 ngày 1 — chưa phải cấu hình benchmark được nhóm chốt

Build/kiểm thử tag `bai1-v1.0` trong Docker Debian 12 aarch64 trên Mac Apple M3 Pro.
Host có RAM 18 GiB và 11 lõi/11 luồng; VM Docker được cấp khoảng 7,75 GiB RAM và 11 vCPU.
GCC 12.2.0 + libgomp, CMake 3.25.1, Release `-O3`, không `-march=native`/`-ffast-math`.
Các giá trị chi tiết, cache host đọc bằng sysctl, compiler thực và cờ build có ở
[hồ sơ máy](../../docs/tv3/day1/evidence/machine.json), [host](../../docs/tv3/day1/evidence/host_machine.json)
và [kiểm chứng](../../docs/tv3/day1/evidence/verification.json).
Chưa đo benchmark; các ô dành cho máy chính thức phía trên chờ nhóm xác nhận.
