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

Tag `bai1-v1.0` xác định phiên bản để TV3 chạy benchmark chính thức. Kiểm tra mã commit bằng `git rev-parse 'bai1-v1.0^{commit}'` và dùng `--require-tag bai1-v1.0` khi chạy `scripts/run_bench.py`. Script kiểm tra phiên bản và cây làm việc trước khi đo.

Build `Release` mới trên máy đo. Ghi cấu hình máy và ngày đo vào bảng sau khi thu thập thông tin thực tế. Kết quả kiểm thử đóng băng và số liệu khảo sát P1-05 phục vụ hai việc khác nhau. Số liệu benchmark chính thức do TV3 chạy trên tag đã chốt.

## Giới hạn đã biết
- [điền: ví dụ laptop giảm xung khi nóng, số lõi ít, ...]
