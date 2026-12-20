# Bài 1 — Môi trường thực nghiệm

> Chủ sở hữu: TV3. **Chỉ điền giá trị thật đo từ máy benchmark chính thức** (không điền theo trí nhớ). Nếu cùng máy với bài 2,
> chép giá trị giống `bai2-huffman/docs/04_environment.md` để mỗi bài tự đủ. `scripts/run_bench.py` tự ghi một phần vào `results/env.json`.

| Mục | Giá trị |
|---|---|
| Máy (tên/loại, laptop hay máy chủ) | Máy ảo đám mây (KVM, 2 vCPU), chạy trong container của phiên làm việc Claude Code do TV1 dùng |
| CPU (hãng, model) | Intel Xeon (máy ảo báo `Intel(R) Xeon(R) Processor @ 2.30GHz`) |
| Số lõi vật lý / số luồng logic (SMT bật?) | 1 socket, 2 lõi, 1 luồng mỗi lõi: 2 luồng logic (máy ảo; không biết SMT của máy chủ vật lý bên dưới) |
| Xung nhịp cơ bản / turbo, CPU governor / chế độ nguồn | 2,30 GHz theo tên CPU; máy ảo không cho đọc turbo, CPU governor hay chế độ nguồn |
| Cache L1/L2/L3 | L2 4 MiB (2 instance), L3 504 MiB (1 instance) theo `lscpu` trong máy ảo; chưa ghi L1 trong lần đo này |
| RAM (dung lượng, loại, số kênh, tốc độ) | 7,8 GiB (`MemTotal` 8.216.068 kB); máy ảo không cho biết loại, số kênh, tốc độ |
| Băng thông bộ nhớ lý thuyết (nếu biết) / đo được (ví dụ STREAM) | Không biết băng thông lý thuyết; chưa chạy STREAM. Từ phép đo tích vô hướng: bản tuần tự đạt khoảng 12,9 GB/s, hai luồng khoảng 22,8–33,2 GB/s (báo cáo mục 1.6, `n = 10^8`) |
| GPU | Không dùng |
| Hệ điều hành + kernel | Ubuntu 24.04, kernel 6.18.44-fc-v3140, glibc 2.39 |
| Compiler + phiên bản | g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0 |
| CMake + phiên bản | CMake 3.28.3 |
| Cờ biên dịch (đúng như `build/CMakeCache.txt`) | `CMAKE_BUILD_TYPE=Release`, `CMAKE_CXX_FLAGS=` (rỗng), `CMAKE_CXX_FLAGS_RELEASE=-O3 -DNDEBUG` |
| Thư viện OpenMP + phiên bản | libgomp (GCC OpenMP runtime, gói Ubuntu); `_OPENMP` = 201511 (OpenMP 4.5) |
| Python + numpy/pandas/matplotlib (cho script) | Python 3.13.18; numpy 2.5.3, pandas 3.0.5, matplotlib 3.11.2 |
| Biến môi trường OpenMP (`OMP_PROC_BIND`, `OMP_PLACES`, `OMP_NUM_THREADS`) | Không đặt biến nào (`OMP_PROC_BIND`, `OMP_PLACES`, `OMP_NUM_THREADS`, `OMP_SCHEDULE` đều trống); số luồng truyền bằng `--threads` |
| Tiến trình nền đã tắt / chế độ hiệu năng | Như bài 2: không tắt được dịch vụ nền của máy chủ ảo. Chế độ hiệu năng: không áp dụng (máy ảo) |
| Commit/tag của mã khi đo | `bai1-v1.0` (xem mốc bàn giao bên dưới) |
| Ngày đo | 20/12/2026 (khoảng 04:17, giờ UTC+7); tag `bai1-v1.0`, commit `6cf2ac06bf2a8df48480d7023b6f5d71342d6d43` |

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
- Máy ảo 2 luồng logic: chỉ kết quả 1 và 2 luồng phản ánh khả năng mở rộng; 4 và 8 luồng là chạy quá số luồng phần cứng.
- Máy ảo dùng chung máy chủ vật lý nên có dao động: ở `n = 10^8`, thời gian bản tuần tự trải từ 104 ms đến 145 ms giữa các lần chạy (IQR 20 ms), nên speedup tính theo median có sai số cỡ vài chục phần trăm.
- Bài toán bị giới hạn bởi băng thông bộ nhớ (cường độ số học khoảng 1/8 phép toán trên byte), nên speedup tối đa phụ thuộc băng thông của máy hơn là số lõi.
