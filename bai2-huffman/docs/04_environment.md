# 04 — Môi trường thực nghiệm

> Chủ sở hữu: TV3 (T3-07). **Chỉ điền giá trị thật đo từ máy benchmark chính thức.** Không điền theo trí nhớ/ước đoán.
> `scripts/run_bench.py` tự ghi một phần vào `results/env.json`; đối chiếu và bổ sung ở đây.
> Mọi lần đo chính thức dùng **một máy cố định** (rủi ro R03).

| Mục | Giá trị |
|---|---|
| Máy (tên/loại, laptop hay máy chủ) | Laptop Mac15,6 (Apple M3 Pro) chạy Docker; máy cố định do TV3 chọn ngày 16/12/2026 để chạy cả hai bài |
| CPU (hãng, model) | Apple M3 Pro (kiến trúc ARM64; lõi hỗn hợp) |
| Số lõi vật lý / số luồng logic (SMT bật?) | 11 lõi vật lý / 11 luồng logic; VM Docker thấy 11 vCPU |
| Xung nhịp cơ bản / turbo, CPU governor | Chưa đo xung, nhiệt độ và governor của host (macOS không cố định bằng lệnh) |
| Cache L1/L2/L3 | Theo `sysctl` của host: L1I 128 KiB, L1D 64 KiB, L2 4 MiB, cache line 128 byte (chưa phải tổng cache của mọi cụm lõi) |
| RAM (dung lượng, loại) | Host 18 GiB; VM Docker thấy khoảng 7,75 GiB (`MemTotal` 8.124.320 kB); chưa ghi loại RAM |
| Ổ đĩa (loại SSD/HDD; file benchmark nằm ở đâu) | Đầu vào ở thư mục bind mount `/work` của Docker; file nén/giải nén tạm ở `/tmp` trong container |
| GPU | Không dùng |
| Hệ điều hành + phiên bản kernel | Host macOS; VM Docker Debian 12, Linux 7.0.14-linuxkit (aarch64) |
| Compiler + phiên bản (`g++ --version`) | GCC 12.2.0 (Debian 12.2.0-14+deb12u1) |
| CMake + phiên bản | CMake 3.25.1 (Unix Makefiles) |
| Cờ biên dịch (đúng như trong `build/CMakeCache.txt`) | `-O3 -Wall -Wextra -Wpedantic -fopenmp -std=c++17`, không `-march=native`, không `-ffast-math` |
| Thư viện OpenMP + phiên bản | libgomp đi kèm GCC 12.2.0 |
| Python + phiên bản; numpy/pandas/matplotlib | Python 3.11.2; NumPy 1.24.2, pandas 1.5.3, Matplotlib 3.6.3 |
| Biến môi trường OpenMP (`OMP_PROC_BIND`, `OMP_PLACES`, `OMP_NUM_THREADS`) | `OMP_DYNAMIC=FALSE`, `OMP_PROC_BIND=close`, `OMP_PLACES=cores`; `OMP_THREAD_LIMIT` không đặt; số luồng truyền bằng `--threads` (1, 2, 4, 8, 11) |
| Cách xử lý cache file (chạy nóng hay xóa cache giữa các lần) | Chạy nóng: không fsync, không xóa cache; file đã được đọc một lần để kiểm SHA-256 trước khi đo |
| Tiến trình nền đã tắt / chế độ nguồn | Không chạy đồng thời test/sanitizer và benchmark; ứng dụng nền của macOS không được tự động đóng |
| Commit hash / tag của mã khi đo | [điền khi chạy benchmark chính thức trên `v1.0` ở máy cố định] |
| Ngày đo | [điền khi chạy benchmark chính thức trên `v1.0` ở máy cố định] |

## Giới hạn đã biết
- Mac M3 Pro có lõi hỗn hợp và chạy qua Docker nên 11 vCPU không tương đương 11 lõi có hiệu năng bằng nhau; chưa đo xung, nhiệt độ và governor của host.
- Mã nguồn chỉ được coi là đo chính thức khi chạy đúng tag `v1.0` (`9c67da4`); số đo trên `v0.2` của TV3 chỉ là pilot.

Các phép đo theo pha trong [hồ sơ ngày 1](../../docs/tv3/day1/evidence/verification.json) dùng để kiểm đầu ra telemetry của bản tuần tự trên `v0.2`. Sau đó TV3 chạy [pilot ngày 2](../results/day2/pilot/) trên Mac/Docker với cùng tag. Các tệp `env.json` đi cùng từng CSV ghi thông tin của đợt đo.

## Máy đo bổ sung của TV1 (máy ảo 2 vCPU)

Số liệu hiệu năng trong báo cáo LaTeX và slide của TV1 được đo trên một máy ảo khác với máy cố định ở trên, trên đúng tag đóng băng. Giữ riêng để không lẫn với máy cố định.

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
