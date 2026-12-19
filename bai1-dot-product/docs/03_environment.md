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
| Commit/tag của mã khi đo | `bai1-v1.0` (xem mốc bàn giao bên dưới) |
| Ngày đo | [điền] |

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
