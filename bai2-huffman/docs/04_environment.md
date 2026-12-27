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

Các phép đo theo pha trong [hồ sơ ngày 1](../../docs/tv3/day1/evidence/verification.json) dùng để kiểm đầu ra telemetry của bản tuần tự trên `v0.2`. Sau đó TV3 chạy [pilot ngày 2](../results/day2/pilot/) trên Mac/Docker với cùng tag. Các tệp `env.json` đi cùng từng CSV ghi thông tin của đợt đo.

## Máy đo bổ sung của TV1 (máy ảo 2 vCPU)

Báo cáo LaTeX và slide của TV1 lấy số liệu trên máy cố định ở trên làm kết quả chính (Máy A). Máy ảo dưới đây là máy đo bổ sung (Máy B), đo trên đúng tag đóng băng. Số liệu của hai máy được trình bày riêng, không gộp chung.

| Mục | Giá trị |
|---|---|
| Máy | Máy ảo đám mây (KVM) chạy trong phiên làm việc Claude Code |
| CPU | Intel Xeon (`Intel(R) Xeon(R) Processor @ 2.30GHz`), 1 socket, 2 lõi, 1 luồng mỗi lõi (2 luồng logic) |
| Cache | L2 4 MiB (2 instance), L3 504 MiB (1 instance) theo `lscpu`; chưa ghi L1 |
| RAM | 7,8 GiB (`MemTotal` 8.216.068 kB) |
| Hệ điều hành | Ubuntu 24.04, kernel 6.18.44-fc-v3140, glibc 2.39 |
| Compiler, CMake | g++ 13.3.0 (Ubuntu 13.3.0-6ubuntu2~24.04.1), CMake 3.28.3 |
| Cờ biên dịch | `CMAKE_BUILD_TYPE=Release`, `CMAKE_CXX_FLAGS_RELEASE=-O3 -DNDEBUG` |
| OpenMP | libgomp (Ubuntu), `_OPENMP` = 201511 |
| Python | 3.13.18; numpy 2.5.3, pandas 3.0.5, matplotlib 3.11.2 |
| Biến OpenMP | không đặt `OMP_PROC_BIND`, `OMP_PLACES`, `OMP_NUM_THREADS`, `OMP_SCHEDULE` |
| Cache file | chạy nóng, script không xóa page cache |
| Thẻ mã đo | Tag `v1.0`, commit `9c67da455f6444b19fccb49beb664cb3b803e25d`, cây làm việc sạch |
| Ngày đo | 20/12/2026 (bắt đầu lúc 04:12, giờ UTC+7) |

Giới hạn: máy chỉ có 2 luồng logic nên chỉ kết quả 1 và 2 luồng phản ánh khả năng mở rộng (4 và 8 luồng chạy quá số luồng phần cứng); máy ảo dùng chung máy chủ vật lý nên có dao động giữa các lần chạy; dữ liệu Huffman là dữ liệu tổng hợp do `scripts/gen_data.py` sinh (seed 1). Máy ảo không cho đọc turbo, governor, loại RAM.
