# TV3 — kết quả ngày 2

Cập nhật 2026-12-16T16:21:25+07:00. Máy Mac M3 Pro/Docker của ngày 1 được người dùng chọn làm máy cố định cho cả hai bài. Kết quả kỹ thuật đã chạy; review của TV1/TV2 chưa được tự xác nhận.

**Kiểm lại theo review 19/12:** ASan/UBSan và TSan/Archer đạt trên `v0.2`. Runner lưu log thô CLI và kiểm cả chẩn đoán có thể ẩn sau PASS của Q13. CTest xác nhận Archer đã nạp. [Minh chứng](evidence/sanitizer_rechecks/2026-12-19T19-59-23+07-00/sanitizers.json)

## Kiểm thử trên Huffman v0.2

SHA nguồn `e4bd8d3437bd1f9122898cbf8e0dcd03bbc6dcad`; clone sạch, Release GCC 12.2.0. [Manifest kiểm chứng](evidence/verification.json).

| Nội dung | Kết quả |
|---|---|
| CTest histogram, offsets, encode, decode | 4/4 PASS |
| Bộ CLI seq/par, chunk và schedule | 201 PASS, 0 FAIL |
| Tất định, 3 file × 2 schedule × 4 thread × 5 lần | 120 PASS, file nén khớp seq từng byte |
| File hỏng, seq/par static/par dynamic | 15 PASS, mã lỗi hợp lệ và giữ nguyên output cũ |
| Q16, 600 MiB | 3 cấu hình PASS; SHA giải nén khớp; payload_bits = 5.033.164.800, offset cuối = 5.024.776.192 > 2³² |
| ASan + UBSan, Clang/LLVM OpenMP | PASS |
| TSan + Archer | PASS |

Sanitizer được chạy riêng trước benchmark, với log tại `evidence/asan/` và `evidence/tsan/`. Log cũ của TV2 được lưu riêng tại `evidence/upstream/`, ghi đúng SHA đã kiểm, không nhận là kết quả tự chạy của TV3. TSan dùng `ignore_noninstrumented_modules=1` và Archer; kết luận chỉ áp dụng mã/ca được instrument và kiểm thực tế.

## Benchmark bài 1 trên bai1-v1.0

Đúng SHA `6cf2ac06bf2a8df48480d7023b6f5d71342d6d43`, Release không sanitizer, thread [1, 2, 4, 8, 11], block=4096, warmup=1, 5 tiến trình độc lập/cấu hình và `--verify` cho từng tiến trình. Tổng 240 dòng thô, 48 cấu hình, đủ 3 kích thước. Đo theo từng kích thước để giữ kết quả khi một đợt sau lỗi; cảnh báo của runner về 1 kích thước chỉ áp dụng mỗi shard. Bộ ghép đã kiểm đủ ma trận 3 kích thước.

| n | Biến thể nhanh nhất trong ma trận | Thread | Seq compute (s) | Par compute (s) | Speedup | IQR/median par |
|---|---|---|---|---|---|---|
| 1,000,000 | simd | 4 | 0.00111592 | 0.000148708 | 7.504 | 50.7% |
| 10,000,000 | simd | 4 | 0.0110662 | 0.00156362 | 7.077 | 40.2% |
| 100,000,000 | block_simd | 4 | 0.105302 | 0.0138678 | 7.593 | 0.5% |

Số "nhanh nhất" chỉ chọn trong ma trận đã đo, không chứng minh tối ưu toàn cục. [CSV thô](../../../bai1-dot-product/results/day2/raw.csv), [summary](../../../bai1-dot-product/results/day2/summary.csv), [biểu đồ](../../../bai1-dot-product/results/day2/figures/). Speedup dùng compute, efficiency = speedup/thread. Các biến thể SIMD/reduction khác cách thực hiện baseline seq; speedup/thread > 1 có thể bao gồm lợi ích vector hóa, không chỉ tăng số thread. Không suy ra băng thông RAM vật lý từ băng thông hiệu dụng.

