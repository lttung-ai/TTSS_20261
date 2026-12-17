# Ánh xạ Q01–Q18 (bảng kế hoạch, sheet `Kiem_thu`)

Bộ CLI nằm ở `scripts/run_tests.sh`. Sau khi build với `BUILD_TESTING=ON` (mặc định), chạy `ctest --test-dir build --output-on-failure` để kiểm header, mã chuẩn tắc, bảng tra, histogram, offset, mã hóa và giải mã theo chunk.

| Q | Nội dung | Phụ trách | Cách kiểm |
|---|---|---|---|
| Q01 | Round-trip, so SHA-256 | TV3 | `run_tests.sh` (mọi file thử, seq và par, nhiều chunk/thread) + `run_bench.py` (tự kiểm SHA-256 mỗi cấu hình) |
| Q02 | File rỗng | TV3 | `run_tests.sh` (`Q01_empty.bin`) |
| Q03 | File 1 byte | TV3 | `run_tests.sh` (`Q02_one_byte.bin`) |
| Q04 | Chỉ 1 loại ký tự | TV3 | `run_tests.sh` (`Q03_single_symbol.bin`) |
| Q05 | Nhỏ hơn 1 chunk / không chia hết chunk | TV3 | `run_tests.sh` (`Q05_lt_chunk`, `Q06_not_multiple`, nhiều chunk size) |
| Q06 | Đủ 256 giá trị byte | TV3 | `run_tests.sh` (`Q06_all256.bin`) |
| Q07 | song song = tuần tự, 1/2/4/8 thread | TV3 | `run_tests.sh` (round-trip + so sánh `cmp` file nén seq/par) |
| Q08 | Histogram atomic = cục bộ = tuần tự | TV2 | CTest `Q08_histogram` đối chiếu cả ba cách đếm. |
| Q09 | Bit offset / prefix sum đúng | TV2 | CTest `Q09_offsets` kiểm kích thước bit, offset và trường hợp tràn. |
| Q10 | Tất định | TV3 | `run_tests.sh` (chạy lặp 5 lần + so seq/par); bổ sung chạy lặp nhiều số thread |
| Q11 | ThreadSanitizer sạch | TV2 | Build `-DSANITIZE=thread` rồi `scripts/run_tests.sh build-tsan`; lưu log làm minh chứng |
| Q12 | AddressSanitizer/Valgrind sạch | TV2 | Build `-DSANITIZE=address` rồi `scripts/run_tests.sh build-asan`; có thể thêm `valgrind` |
| Q13 | File nén hỏng báo lỗi, không crash | TV1 | `run_tests.sh` kiểm magic sai, CRC sai, header/payload bị cắt, đầu vào 0 byte, bit đệm cuối khác 0 và payload thừa với dữ liệu gốc rỗng ở `seq`, `par static`, `par dynamic`. |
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

## Hồi quy Q13 cho T2-10

Chạy `bash scripts/run_tests.sh build` từ `bai2-huffman/` sau khi build. Hai ca dưới đây dùng chung phép kiểm mã thoát `1` và giữ nguyên tệp đầu ra đã có. Runner kiểm cả `seq`, `par static` và `par dynamic`. Dùng `--seq-only` để kiểm riêng đường tuần tự.

| Tên trong log | Dữ liệu thử |
|---|---|
| `nonzero_tail_padding` | Nén `BAACA` với chunk 2 byte. Đổi bit đệm thấp nhất của byte cuối từ 0 thành 1. |
| `empty_with_payload` | Nén đầu vào rỗng. Nối một byte `00` sau header dù kích thước gốc và số chunk đều bằng 0. |

Trên ứng viên `fee1c9e` của PR #75, Q13 đạt 19/21 lượt. Cả hai ca mới đạt ở cả hai lịch `par`. Với `seq`, cả hai trả mã `0` và thay đổi tệp đầu ra. Các mẫu nén hợp lệ trước khi sửa byte đều giải nén đúng ở cả ba chế độ. [PR #75](https://github.com/lttung-ai/TTSS_20261/pull/75) · [Đặc tả HUFP](../docs/02_format_spec.md#5-payload-và-byte-biên-giữa-hai-chunk) · [T2-10](https://github.com/lttung-ai/TTSS_20261/issues/40)

## Ghi minh chứng
- Log của mỗi lần chạy: `tests/logs/tests_<thời gian>.log` (thư mục này không commit). Khi chốt kết quả, chép log cần thiết vào
  `results/` (ví dụ `results/tests_v1.0.log`, `results/tsan_v1.0.log`) và ghi đường dẫn vào cột "Minh chứng" của bảng kế hoạch.
- Chạy lại toàn bộ Q01–Q18 trên đúng tag `v1.0` trước khi benchmark chính thức (nhiệm vụ T2-10).

## Lưu ý
- `run_tests.sh` kiểm Q17 bằng cách đọc header theo `docs/02_format_spec.md`; nếu nhóm đổi bố cục header thì sửa phần đó.
- Q13 yêu cầu mã thoát `1` của CLI và đầu ra có sẵn giữ nguyên nội dung. Lượt sanitizer cần kiểm thêm chẩn đoán trong log thô và tệp do runtime sinh ra.
