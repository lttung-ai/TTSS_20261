# 04 — Môi trường thực nghiệm

> Chủ sở hữu: TV3 (T3-07). **Chỉ điền giá trị thật đo từ máy benchmark chính thức.** Không điền theo trí nhớ/ước đoán.
> `scripts/run_bench.py` tự ghi một phần vào `results/env.json`; đối chiếu và bổ sung ở đây.
> Mọi lần đo chính thức dùng **một máy cố định** (rủi ro R03).

| Mục | Giá trị |
|---|---|
| Máy (tên/loại, laptop hay máy chủ) | Máy ảo đám mây (KVM, 2 vCPU), chạy trong container của phiên làm việc Claude Code do TV1 dùng |
| CPU (hãng, model) | Intel Xeon (máy ảo báo `Intel(R) Xeon(R) Processor @ 2.30GHz`) |
| Số lõi vật lý / số luồng logic (SMT bật?) | 1 socket, 2 lõi, 1 luồng mỗi lõi: 2 luồng logic (máy ảo; không biết SMT của máy chủ vật lý bên dưới) |
| Xung nhịp cơ bản / turbo, CPU governor | 2,30 GHz theo tên CPU; máy ảo không cho đọc turbo và CPU governor |
| Cache L1/L2/L3 | L2 4 MiB (2 instance), L3 504 MiB (1 instance) theo `lscpu` trong máy ảo; chưa ghi L1 trong lần đo này |
| RAM (dung lượng, loại) | 7,8 GiB (`MemTotal` 8.216.068 kB); không biết loại RAM |
| Ổ đĩa (loại SSD/HDD; file benchmark nằm ở đâu) | Ổ ảo `/dev/vda` (ext4); file dữ liệu benchmark nằm trên cùng ổ, trong thư mục tạm của phiên làm việc |
| GPU | Không dùng |
| Hệ điều hành + phiên bản kernel | Ubuntu 24.04, kernel 6.18.44-fc-v3140, glibc 2.39 |
| Compiler + phiên bản (`g++ --version`) | g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0 |
| CMake + phiên bản | CMake 3.28.3 |
| Cờ biên dịch (đúng như trong `build/CMakeCache.txt`) | `CMAKE_BUILD_TYPE=Release`, `CMAKE_CXX_FLAGS=` (rỗng), `CMAKE_CXX_FLAGS_RELEASE=-O3 -DNDEBUG` |
| Thư viện OpenMP + phiên bản | libgomp (GCC OpenMP runtime, gói Ubuntu); `_OPENMP` = 201511 (OpenMP 4.5) |
| Python + phiên bản; numpy/pandas/matplotlib | Python 3.13.18; numpy 2.5.3, pandas 3.0.5, matplotlib 3.11.2 |
| Biến môi trường OpenMP (`OMP_PROC_BIND`, `OMP_PLACES`, `OMP_NUM_THREADS`) | Không đặt biến nào (`OMP_PROC_BIND`, `OMP_PLACES`, `OMP_NUM_THREADS`, `OMP_SCHEDULE` đều trống); số luồng truyền bằng `--threads` |
| Cách xử lý cache file (chạy nóng hay xóa cache giữa các lần) | Chạy nóng: script không xóa page cache giữa các lần chạy |
| Tiến trình nền đã tắt / chế độ nguồn | Không tắt được dịch vụ nền của máy chủ ảo. Chế độ nguồn: không áp dụng (máy ảo) |
| Commit hash / tag của mã khi đo | Tag `v1.0`, commit `9c67da455f6444b19fccb49beb664cb3b803e25d`, cây làm việc sạch (`git_dirty = false`) |
| Ngày đo | 20/12/2026 (phép đo bắt đầu lúc 04:12, giờ UTC+7) |

## Giới hạn đã biết
- Máy chỉ có 2 luồng logic nên chỉ các kết quả với 1 và 2 luồng phản ánh khả năng mở rộng; kết quả 4 và 8 luồng là chạy nhiều luồng hơn số luồng phần cứng.
- Máy ảo dùng chung máy chủ vật lý nên thời gian dao động giữa các lần chạy (bài 1: mốc tuần tự 104–145 ms ở `n = 10^8`).
- Dữ liệu benchmark là dữ liệu tổng hợp sinh bằng `scripts/gen_data.py` (seed 1), không phải file thực tế.
- Nhóm còn hai bộ số đo trên máy khác (Mac M3 Pro chạy Docker, 11 luồng; Windows i5-12450H) do TV3 và TV2 thực hiện trước khi đóng băng mã; các số đó chỉ để tham khảo, không dùng làm số đo chính thức ở đây.
