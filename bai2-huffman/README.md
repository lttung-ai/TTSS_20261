# Bài 2 — Chủ đề 11: Nén Huffman song song (OpenMP)

Đề riêng của nhóm (A2) trong đồ án môn **Lập trình tính toán song song** (2026-1) — **Chủ đề 11: Nén dữ liệu dùng mã hóa Huffman**.
Mọi lệnh dưới đây chạy **trong thư mục `bai2-huffman/`**: `cd bai2-huffman`. Bài chung (tích vô hướng) ở `../bai1-dot-product/`.
Cài đặt C++17 gồm bản **tuần tự** và bản **song song OpenMP**, kèm bộ kiểm thử, script benchmark và script vẽ biểu đồ.

[Hướng dẫn tái lập](../docs/tv3/day4/README.md) dùng tag `v1.0` (`9c67da4`) cho bản phát hành. [Báo cáo thực nghiệm](deliverables/report/04_results.md) dẫn tới CSV, môi trường đo, biểu đồ và giới hạn.

> Ma trận chính trên `v1.0` có 720 lượt đo. Khảo sát chunk và lịch OpenMP có 320 lượt đo.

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
python3 scripts/gen_data.py --type random --size 256KB --seed 1 --out build/demo/random_256KiB.bin
build/huffman compress   --mode seq --in build/demo/random_256KiB.bin --out build/demo/seq.huf
build/huffman decompress --mode seq --in build/demo/seq.huf --out build/demo/seq.dec

build/huffman compress   --mode par --threads 4 --chunk 65536 --schedule static \
    --in build/demo/random_256KiB.bin --out build/demo/par.huf
build/huffman decompress --mode par --threads 4 --schedule static \
    --in build/demo/par.huf --out build/demo/par.dec
cmp build/demo/random_256KiB.bin build/demo/seq.dec
cmp build/demo/random_256KiB.bin build/demo/par.dec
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
python3 scripts/gen_data.py --type random --size 256KB --seed 1 --out build/demo/random_256KiB.bin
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

Ví dụ dưới đây đo nhỏ để kiểm quy trình. Dùng clone sạch ở tag `v1.0`. Chạy phần **Build** và sinh `build/demo/random_256KiB.bin` như ở trên trước khi đo.

```bash
OMP_DYNAMIC=FALSE OMP_PROC_BIND=close OMP_PLACES=cores \
    python3 scripts/run_bench.py --bin build/huffman --files build/demo/random_256KiB.bin \
    --threads 1,2 --chunks 65536 --schedules static --reps 5 --require-tag v1.0 \
    --out build/demo/raw.csv --summary build/demo/summary.csv --env build/demo/env.json

python3 scripts/plot.py --summary build/demo/summary.csv --out build/demo/figures
```

Ví dụ ghi 30 dòng đo, 6 dòng thống kê và 7 hình. CSV ghi median, min–max, IQR và độ lệch chuẩn. [Quy trình đo chính thức](../docs/tv3/day4/README.md#đo-lại-ma-trận-đầy-đủ-trên-máy-đã-chốt) dùng máy cố định của nhóm và đúng tag. [Pilot v0.2](results/day2/pilot/) và [CSV, env, biểu đồ v1.0](results/day3/official_report/) đã được lưu theo phiên bản.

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

Dùng [lệnh Docker từ checkout sạch](../docs/tv3/day4/README.md#chạy-nhanh-từ-checkout-sạch) để build, chạy test, sinh mẫu, benchmark nhỏ và vẽ biểu đồ. Các tệp thử trong `build/` giữ checkout sạch để `--require-tag` xác nhận đúng nguồn.

## Giấy phép

MIT — xem [../LICENSE](../LICENSE) (nhóm có thể đổi nếu giảng viên yêu cầu).
