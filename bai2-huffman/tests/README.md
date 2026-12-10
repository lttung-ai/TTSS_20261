# Ánh xạ Q01–Q18 (bảng kế hoạch, sheet `Kiem_thu`)

Bộ test tự động nằm ở `scripts/run_tests.sh` (chạy được sau khi có CLI). Cột "Cách kiểm" cho biết test được chạy ở đâu;
mục có ⚠ **chưa** được script bao phủ — nhóm phải tự bổ sung (đừng đánh dấu PASS khi chưa kiểm).

| Q | Nội dung | Phụ trách | Cách kiểm |
|---|---|---|---|
| Q01 | Round-trip, so SHA-256 | TV3 | `run_tests.sh` (mọi file thử, seq và par, nhiều chunk/thread) + `run_bench.py` (tự kiểm SHA-256 mỗi cấu hình) |
| Q02 | File rỗng | TV3 | `run_tests.sh` (`Q01_empty.bin`) |
| Q03 | File 1 byte | TV3 | `run_tests.sh` (`Q02_one_byte.bin`) |
| Q04 | Chỉ 1 loại ký tự | TV3 | `run_tests.sh` (`Q03_single_symbol.bin`) |
| Q05 | Nhỏ hơn 1 chunk / không chia hết chunk | TV3 | `run_tests.sh` (`Q05_lt_chunk`, `Q06_not_multiple`, nhiều chunk size) |
| Q06 | Đủ 256 giá trị byte | TV3 | `run_tests.sh` (`Q06_all256.bin`) |
| Q07 | song song = tuần tự, 1/2/4/8 thread | TV3 | `run_tests.sh` (round-trip + so sánh `cmp` file nén seq/par) |
| Q08 | Histogram atomic = cục bộ = tuần tự | TV2 | `ctest --test-dir build -R Q08 --output-on-failure`. So cả 256 bộ đếm trên dữ liệu đều, lệch, rỗng và ít byte với 1, 2, 4, 8 luồng. |
| Q09 | Bit offset / prefix sum đúng | TV2 | `ctest --test-dir build -R Q09 --output-on-failure`. Kiểm `pad` và `pack`, chunk cuối ngắn, offset vượt 32 bit và báo tràn 64 bit. |
| Q10 | Tất định | TV3 | `run_tests.sh` (chạy lặp 5 lần + so seq/par); bổ sung chạy lặp nhiều số thread |
| Q11 | ThreadSanitizer sạch | TV2 | Build `-DSANITIZE=thread` rồi `scripts/run_tests.sh build-tsan`; lưu log làm minh chứng |
| Q12 | AddressSanitizer/Valgrind sạch | TV2 | Build `-DSANITIZE=address` rồi `scripts/run_tests.sh build-asan`; có thể thêm `valgrind` |
| Q13 | File nén hỏng báo lỗi, không crash | TV1 | `run_tests.sh` (magic sai, sửa byte header, cắt header, cắt payload, file rỗng) |
| Q14 | Benchmark ≥3 kích thước, ≥5 lần, median + min–max/IQR/độ lệch chuẩn | TV3 | `run_bench.py` → `results/bench_summary.csv` (kiểm số dòng `n` ≥ 5 và ≥ 3 kích thước) |
| Q15 | Môi trường ghi đủ | TV3 | `results/env.json` (tự sinh) + `docs/04_environment.md` (điền tay, đối chiếu) |
| Q16 | File lớn ≥ 600 MB (offset 64-bit) | TV3 | `run_tests.sh build --big` |
| Q17 | Giới hạn độ dài mã (cây Fibonacci) | TV3 | `run_tests.sh` (round-trip `Q17_fibonacci.bin` + kiểm header: độ dài mã ≤ 15) |
| Q18 | Nhiều chunk size; thread > số chunk | TV3 | `run_tests.sh` (`Q18_few_chunks.bin`, chunk 1024, 8 thread; nhiều chunk size) |

## Test riêng cho header và CRC (T1-04, T1-06)
`tests/test_format.cpp` kiểm CRC32 (vector chuẩn `123456789` cho 0xCBF43926), vị trí các trường header (max_code_len ở byte 36, độ dài mã từ byte 37), đọc lại đúng các trường, và việc từ chối file hỏng (sai magic, sai version, sửa 1 byte header, sửa CRC, header bị cắt, file rỗng, `num_chunks` quá lớn).
```bash
g++ -std=c++17 -O2 -Wall -Wextra -Isrc tests/test_format.cpp src/common/format.cpp -o /tmp/tf && /tmp/tf
```

## Test riêng cho T1-05 (dựng mã canonical)
`tests/test_canonical.cpp` kiểm `build_code_lengths` và `assign_canonical`: rỗng, 1–2 ký hiệu, 256 ký hiệu đều, tần suất Fibonacci (cây sâu hơn 15), 50 phân phối ngẫu nhiên (Kraft bằng 1, không mã nào là tiền tố của mã khác, tất định), ví dụ canonical biết trước.
```bash
g++ -std=c++17 -O2 -Isrc tests/test_canonical.cpp src/common/canonical.cpp -o /tmp/tc && /tmp/tc
```

## Ghi minh chứng
- Log của mỗi lần chạy: `tests/logs/tests_<thời gian>.log` (thư mục này không commit). Khi chốt kết quả, chép log cần thiết vào
  `results/` (ví dụ `results/tests_v1.0.log`, `results/tsan_v1.0.log`) và ghi đường dẫn vào cột "Minh chứng" của bảng kế hoạch.
- Chạy lại toàn bộ Q01–Q18 trên đúng tag `v1.0` trước khi benchmark chính thức (nhiệm vụ T2-10).

## Lưu ý
- `run_tests.sh` kiểm Q17 bằng cách đọc header theo `docs/02_format_spec.md`; nếu nhóm đổi bố cục header thì sửa phần đó.
- Q13 coi "báo lỗi" là mã thoát 1..127; mã ≥ 128 nghĩa là chương trình bị tín hiệu (crash) → FAIL.
