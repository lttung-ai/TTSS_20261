# P1-05 — Khảo sát sơ bộ block size và lịch OpenMP

Đo `block_simd` trên Windows 11 (build 26300), Intel Core i5-12450H, 12 luồng logic, với GCC 14.2, libgomp/OpenMP 4.5 và bản Release `-O3`. Dữ liệu sinh với seed `20261`. Lần đo này không ghim luồng và chạy `static` trước, `dynamic,1` sau.

- Kích thước vector: 100.003, 1.000.003 và 4.000.003 phần tử.
- Số luồng: 2, 4, 8. Kích thước block: 1024, 2048, 4096, 16384 phần tử.
- Mỗi cấu hình chạy 5 tiến trình. Mỗi tiến trình làm nóng 2 lần, đo phép tính 3 lần và chạy `--verify`.
- Thời gian so sánh là median của 15 mẫu `t_compute`. Đồng hồ `steady_clock` được dùng sau khi lần đo đầu với `omp_get_wtime` trên máy này trả về 0 ở một số phép tính ngắn.

## Kết quả

| Số phần tử | Tốt nhất với `static` | Median (ms) | Tốt nhất với `dynamic,1` | Median (ms) |
|---:|---|---:|---|---:|
| 100.003 | 4 luồng, block 16384 | 0,03180 | 4 luồng, block 4096 | 0,03460 |
| 1.000.003 | 8 luồng, block 16384 | 0,35140 | 8 luồng, block 16384 | 0,28090 |
| 4.000.003 | 4 luồng, block 2048 | 1,91490 | 4 luồng, block 2048 | 1,97130 |

`dynamic,1` có median thấp hơn ở 21/36 cặp cấu hình tương ứng. Hai lịch đều có cấu hình dẫn đầu tùy kích thước dữ liệu. Với 4.000.003 phần tử, cả hai lịch có median thấp nhất ở block 2048 và 4 luồng. Giữ `static` và block 2048 làm mặc định cho đến khi nhóm có phép đo chính thức trên máy đã chốt.

- [CSV từng lần đo](../results/p1_05_block_schedule_raw.csv)
- [CSV tóm tắt median và độ phân tán](../results/p1_05_block_schedule_summary.csv)

## Chạy lại

Sau khi build Release, chạy lệnh sau từ `bai1-dot-product/`. Dùng `build/dotprod.exe` trên Windows. Đổi `OMP_SCHEDULE` thành `dynamic,1` và tên đầu ra thành `dynamic_*` cho lượt thứ hai. Trong PowerShell, đặt các biến môi trường bằng `$env:OMP_SCHEDULE = 'static'` và `$env:OMP_DYNAMIC = 'FALSE'` trước khi gọi Python.

```bash
OMP_DYNAMIC=FALSE OMP_SCHEDULE=static python3 scripts/run_bench.py \
  --bin build/dotprod --variants block_simd --sizes 100003,1000003,4000003 \
  --threads 2,4,8 --blocks 1024,2048,4096,16384 --seed 20261 \
  --reps 5 --inproc-reps 3 --warmup 2 \
  --out results/static_raw.csv --summary results/static_summary.csv --env results/static_env.json
```
