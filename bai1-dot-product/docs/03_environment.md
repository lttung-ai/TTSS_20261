# Bài 1 — Môi trường thực nghiệm

> Chủ sở hữu: TV3. **Chỉ điền giá trị thật đo từ máy benchmark chính thức** (không điền theo trí nhớ). Nếu cùng máy với bài 2,
> chép giá trị giống `bai2-huffman/docs/04_environment.md` để mỗi bài tự đủ. `scripts/run_bench.py` tự ghi một phần vào `results/env.json`.

| Mục | Giá trị |
|---|---|
| Máy (tên/loại, laptop hay máy chủ) | Laptop Mac15,6 (Apple M3 Pro) chạy Docker; máy cố định do TV3 chọn ngày 16/12/2026 để chạy cả hai bài |
| CPU (hãng, model) | Apple M3 Pro (kiến trúc ARM64; lõi hỗn hợp) |
| Số lõi vật lý / số luồng logic (SMT bật?) | 11 lõi vật lý / 11 luồng logic; VM Docker thấy 11 vCPU |
| Xung nhịp cơ bản / turbo, CPU governor / chế độ nguồn | Chưa đo xung, nhiệt độ, governor và chế độ nguồn của host |
| Cache L1/L2/L3 | Theo `sysctl` của host: L1I 128 KiB, L1D 64 KiB, L2 4 MiB, cache line 128 byte (chưa phải tổng cache của mọi cụm lõi) |
| RAM (dung lượng, loại, số kênh, tốc độ) | Host 18 GiB; VM Docker thấy khoảng 7,75 GiB; chưa ghi loại, số kênh và tốc độ |
| Băng thông bộ nhớ lý thuyết (nếu biết) / đo được (ví dụ STREAM) | Chưa ghi băng thông lý thuyết và chưa chạy STREAM trên máy này |
| GPU | Không dùng |
| Hệ điều hành + kernel | Host macOS; VM Docker Debian 12, Linux 7.0.14-linuxkit (aarch64) |
| Compiler + phiên bản | GCC 12.2.0 (Debian 12.2.0-14+deb12u1) |
| CMake + phiên bản | CMake 3.25.1 (Unix Makefiles) |
| Cờ biên dịch (đúng như `build/CMakeCache.txt`) | `-O3 -Wall -Wextra -Wpedantic -fopenmp -std=c++17`, không `-march=native`, không `-ffast-math` |
| Thư viện OpenMP + phiên bản | libgomp đi kèm GCC 12.2.0 |
| Python + numpy/pandas/matplotlib (cho script) | Python 3.11.2; NumPy 1.24.2, pandas 1.5.3, Matplotlib 3.6.3 |
| Biến môi trường OpenMP (`OMP_PROC_BIND`, `OMP_PLACES`, `OMP_NUM_THREADS`) | `OMP_DYNAMIC=FALSE`, `OMP_PROC_BIND=close`, `OMP_PLACES=cores`; `OMP_THREAD_LIMIT` không đặt; số luồng truyền bằng `--threads` (1, 2, 4, 8, 11) |
| Tiến trình nền đã tắt / chế độ hiệu năng | Không chạy đồng thời test/sanitizer và benchmark; ứng dụng nền của macOS không được tự động đóng |
| Commit/tag của mã khi đo | `bai1-v1.0` / `6cf2ac06bf2a8df48480d7023b6f5d71342d6d43`, checkout sạch |
| Ngày đo | 16/12/2026, ma trận chính chạy từ 16:03 đến 16:04 (UTC+7 theo dấu thời gian bắt đầu các đợt) |

Ba kích thước đã đo là 10⁶, 10⁷ và 10⁸ phần tử. Mỗi cấu hình có một lượt làm nóng và năm lượt lấy số liệu. Xem [CSV tóm tắt](../results/day2/summary.csv), [môi trường đợt đầu](../results/day2/1000000/env.json), [môi trường đợt cuối](../results/day2/100000000/env.json) và [hồ sơ máy đo](../../docs/tv3/day2/ENVIRONMENT.md). Lượt [kiểm độ ổn định ở hai cỡ nhỏ](../results/day2/stability_recheck/) được lưu riêng.

