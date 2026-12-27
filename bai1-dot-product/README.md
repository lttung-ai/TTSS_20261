# Bài 1 — Tích vô hướng của 2 vector (bài chung)

C++17 + OpenMP. Bốn biến thể đã kiểm và đo là `seq`, `omp` (reduction), `simd` và `block_simd`.
Mọi lệnh dưới đây chạy **trong thư mục `bai1-dot-product/`**: `cd bai1-dot-product`.

Để tái lập từ gốc kho bằng Docker trên tag `bai1-v1.0`, xem [hướng dẫn TV3](../docs/tv3/day4/README.md#chạy-nhanh-từ-checkout-sạch).

> Ma trận chính trên `bai1-v1.0` có 240 lượt đo. Cấu hình, kết quả và giới hạn phép đo được ghi trong [báo cáo thực nghiệm](deliverables/report/04_results.md).

Tài liệu: [docs/00_scope.md](docs/00_scope.md) · [docs/01_pcam.md](docs/01_pcam.md) ·
[docs/02_variants_accuracy.md](docs/02_variants_accuracy.md) · [docs/03_environment.md](docs/03_environment.md) · [tests/README.md](tests/README.md)

## Build
```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j
# tạo: build/dotprod (CLI), build/test_dotprod (test đơn vị)
```
Yêu cầu: `g++` ≥ 9 (hoặc `clang++` + `libomp`) hỗ trợ C++17/OpenMP, `cmake` ≥ 3.16, `python3` ≥ 3.9 (+ `pip install -r ../requirements.txt`).
Bản sanitizer (chỉ để kiểm đúng, không dùng đo thời gian): thêm `-DSANITIZE=thread` hoặc `-DSANITIZE=address`.

## Chạy
```bash
build/dotprod --variant seq --n 10000000 --verify
build/dotprod --variant block_simd --n 10000000 --threads 8 --block 4096 --reps 5 --warmup 1 --verify --timing-csv /tmp/t.csv
build/dotprod --variant omp --in-a data/sample/uniform_1000_a.txt --in-b data/sample/uniform_1000_b.txt
```
| Tham số | Ý nghĩa | Mặc định |
|---|---|---|
| `--variant seq\|omp\|simd\|block_simd` | biến thể | `seq` |
| `--n N` | số phần tử mỗi vector (vector sinh tất định) | bắt buộc nếu không có `--in-a/--in-b` |
| `--in-a F --in-b F` | đọc vector từ file (mỗi dòng một số) | — |
| `--threads T` | số thread OpenMP (`seq` luôn 1) | số lõi logic |
| `--block B` | số phần tử mỗi block của `block_simd` (0 = dùng 2048 như mã cũ) | `0` |
| `--seed S` | hạt giống sinh vector | `1` |
| `--warmup W` / `--reps R` | số lần chạy nóng (không đo) / số lần đo trong tiến trình | `1` / `1` |
| `--verify` | so với đáp án tham chiếu (long double, cộng bù); mã thoát 3 nếu sai | tắt |
| `--timing-csv FILE` | thêm mỗi lần đo một dòng (`t_init, t_io_read, t_compute, t_total, result`) | tắt |

## Dữ liệu
- Dữ liệu lớn: không cần file, chương trình tự sinh vector tất định theo `--n`, `--seed` (cùng dữ liệu với mọi số thread).
- Dữ liệu mẫu nhỏ: `python3 scripts/gen_vectors.py` → `data/sample/*.txt` + `expected.json` (đáp án `math.fsum`). **Các tệp này nên được commit** (đề yêu cầu dữ liệu mẫu nhỏ).

## Kiểm thử
```bash
scripts/run_tests.sh build
```

## Benchmark và biểu đồ
```bash
git checkout bai1-v1.0         # chỉ đo trên mã đã đóng băng
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j
python3 scripts/run_bench.py --bin build/dotprod --sizes 1000000,10000000,100000000 --threads 1,2,4,8 \
    --reps 5 --require-tag bai1-v1.0 --out results/bench_raw.csv --summary results/bench_summary.csv --env results/env.json
python3 scripts/plot.py --summary results/bench_summary.csv --out results/figures
```
`n = 10⁸` cần khoảng 1,6 GB RAM cho hai vector. Khi đo trên máy khác, chọn cỡ lớn vượt xa cache và vừa RAM.
Mỗi cấu hình chạy ≥ 5 lần; báo median, min–max, IQR, độ lệch chuẩn; thêm GFLOPS và băng thông hiệu dụng.

Kết quả đã bàn giao gồm [CSV thô, thống kê và hình](results/day2/) cùng [60 lượt kiểm độ ổn định](results/day2/stability_recheck/) ở hai cỡ nhỏ. Hai nhóm số liệu có `env.json` theo cỡ đầu vào. [Môi trường đo](docs/03_environment.md)

## Cấu trúc
```
src/         main.cpp (CLI), timer.hpp, lib/{dot_product,random_generator,reference}.{h,cpp}
tests/       test_dotprod.cpp, README.md (ánh xạ kiểm thử)
scripts/     gen_vectors.py, run_tests.sh, run_bench.py, plot.py
data/sample/ dữ liệu mẫu nhỏ (+ expected.json)
results/     CSV/JSON kết quả thật, env.json, figures/
docs/        00_scope, 01_pcam, 02_variants_accuracy, 03_environment
deliverables/ report/, slides/
```

## Tương thích với mã cũ

CLI nhận kích thước và số luồng qua `--n` và `--threads`. Với file vector do chương trình cũ tạo, dùng `--in-a` và `--in-b`. Bộ đọc hỗ trợ BOM UTF-8 ở đầu file.
