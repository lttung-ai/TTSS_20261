# Kết quả benchmark Huffman v1.0

Tag `v1.0`, commit `9c67da455f6444b19fccb49beb664cb3b803e25d`. Ma trận chính gồm 720 mẫu và 144 cấu hình. Khảo sát gồm 320 mẫu và 64 cấu hình. Mọi lượt giải nén trong hai ma trận đã khớp SHA-256. Môi trường từng đợt đo nằm trong `official/` và `params/`.

## Tăng tốc theo tệp và thao tác

| Tệp | Thao tác | Luồng có median thấp nhất | Median (s) | IQR/median | S so với seq | E | G so với par1 | Tỷ trọng I/O | S ở 11 luồng |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| binary_100MiB.bin | compress | 11 | 0.106838 | 3.2% | 3.218 | 29.3% | 2.873 | 50.7% | 3.218 |
| binary_100MiB.bin | decompress | 11 | 0.0936398 | 1.6% | 6.818 | 62.0% | 4.479 | 41.1% | 6.818 |
| binary_10MiB.bin | compress | 11 | 0.0140092 | 3.0% | 2.334 | 21.2% | 2.431 | 42.3% | 2.334 |
| binary_10MiB.bin | decompress | 11 | 0.0129295 | 16.6% | 4.832 | 43.9% | 3.243 | 29.8% | 4.832 |
| binary_1GiB.bin | compress | 8 | 1.76255 | 6.8% | 2.430 | 30.4% | 2.847 | 57.8% | 2.272 |
| binary_1GiB.bin | decompress | 8 | 1.44395 | 13.7% | 5.372 | 67.1% | 3.964 | 47.6% | 4.860 |
| random_100MiB.bin | compress | 8 | 0.102221 | 2.2% | 2.907 | 36.3% | 2.291 | 52.1% | 2.906 |
| random_100MiB.bin | decompress | 11 | 0.0899782 | 1.8% | 6.287 | 57.2% | 4.426 | 44.8% | 6.287 |
| random_10MiB.bin | compress | 11 | 0.0120873 | 2.2% | 2.235 | 20.3% | 2.085 | 48.1% | 2.235 |
| random_10MiB.bin | decompress | 11 | 0.0111798 | 4.0% | 5.364 | 48.8% | 3.597 | 37.9% | 5.364 |
| random_1GiB.bin | compress | 11 | 2.03828 | 13.4% | 1.736 | 15.8% | 1.794 | 66.5% | 1.736 |
| random_1GiB.bin | decompress | 11 | 1.49366 | 13.6% | 4.347 | 39.5% | 3.071 | 59.8% | 4.347 |
| skewed_100MiB.bin | compress | 11 | 0.102713 | 0.8% | 4.451 | 40.5% | 4.376 | 41.3% | 4.451 |
| skewed_100MiB.bin | decompress | 11 | 0.0875626 | 9.7% | 9.944 | 90.4% | 5.789 | 27.6% | 9.944 |
| skewed_10MiB.bin | compress | 11 | 0.0154358 | 5.9% | 2.968 | 27.0% | 3.072 | 32.2% | 2.968 |
| skewed_10MiB.bin | decompress | 11 | 0.00955446 | 1.9% | 9.021 | 82.0% | 5.251 | 22.3% | 9.021 |
| skewed_1GiB.bin | compress | 11 | 0.982053 | 1.4% | 4.857 | 44.2% | 4.621 | 43.6% | 4.857 |
| skewed_1GiB.bin | decompress | 11 | 0.933397 | 21.5% | 9.734 | 88.5% | 5.681 | 35.9% | 9.734 |
| text_100MiB.bin | compress | 11 | 0.103751 | 13.6% | 4.027 | 36.6% | 4.014 | 43.5% | 4.027 |
| text_100MiB.bin | decompress | 11 | 0.0900944 | 3.8% | 6.999 | 63.6% | 5.652 | 32.4% | 6.999 |
| text_10MiB.bin | compress | 11 | 0.013214 | 1.6% | 3.116 | 28.3% | 3.160 | 39.0% | 3.116 |
| text_10MiB.bin | decompress | 11 | 0.00950804 | 0.9% | 6.652 | 60.5% | 5.382 | 26.1% | 6.652 |
| text_1GiB.bin | compress | 8 | 1.33301 | 13.4% | 3.287 | 41.1% | 4.161 | 50.2% | 2.900 |
| text_1GiB.bin | decompress | 8 | 1.30149 | 2.8% | 5.207 | 65.1% | 4.423 | 39.3% | 4.586 |

S dùng baseline seq, E = S/p và G dùng baseline par1. Mỗi baseline khớp tệp, thao tác, chunk và schedule. Tỷ trọng I/O là median của `(t_io_read + t_io_write) / t_total` qua từng lượt. Xem min–max và IQR khi so sánh các trung vị gần nhau.

Throughput dùng kích thước gốc chia median tổng thời gian, tính bằng MB/s thập phân. Tỷ lệ nén bằng kích thước tệp nén chia kích thước gốc. [Hình benchmark](figures/) · [CSV thống kê](bench_summary.csv) · [CSV tăng tốc và tỷ trọng từng pha](scaling.csv)

## Ảnh hưởng của chunk và schedule

| Tệp | Thao tác | Schedule | Chunk có median thấp nhất (KiB) | Median (s) | IQR/median |
|---|---|---|---:|---:|---:|
| random_100MiB.bin | compress | dynamic | 4096 | 0.0967971 | 4.1% |
| random_100MiB.bin | compress | static | 64 | 0.100189 | 6.0% |
| random_100MiB.bin | decompress | dynamic | 4096 | 0.0957424 | 2.1% |
| random_100MiB.bin | decompress | static | 64 | 0.0936838 | 16.2% |
| skewed_100MiB.bin | compress | dynamic | 256 | 0.105138 | 2.3% |
| skewed_100MiB.bin | compress | static | 1024 | 0.105023 | 2.0% |
| skewed_100MiB.bin | decompress | dynamic | 1024 | 0.087931 | 3.6% |
| skewed_100MiB.bin | decompress | static | 1024 | 0.0860662 | 0.9% |

CLI dùng histogram cục bộ và boundary `pad`. So sánh histogram atomic và cục bộ cần phép đo pha riêng của TV2. [Hình khảo sát](params_figures/) · [CSV tham số](params.csv)
