# Bài 2 — Chủ đề 11: Nén Huffman song song (OpenMP)

Đề riêng của nhóm (A2) trong đồ án môn **Lập trình tính toán song song** (2026-1) — **Chủ đề 11: Nén dữ liệu dùng mã hóa Huffman**.
Mọi lệnh dưới đây chạy **trong thư mục `bai2-huffman/`**: `cd bai2-huffman`. Bài chung (tích vô hướng) ở `../bai1-dot-product/`.
Cài đặt C++17 gồm bản **tuần tự** và bản **song song OpenMP**, kèm bộ kiểm thử, script benchmark và script vẽ biểu đồ.

[Hướng dẫn TV3](../docs/tv3/day4/README.md) có lệnh tái lập trên `v0.2` và quy trình đo chính thức sau bàn giao `v1.0`.

> Trạng thái: **khung ban đầu** — các hàm lõi còn là `TODO`. Kết quả benchmark, biểu đồ, môi trường thực nghiệm
> chỉ được điền sau khi nhóm **tự chạy thật**. Không có số liệu nào trong kho này được tạo hộ.

## Nhóm

| Vai trò | Thành viên | GitHub | Phụ trách chính |
|---|---|---|---|
| TV1 (trưởng nhóm) | Lê Thanh Tùng (20227162) | [@lttung-ai](https://github.com/lttung-ai) | Lõi thuật toán, bản tuần tự, kho Git, báo cáo |
| TV2 | Dương Thế Tùng (20227034) | [@TungDT256](https://github.com/TungDT256) | Song song hóa OpenMP: histogram, mã hóa, giải nén |
| TV3 | Trần Thanh Tùng (20227165) | [@TrTung208](https://github.com/TrTung208) | Kiểm thử, benchmark, biểu đồ, README, AI_USAGE |

Chi tiết đóng góp: [../CONTRIBUTIONS.md](../CONTRIBUTIONS.md). Khai báo dùng AI: [../AI_USAGE.md](../AI_USAGE.md).
Nguồn/giấy phép bên ngoài: [../THIRD_PARTY.md](../THIRD_PARTY.md). Quy ước làm việc: [../CONTRIBUTING.md](../CONTRIBUTING.md).

## Yêu cầu

- Linux (khuyến nghị Ubuntu 22.04+), `g++` ≥ 9 hỗ trợ C++17 và OpenMP (hoặc `clang++` kèm `libomp`)
- `cmake` ≥ 3.16, `make`
- `python3` ≥ 3.9 và `pip install -r ../requirements.txt` (chỉ cho `scripts/`)
- `sha256sum` (có sẵn trong coreutils)
- Tùy chọn: `gh` (GitHub CLI) để tạo issue/milestone/label tự động

## Build

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j
# kết quả: build/huffman
```

Bản có sanitizer (để kiểm race condition / rò rỉ bộ nhớ; chỉ dùng cho kiểm thử, không dùng để đo thời gian):

```bash
cmake -S . -B build-tsan -DCMAKE_BUILD_TYPE=RelWithDebInfo -DSANITIZE=thread  && cmake --build build-tsan -j
cmake -S . -B build-asan -DCMAKE_BUILD_TYPE=RelWithDebInfo -DSANITIZE=address && cmake --build build-asan -j
```

## Dùng chương trình

```bash
build/huffman compress   --mode seq --in data/sample/x.bin --out x.huf
build/huffman decompress --mode seq --in x.huf --out x.dec

build/huffman compress   --mode par --threads 8 --chunk 1048576 --schedule static --in x.bin --out x.huf
build/huffman decompress --mode par --threads 8 --in x.huf --out x.dec
```

| Tham số | Ý nghĩa | Mặc định |
|---|---|---|
| `--mode seq\|par` | bản tuần tự / song song | `seq` |
| `--threads N` | số thread OpenMP (chỉ `par`) | số lõi logic |
| `--chunk BYTES` | kích thước chunk khi nén. Khi giải nén, kích thước lấy từ header. | `1048576` |
| `--schedule static\|dynamic` | lịch OpenMP cho các pha tính kích thước bit, mã hóa và giải mã theo chunk | `static` |
| `--boundary pad` | đệm bit 0 để mỗi chunk bắt đầu ở ranh giới byte | `pad` |
| `--timing-csv FILE` | thêm 1 dòng thời gian theo pha vào FILE | tắt |

Định dạng file nén: [docs/02_format_spec.md](docs/02_format_spec.md).

## Sinh dữ liệu

```bash
python3 scripts/gen_data.py --samples                       # dữ liệu mẫu nhỏ vào data/sample/ (được commit)
python3 scripts/gen_data.py --type text   --size 100MB --out data/generated/text_100MB.bin
python3 scripts/gen_data.py --type random --size 1GB   --out data/generated/random_1GB.bin
```

Bốn loại dữ liệu: `text`, `random`, `skewed` (phân phối lệch mạnh), `binary`. Có hạt giống (`--seed`) nên sinh lại được.
Dữ liệu lớn **không** commit; chỉ commit script sinh. Nếu dùng bộ dữ liệu công khai, ghi nguồn và giấy phép trong [../THIRD_PARTY.md](../THIRD_PARTY.md).

## Kiểm thử

```bash
scripts/run_tests.sh build            # round-trip, trường hợp biên, seq = par, file nén hỏng
scripts/run_tests.sh build --big      # thêm Q16 (file ≥ 600 MB, cần ~1.5 GB đĩa trống)
```

Log nằm ở `tests/logs/` (không commit; chép log đạt vào `results/` hoặc `docs/` khi dùng làm minh chứng).
Ánh xạ Q01–Q18: [tests/README.md](tests/README.md).

## Benchmark và biểu đồ

Benchmark chính thức **chỉ chạy trên mã đã đóng băng (tag `v1.0`)**, trên một máy cố định.

```bash
git checkout v1.0
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j

python3 scripts/run_bench.py --bin build/huffman --data-dir data/generated \
    --threads 1,2,4,8 --chunks 1048576 --reps 5 --require-tag v1.0 \
    --out results/bench_raw.csv --summary results/bench_summary.csv --env results/env.json

python3 scripts/plot.py --summary results/bench_summary.csv --out results/figures
```

Mỗi cấu hình chạy ≥ 5 lần; báo median, min–max, IQR, độ lệch chuẩn. Môi trường (CPU, lõi, RAM, OS, compiler, cờ, thư viện)
ghi ở [docs/04_environment.md](docs/04_environment.md) và `results/env.json`.

## Cấu trúc kho

```
src/        main.cpp, common/ (định dạng, canonical code, bảng tra), seq/, par/, timer.hpp
tests/      mô tả Q01–Q18 (script chạy ở scripts/run_tests.sh)
scripts/    gen_data.py, run_tests.sh, run_bench.py, plot.py
docs/       00_scope, 01_pcam, 02_format_spec, 03_parallel_notes, 04_environment
data/       sample/ (dữ liệu mẫu nhỏ), generated/ (không commit)
results/    CSV/JSON kết quả thật, env.json, figures/
deliverables/  report/, slides/
```

## Tái lập từ máy sạch (checklist)

1. `git clone <url> && cd <tên-kho>/bai2-huffman`
2. Cài phụ thuộc như mục *Yêu cầu*
3. Build (mục *Build*)
4. `python3 scripts/gen_data.py --samples` rồi `scripts/run_tests.sh build`
5. Benchmark nhỏ để kiểm script: `python3 scripts/run_bench.py --bin build/huffman --data-dir data/sample --threads 1,2 --reps 5 --out /tmp/b.csv --summary /tmp/s.csv --env /tmp/e.json`

## Giấy phép

MIT — xem [../LICENSE](../LICENSE) (nhóm có thể đổi nếu giảng viên yêu cầu).
