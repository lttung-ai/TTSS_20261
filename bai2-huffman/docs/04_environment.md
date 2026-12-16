# 04 — Môi trường thực nghiệm

> Chủ sở hữu: TV3 (T3-07). **Chỉ điền giá trị thật đo từ máy benchmark chính thức.** Không điền theo trí nhớ/ước đoán.
> `scripts/run_bench.py` tự ghi một phần vào `results/env.json`; đối chiếu và bổ sung ở đây.
> Mọi lần đo chính thức dùng **một máy cố định** (rủi ro R03).

| Mục | Giá trị |
|---|---|
| Máy (tên/loại, laptop hay máy chủ) | [điền] |
| CPU (hãng, model) | [điền] |
| Số lõi vật lý / số luồng logic (SMT bật?) | [điền] |
| Xung nhịp cơ bản / turbo, CPU governor | [điền] |
| Cache L1/L2/L3 | [điền] |
| RAM (dung lượng, loại) | [điền] |
| Ổ đĩa (loại SSD/HDD; file benchmark nằm ở đâu) | [điền] |
| GPU | Không dùng |
| Hệ điều hành + phiên bản kernel | [điền] |
| Compiler + phiên bản (`g++ --version`) | [điền] |
| CMake + phiên bản | [điền] |
| Cờ biên dịch (đúng như trong `build/CMakeCache.txt`) | [điền] |
| Thư viện OpenMP + phiên bản | [điền] |
| Python + phiên bản; numpy/pandas/matplotlib | [điền] |
| Biến môi trường OpenMP (`OMP_PROC_BIND`, `OMP_PLACES`, `OMP_NUM_THREADS`) | [điền] |
| Cách xử lý cache file (chạy nóng hay xóa cache giữa các lần) | [điền] |
| Tiến trình nền đã tắt / chế độ nguồn | [điền] |
| Commit hash / tag của mã khi đo | [điền — phải là `v1.0`] |
| Ngày đo | [điền] |

## Giới hạn đã biết
- [điền: ví dụ số lõi ít, laptop giảm xung khi nóng, ...]

## Cập nhật ngày 2 — máy cố định đã được TV3 chọn

Người dùng xác nhận ngày 16/12/2026 dùng cùng Mac M3 Pro/Docker cho hai bài. Xem [ENVIRONMENT ngày 2](../../docs/tv3/day2/ENVIRONMENT.md) và [pilot results/day2](../results/day2/). Pilot dùng v0.2; chưa nhận v1.0 để ghi đây là benchmark chính thức Huffman. Các ô khung phía trên không thay thế JSON/tag/SHA của từng lần chạy thực tế.

## Quan sát TV3 ngày 1 — môi trường kiểm chứng tuần tự

Đã build tag `v0.2` trong Docker Debian 12 aarch64, GCC 12.2.0/libgomp, CMake 3.25.1,
Release `-O3`; chạy bộ test **seq-only**. Host Apple M3 Pro có 11 lõi/11 luồng, RAM 18 GiB;
VM Docker thấy 11 vCPU và khoảng 7,75 GiB RAM. `OMP_DYNAMIC=FALSE`, `OMP_PROC_BIND=close`, `OMP_PLACES=cores`.
Chi tiết ở [machine.json](../../docs/tv3/day1/evidence/machine.json),
[host_machine.json](../../docs/tv3/day1/evidence/host_machine.json) và
[verification.json](../../docs/tv3/day1/evidence/verification.json).
Chưa benchmark, chưa xác nhận máy chính thức, chưa nhận `v1.0`. Không dùng dữ liệu thời gian kiểm telemetry ngày 1 như kết quả hiệu năng chính thức.
