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
| Q08 | Histogram atomic = cục bộ = tuần tự | TV2 | `ctest --test-dir build -R Q08 --output-on-failure`. So cả 256 bộ đếm trên dữ liệu đều, lệch, rỗng và ít byte với 1, 2, 4, 8 luồng. |
| Q09 | Bit offset / prefix sum đúng | TV2 | `ctest --test-dir build -R Q09 --output-on-failure`. Kiểm `pad` và `pack`, chunk cuối ngắn, offset vượt 32 bit và báo tràn 64 bit. |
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

## T2-08 — Tái lập kiểm thử với sanitizer

Commit được kiểm là `e4bd8d3437bd1f9122898cbf8e0dcd03bbc6dcad` (T2-07). Gói mã được tạo bằng `git archive` và xác nhận SHA-256 trước khi build trên máy ảo Debian 12 x86-64 với Clang 16.0.6 và LLVM OpenMP.

| Bản build | CTest | Bộ CLI | Chẩn đoán sanitizer |
|---|---:|---:|---:|
| TSan + Archer | 4/4 | 201/201 | 0 |
| ASan + UBSan, bật kiểm tra rò rỉ | 4/4 | 201/201 | 0 |

Bộ CLI dùng cấu hình mặc định của script. Ca Q16 với file 600 MiB đã được kiểm bằng bản Release ở T2-07. [Log TSan](../logs/tsan.log) · [Log ASan](../logs/asan.log)

Chạy từ `bai2-huffman/` với Clang 16, CMake, Ninja, Python 3 và các gói Debian `libomp-16-dev`, `libclang-rt-16-dev`. Tạo thư mục build riêng cho từng sanitizer.

```bash
cmake -S . -B build-tsan -G Ninja -DCMAKE_CXX_COMPILER=clang++-16 \
  -DCMAKE_BUILD_TYPE=RelWithDebInfo -DCMAKE_CXX_FLAGS=-Werror -DSANITIZE=thread
cmake --build build-tsan

cmake -S . -B build-asan -G Ninja -DCMAKE_CXX_COMPILER=clang++-16 \
  -DCMAKE_BUILD_TYPE=RelWithDebInfo -DCMAKE_CXX_FLAGS=-Werror -DSANITIZE=address
cmake --build build-asan

export OMP_DYNAMIC=FALSE OMP_NUM_THREADS=8 OMP_THREAD_LIMIT=16 OMP_WAIT_POLICY=PASSIVE
export LLVM_SYMBOLIZER_PATH=/usr/bin/llvm-symbolizer-16
(
  export OMP_TOOL=enabled OMP_TOOL_LIBRARIES=/usr/lib/llvm-16/lib/libarcher.so ARCHER_OPTIONS=verbose=1
  export TSAN_OPTIONS=ignore_noninstrumented_modules=1:halt_on_error=1:exitcode=66
  ctest --test-dir build-tsan --verbose --output-on-failure && bash scripts/run_tests.sh build-tsan
)
(
  export ASAN_OPTIONS=halt_on_error=1:detect_leaks=1
  export UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1
  ctest --test-dir build-asan --verbose --output-on-failure && bash scripts/run_tests.sh build-asan
)
```

Đối chiếu kết quả CTest, mã thoát của bộ CLI và chẩn đoán sanitizer trong log thô. Bộ CLI kiểm lịch `static` và `dynamic`, so sánh file nén tuần tự với song song ở 1, 2, 4 và 8 luồng. TSan dùng Archer để ghi nhận đồng bộ OpenMP. Tùy chọn `ignore_noninstrumented_modules=1` giới hạn kiểm tra đối với truy cập từ thư viện chưa được gắn bộ đo.

## T1-17 — Review tương thích PR #72