Hai cấu hình nhanh nhất ở cỡ nhỏ có IQR/median ban đầu trên 20%, nên được kiểm tra bổ sung sau khi xem ma trận: giữ warmup=1, đo lại seq và cấu hình đã chọn bằng 15 tiến trình/cấu hình. Đây là phép chẩn đoán sau đo, giữ riêng toàn bộ 60 mẫu bổ sung; không thay mẫu hoặc biểu đồ của ma trận chính.

| n | Cấu hình kiểm lại | Thread | Speedup trong đợt kiểm lại | IQR/median par |
|---|---|---|---|---|
| 1,000,000 | simd | 4 | 7.438 | 16.4% |
| 10,000,000 | simd | 4 | 6.998 | 2.7% |

Độ phân tán giảm trong đợt kiểm lại nhưng chưa chứng minh máy không còn nhiễu. [Mẫu bổ sung](../../../bai1-dot-product/results/day2/stability_recheck/), [quy tắc và kiểm chứng](evidence/stability_recheck.json).


## Benchmark thử Huffman, không phải số liệu chính thức

Tag v0.2; text 10 MiB và random 100 MiB, static/dynamic, chunk 1 MiB, pad, seq và par (gồm 1 thread), 5 lần mỗi cấu hình. Tổng 240 dòng thô; từng shard có env/tag/hash/validation riêng. [CSV và biểu đồ pilot](../../../bai2-huffman/results/day2/pilot/).

| File | Schedule | Thao tác | Thread nhanh nhất | Speedup tổng | IQR/median par |
|---|---|---|---|---|---|
| text_10MiB.bin | static | compress | 11 | 2.704 | 1.5% |
| text_10MiB.bin | static | decompress | 11 | 4.190 | 2.2% |
| random_100MiB.bin | static | compress | 11 | 3.093 | 12.0% |
| random_100MiB.bin | static | decompress | 11 | 5.256 | 8.7% |
| text_10MiB.bin | dynamic | compress | 11 | 2.873 | 1.4% |
| text_10MiB.bin | dynamic | decompress | 11 | 4.783 | 4.5% |
| random_100MiB.bin | dynamic | compress | 11 | 2.546 | 10.8% |
| random_100MiB.bin | dynamic | decompress | 11 | 5.593 | 1.3% |

Mỗi nhóm có baseline seq riêng; không trộn baseline trùng schedule. Throughput dùng byte gốc / t_total, MB/s thập phân; kích thước file ghi MiB. Seq giải mã từng bit còn par dùng lookup tại tag này, nên chênh lệch seq/par 1 thread phải được xem cùng scaling theo thread. I/O và tạo bảng là các phần tuần tự cần xem ở CSV pha, không tự quy mọi bão hòa cho RAM. File text 10 MiB với chunk 1 MiB chỉ có 10 chunk, nên 11 thread không thể cùng có việc trong pha theo chunk; đây là điểm cần TV2 lưu ý khi tối ưu/khảo sát ngày 3.

## Đối chiếu thống kê độc lập

Ví dụ `bai1 seq n=1000000 threads=1`: 5 thời gian compute đã sắp = `[0.001045416, 0.001066583, 0.001115917, 0.001120791, 0.001140709]` giây; median là phần tử thứ 3 = 0.001115917; min–max = 0.001045416–0.001140709; Q1 = 0.001066583, Q3 = 0.001120791, IQR = 5.4208e-05. Validator độc lập cũng tính lại sample std, median và các chỉ số của mọi cấu hình; từ chối thiếu/lặp rep, NaN/Inf, số âm, summary sai và giải nén chưa verified.

Runner gốc kiểm SHA-256 ở mỗi lượt giải nén từ file compress cuối cùng. Không diễn giải các cột verified trống của lượt compress là đã kiểm độc lập từng file nén; kiểm tính tất định được thực hiện riêng ở trên.

## Điểm còn chờ bàn giao

Huffman chính thức: **BLOCKED_NO_V1_0**. Chưa bắt đầu benchmark chính thức Huffman; TV1/TV2 cần bàn giao tag/SHA v1.0 cùng log cuối. Đề nghị TV2 xem các đường speedup pilot và phần giải mã seq/par 1 thread trước khi tối ưu. Ngày 3 tiếp tục số liệu Huffman chính thức và khảo sát tham số sau khi nhận bản đóng băng. Không tự tạo/di chuyển tag.
