# P1-07 — Kiểm tra tích vô hướng với sanitizer

Phiên bản mã được kiểm tra là `a7a0d521751db7bf27174d0c31bc5019a33d7e89`, sau khi tích hợp lịch `static` và `dynamic,1` vào `block_simd`. Hai lịch dùng cùng bộ test đơn vị và bộ dữ liệu mẫu của repo.

## AddressSanitizer

Chạy trên Windows x64 bằng Clang 19.1.7 (`clang-cl`), runtime ASan của Visual Studio 2022 và LLVM OpenMP. Mỗi lịch đạt 1.241 kiểm thử đơn vị và 64/64 cấu hình CLI. Kết quả CLI khớp `expected.json` trong dung sai của bài.

- [Log ASan với static](../results/p1_07_asan_static.log)
- [Log ASan với dynamic,1](../results/p1_07_asan_dynamic.log)

## ThreadSanitizer

Chạy trên Debian 12 x86-64 với Clang 16.0.6, LLVM OpenMP và Archer. CMake đã build được bản `RelWithDebInfo` với `SANITIZE=thread`. Bài kiểm xác nhận Archer đã nạp và ghi nhận đồng bộ OpenMP.

| Lịch OpenMP | Kiểm thử đơn vị | Cấu hình CLI | Mã thoát |
|---|---:|---:|---:|
| `static` | 1.241/1.241 | 64/64 | 0 |
| `dynamic,1` | 1.241/1.241 | 64/64 | 0 |

Không có cảnh báo TSan trong hai lượt hoàn tất. Lượt chạy Linux đầu tiên dừng ở lỗi lệnh CPU khi khởi động chương trình đã gắn TSan. Hai lượt trên chạy lại với CPU `max` của QEMU và cùng phiên bản mã. Lỗi khởi động lượt đầu thuộc môi trường mô phỏng.

[Log TSan của cả hai lịch](../results/p1_07_tsan.log)

## Chạy lại trên Linux

Chạy từ thư mục `bai1-dot-product/`. Với Debian 12, dùng Clang 16 cùng các gói `libclang-rt-16-dev` và `libomp-16-dev`. Bản TSan dùng Archer để ghi nhận đồng bộ của OpenMP. Tùy chọn `ignore_noninstrumented_modules=1` loại khỏi báo cáo các truy cập từ thư viện không được gắn bộ đo. Mã của Bài 1 vẫn được biên dịch với TSan. [Tài liệu LLVM Archer](https://openmp.llvm.org/doxygen/dir_d25e7fcf0ab543d5b35a958546f34a9d.html)

```bash
cmake -S . -B build-tsan -G Ninja -DCMAKE_CXX_COMPILER=clang++-16 \
  -DCMAKE_BUILD_TYPE=RelWithDebInfo -DSANITIZE=thread
cmake --build build-tsan

export OMP_DYNAMIC=FALSE OMP_NUM_THREADS=8 OMP_THREAD_LIMIT=16
export OMP_TOOL=enabled OMP_TOOL_LIBRARIES=/usr/lib/llvm-16/lib/libarcher.so
export ARCHER_OPTIONS=verbose=1
export TSAN_OPTIONS=ignore_noninstrumented_modules=1:halt_on_error=1:exitcode=66
OMP_SCHEDULE=static bash scripts/run_tests.sh build-tsan
OMP_SCHEDULE=dynamic,1 bash scripts/run_tests.sh build-tsan
```

Để chạy ASan trên Linux, tạo thư mục build riêng với `-DSANITIZE=address`, rồi chạy cùng script kiểm thử với hai giá trị `OMP_SCHEDULE`.