## Mốc bàn giao P1-10

Tag `bai1-v1.0` trỏ đến commit `6cf2ac06bf2a8df48480d7023b6f5d71342d6d43`. Dùng một bản clone sạch trên máy đo chính thức để chuẩn bị phiên bản này.

```bash
git fetch origin tag bai1-v1.0
git switch --detach bai1-v1.0
git rev-parse HEAD
git status --porcelain
cd bai1-dot-product
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j
```

Đối chiếu `git rev-parse HEAD` với SHA ở trên. `git status --porcelain` phải trả về rỗng. Chạy benchmark theo [README của Bài 1](../README.md#benchmark-và-biểu-đồ) với `--require-tag bai1-v1.0` và ghi thông tin thực tế của máy đo vào bảng.

### Môi trường kiểm thử mốc đóng băng

Mã để kiểm thử được xuất bằng `git archive` từ commit ở trên và đối chiếu SHA-256 của gói trước khi build trong máy ảo Debian 12 x86-64. Công cụ gồm Clang 16.0.6, CMake 3.25.1 và LLVM OpenMP. Bản TSan dùng Archer và xác nhận Archer đã nạp bằng một lượt `dotprod --verify` trước khi chạy bộ test.

Bản Release build với `-Werror`. Clang báo hai vòng `omp simd` không được vector hóa trong bản ASan. Các bản sanitizer dùng thêm `-Wno-error=pass-failed` để giữ chẩn đoán tối ưu hóa ở mức cảnh báo.

| Bản build | Lịch `static` | Lịch `dynamic,1` |
|---|---|---|
| Release | 1.241/1.241 test đơn vị, 64/64 cấu hình CLI | 1.241/1.241 test đơn vị, 64/64 cấu hình CLI |
| ASan + UBSan | 1.241/1.241 test đơn vị, 64/64 cấu hình CLI | 1.241/1.241 test đơn vị, 64/64 cấu hình CLI |
| TSan + Archer | 1.241/1.241 test đơn vị, 64/64 cấu hình CLI | 1.241/1.241 test đơn vị, 64/64 cấu hình CLI |

Sáu lượt `scripts/run_tests.sh` đều thoát với mã `0`, và các lượt sanitizer không phát hiện lỗi. Một số lần chạy lặp `block_simd` khác nhau ở bit cuối do thứ tự cộng. Các kết quả vẫn đạt dung sai của bộ test. [Log kiểm thử P1-10](../results/p1_10_bai1_v1_0_checks.log)

## Giới hạn đã biết
- Mac M3 Pro có lõi hỗn hợp và chạy qua Docker nên 11 vCPU không tương đương 11 lõi có hiệu năng bằng nhau; chưa đo xung, nhiệt độ và governor của host.
- Bài toán bị giới hạn bởi băng thông bộ nhớ (cường độ số học khoảng 1/8 phép toán trên byte), nên speedup tối đa phụ thuộc băng thông của máy hơn là số lõi.

Minh chứng kiểm thử ban đầu của TV3 trên Mac/Docker nằm trong [hồ sơ ngày 1](../../docs/tv3/day1/evidence/verification.json).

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
| Thẻ mã đo | Tag `bai1-v1.0`, commit `6cf2ac06bf2a8df48480d7023b6f5d71342d6d43`, cây làm việc sạch |
| Ngày đo | 20/12/2026 (bắt đầu lúc 04:17, giờ UTC+7) |

Máy ảo có hai luồng logic. Các cấu hình 4 và 8 luồng chạy quá số luồng phần cứng. Ở `n = 10^8`, thời gian bản tuần tự dao động từ 104 ms đến 145 ms giữa các lần chạy. Máy ảo không cho đọc turbo, governor và loại RAM.
