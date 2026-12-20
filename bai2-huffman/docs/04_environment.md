# 04 — Môi trường thực nghiệm

TV3 dùng Mac M3 Pro và Docker Debian 12 cho cả hai bài. Ngày 20/12/2026, TV3 nhận H09 từ TV2 và xác minh SHA-256 của ba log Release, TSan + Archer và ASan + UBSan trên tag `v1.0`. [H09 của TV2](https://github.com/lttung-ai/TTSS_20261/pull/105) · [Hồ sơ xác minh](../../docs/tv3/day3/evidence/release_acceptance.json)

| Mục | Giá trị |
|---|---|
| Máy | MacBook Pro `Mac15,6` |
| CPU | Apple M3 Pro |
| Lõi vật lý / luồng logic | 11/11 trên host; Docker thấy 11 vCPU |
| Xung nhịp, governor, chế độ nguồn | Không cố định xung hoặc governor; chưa ghi đo xung và nhiệt độ host |
| Cache do `sysctl` báo | L1I 128 KiB, L1D 64 KiB, L2 4 MiB, cache line 128 B. Giá trị này không đại diện tổng dung lượng cache của mọi cụm lõi. |
| RAM | Host 18 GiB; máy ảo Docker thấy 8.124.320 KiB (khoảng 7,75 GiB) |
| Vị trí dữ liệu | Đầu vào `build/tv3/day1/data/` trên host, bind mount vào `/work`; tệp tạm trong `/tmp` của container |
| GPU | Không dùng |
| Hệ điều hành và kernel | Debian 12 aarch64, Linux `7.0.14-linuxkit` |
| Compiler / CMake | GCC Debian `12.2.0-14+deb12u1`; CMake `3.25.1`, Unix Makefiles |
| Cờ hiệu lực | Release, `-O3 -Wall -Wextra -Wpedantic -fopenmp -std=c++17` |
| Thư viện OpenMP | GNU `libgomp.so.1` |
| Python và thư viện vẽ | Python 3.11.2, NumPy 1.24.2, pandas 1.5.3, Matplotlib 3.6.3 |
| Ghim luồng | `OMP_DYNAMIC=FALSE`, `OMP_PROC_BIND=close`, `OMP_PLACES=cores`. Runner dùng 1, 2, 4, 8 và 11 luồng; `seq` dùng 1 luồng. |
| Cache tệp | Đọc trước để tính SHA-256. Runner không xóa cache hoặc gọi `fsync` giữa các lượt. |
| Tải nền | Kiểm thử, benchmark chính và khảo sát của TV3 chạy nối tiếp; ứng dụng nền của host không bị tắt bằng lệnh. |
| Tag / SHA | `v1.0` / `9c67da455f6444b19fccb49beb664cb3b803e25d` |
| Ngày bắt đầu đo | 20/12/2026 |

Đối chiếu `git_commit`, `git_tag_exact`, trạng thái checkout và môi trường OpenMP trong `env.json` của mỗi đợt đo. Linux ghim luồng vào vCPU của Docker. Tốc độ của từng vCPU còn phụ thuộc cách macOS lập lịch trên các cụm lõi và chi phí I/O qua lớp ảo hóa. [Host](../../docs/tv3/day1/evidence/host_machine.json) · [VM](../../docs/tv3/day3/evidence/machine.json) · [Cờ và thư viện thực tế](../../docs/tv3/day3/evidence/official_9c67da455f64/build.json)

## Cập nhật ngày 2 — máy cố định đã được TV3 chọn

TV3 chốt máy ngày 16/12/2026. Đợt chạy thử Huffman dùng `v0.2`. [Môi trường ngày 2](../../docs/tv3/day2/ENVIRONMENT.md) · [CSV chạy thử](../results/day2/)

## Quan sát TV3 ngày 1 — môi trường kiểm chứng tuần tự

Đã build tag `v0.2` trong Docker Debian 12 aarch64, GCC 12.2.0/libgomp, CMake 3.25.1,
Release `-O3`; chạy bộ test **seq-only**. Host Apple M3 Pro có 11 lõi/11 luồng, RAM 18 GiB;
VM Docker thấy 11 vCPU và khoảng 7,75 GiB RAM. `OMP_DYNAMIC=FALSE`, `OMP_PROC_BIND=close`, `OMP_PLACES=cores`.
Chi tiết ở [machine.json](../../docs/tv3/day1/evidence/machine.json),
[host_machine.json](../../docs/tv3/day1/evidence/host_machine.json) và
[verification.json](../../docs/tv3/day1/evidence/verification.json).