Phạm vi kiểm tra là bảng tra của TV1 tại `c47392ef338ccbabd4262f730d2f368c47bc4ce0` ghép với bộ giải nén theo chunk của TV2 tại `d4815a550c66ce3115f1232dd8ad956964a8f742`. Hai phía dùng cùng cấu trúc `max_len` và `entries`. Mỗi phần tử lưu độ dài ở byte cao, ký hiệu ở byte thấp và dùng `0` cho tiền tố chưa gán mã. [PR #72](https://github.com/lttung-ai/TTSS_20261/pull/72) · [T1-17](https://github.com/lttung-ai/TTSS_20261/issues/30)

- **Biên chunk.** `peek_bits()` giới hạn theo số byte của buffer được truyền vào. Bộ giải nén song song cần tính số bit còn lại theo `end` của từng chunk, bù số `0` khi tra bảng và từ chối mã có độ dài vượt phần còn lại. Ca kiểm mới dùng bảng 15 bit để kiểm cả mã một bit kết thúc đúng ở biên và mã bị cắt ở biên dù chunk kế tiếp còn dữ liệu. Hai ca đều chạy với `static` và `dynamic`. Ca hợp lệ chạy ở 1, 2, 4, 8 luồng và cấu hình mặc định. Ca lỗi chạy với 4 luồng. [Hàm `peek_bits()` trong PR](https://github.com/lttung-ai/TTSS_20261/blob/c47392ef338ccbabd4262f730d2f368c47bc4ce0/bai2-huffman/src/common/decode_table.hpp#L29) · [Test giải nén](unit_decode.cpp)
- **Điều kiện dùng chung bảng tra.** Tại commit của PR #72, `decompress_seq()` vẫn giải mã bằng `CanonDecoder`. Trước khi xác nhận đạt yêu cầu dùng chung của T1-17, cần nối bảng tra vào đường giải nén tuần tự và kiểm lại qua CLI. Kết quả đối chiếu hiện tại xác nhận tương thích với bộ giải nén theo chunk của TV2. [Đường giải nén tuần tự tại commit của PR](https://github.com/lttung-ai/TTSS_20261/blob/c47392ef338ccbabd4262f730d2f368c47bc4ce0/bai2-huffman/src/seq/seq_codec.cpp#L110)

| Kiểm tra trên Windows | Kết quả |
|---|---|
| Release với GCC 14.2 và `-Werror`, bảng tra hiện tại của TV2 | 4/4 bài CTest |
| Release với GCC 14.2 và `-Werror`, ghép bảng tra của PR #72 | 4/4 bài CTest, 11/11 ca bảng tra của TV1 và 201/201 ca CLI |
| Clang và LLVM OpenMP, bật AddressSanitizer trên test giải nén ghép PR #72 | `T2_06_decode` đạt, log không ghi lỗi truy cập bộ nhớ |

Để tái lập, chạy từ thư mục gốc trên nhánh có test hồi quy. Bản sao tạm dùng đúng ba file của PR và lấy các file còn lại từ nhánh đang kiểm thử.

```bash
git fetch origin refs/pull/72/head
review_dir=$(mktemp -d)
git archive HEAD bai2-huffman | tar -xf - -C "$review_dir"
git archive c47392ef338ccbabd4262f730d2f368c47bc4ce0 \
  bai2-huffman/src/common/decode_table.cpp bai2-huffman/src/common/decode_table.hpp \
  bai2-huffman/tests/test_decode_table.cpp | tar -xf - -C "$review_dir"
cd "$review_dir/bai2-huffman"
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS=-Werror
cmake --build build -j
OMP_NUM_THREADS=8 OMP_DYNAMIC=FALSE ctest --test-dir build --output-on-failure
c++ -std=c++17 -O2 -Wall -Wextra -Wpedantic -Werror -Isrc \
  tests/test_decode_table.cpp src/common/decode_table.cpp src/common/canonical.cpp -o build/test_decode_table
build/test_decode_table
OMP_NUM_THREADS=8 OMP_DYNAMIC=FALSE bash scripts/run_tests.sh build
```

## Ghi minh chứng
- Log của mỗi lần chạy: `tests/logs/tests_<thời gian>.log` (thư mục này không commit). Khi chốt kết quả, chép log cần thiết vào
  `results/` (ví dụ `results/tests_v1.0.log`, `results/tsan_v1.0.log`) và ghi đường dẫn vào cột "Minh chứng" của bảng kế hoạch.
- Chạy lại toàn bộ Q01–Q18 trên đúng tag `v1.0` trước khi benchmark chính thức (nhiệm vụ T2-10).

## Lưu ý
- `run_tests.sh` kiểm Q17 bằng cách đọc header theo `docs/02_format_spec.md`; nếu nhóm đổi bố cục header thì sửa phần đó.
- Q13 yêu cầu mã thoát `1` của CLI và đầu ra có sẵn giữ nguyên nội dung. Lượt sanitizer cần kiểm thêm chẩn đoán trong log thô và tệp do runtime sinh ra.
