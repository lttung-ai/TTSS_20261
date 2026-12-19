# T2-16 — Tối ưu giải mã Huffman theo chunk

Ngày 17/12/2026, TV2 so sánh commit `fe6d808e7f46e97a808bec204ee8e8a20bba3244` với `v0.2` (`e4bd8d3437bd1f9122898cbf8e0dcd03bbc6dcad`). Hai commit có cùng mã nén và cùng định dạng file. Thay đổi ở `decode_chunk` giữ lại bit chưa dùng giữa các lần tra mã. [T2-16](https://github.com/lttung-ai/TTSS_20261/issues/46) · [Mã giải nén](../src/par/decode.cpp)

## Vì sao chọn pha giải mã

Trong dữ liệu thử của TV3, `random_100MiB`, `dynamic`, `par` 1 luồng có trung vị `t_decode` là 474,5 ms trên 518,9 ms tổng thời gian. Với 8 luồng, `t_decode` còn 76,0 ms trên 118,8 ms. Pha giải mã vẫn là phần lớn thời gian ở cả hai mức luồng. TV2 so sánh hai phiên bản của đường `par` để đo hiệu quả thay đổi, vì bản `seq` của `v0.2` dùng bộ giải mã khác. [CSV pilot của TV3](https://github.com/lttung-ai/TTSS_20261/blob/4d8f68fbc1e9f4b5b6a81a5e31c1d3f009d53cfb/bai2-huffman/results/day2/pilot/dynamic/random_100MiB/raw.csv)

- Mỗi lượt giải mã chunk giữ bộ đệm bit 32 bit cục bộ và chỉ nạp thêm khi thiếu bit để tra. Với bảng rộng tối đa 15 bit, một lượt nạp thêm tối đa 8 bit giữ số bit hữu ích trong giới hạn 22 bit. Vị trí đã tiêu thụ bằng vị trí nạp trừ số bit còn trong đệm. Khi hết chunk, phần bù `0` chỉ phục vụ tra bảng. Độ dài mã vẫn phải vừa với số bit có sẵn, và đuôi `pad` vẫn được kiểm như một phần của chunk.
- Luồng xử lý chunk ghi vào vùng byte đầu ra riêng và giữ trạng thái bộ đệm bit trong biến cục bộ của lượt xử lý đó. Histogram cục bộ đã được căn 64 byte từ `v0.2`. Các phép đo này tập trung vào `t_decode`. Việc đánh giá false sharing ở biên vùng đầu ra cần thêm bộ đếm phần cứng.
- Một file text 10 MiB chia chunk 1 MiB chỉ có 10 chunk. Thử thêm 256 KiB và 4 MiB để kiểm ảnh hưởng của số việc OpenMP. Với 8 luồng, 256 KiB cho pha giải mã text nhanh hơn, còn 1 MiB có kết quả tốt hơn trên random 100 MiB trong ma trận này. Kích thước chunk được chọn qua tham số hiện có.

## So sánh trước và sau

Hai bản Release được build với MinGW GCC 14.2, OpenMP 4.5, `-O3` và `-Werror` trên cùng máy Windows 11, Intel Core i5-12450H, 12 luồng logic. Dữ liệu sinh lại bằng `gen_data.py` với `--seed 1`. Mỗi cấu hình giải nén cùng một file `.huf` của `v0.2`. Chạy làm nóng một lần cho mỗi bản, sau đó đo năm cặp, đổi thứ tự chạy giữa các cặp. `OMP_DYNAMIC=FALSE` và `OMP_THREAD_LIMIT=16`. Mỗi lượt đều so SHA-256 với đầu vào. [CSV các lượt đo](../results/t2_16_decode.csv) · [Thông tin lần đo](../logs/t2_16_benchmark.log)

Ma trận gồm 20 cấu hình trên hai file 10 MiB và 100 MiB, hai lịch `static`/`dynamic`, chunk 1 MiB với 1, 4, 8 luồng và hai mức chunk bổ sung ở 8 luồng. Cả **200/200 lượt đo** khớp SHA-256. Trung vị `t_decode` của bản tối ưu thấp hơn ở cả 20 cấu hình, tương đương **1,35–1,74 lần** so với `v0.2`.

| Dữ liệu | Lịch | Luồng | Chunk | `v0.2` (ms) | T2-16 (ms) |
|---|---|---:|---:|---:|---:|
| Text 10 MiB | `static` | 1 | 1 MiB | 89,624 | 55,048 |
| Text 10 MiB | `dynamic` | 8 | 1 MiB | 22,936 | 14,953 |
| Text 10 MiB | `dynamic` | 8 | 256 KiB | 18,927 | 13,378 |
| Random 100 MiB | `dynamic` | 1 | 1 MiB | 671,380 | 385,720 |
| Random 100 MiB | `dynamic` | 8 | 1 MiB | 116,663 | 80,909 |
| Random 100 MiB | `dynamic` | 8 | 256 KiB | 124,622 | 90,836 |

Chỉ số chính là `t_decode`, tránh gộp biến động đọc/ghi đĩa vào lợi ích của bộ đệm bit. CSV có cả `total_s` để đối chiếu. Số liệu thuộc lượt đo cục bộ trên Windows. TV3 sẽ đo lại Huffman chính thức trên máy đã chốt sau khi có tag `v1.0`.

Để tái lập, build hai commit ở đầu tài liệu với CMake Release trong hai checkout riêng. Sinh `text --size 10MB` và `random --size 100MB` bằng `gen_data.py`, dùng đơn vị nhị phân. Dùng CLI `v0.2 compress --mode par --threads 4 --chunk ...` để tạo một file nén cho mỗi cặp dữ liệu/chunk. Với từng cấu hình, chạy hai CLI bằng `decompress --mode par --threads ... --schedule ... --timing-csv ...`. So SHA-256 sau giải nén và lấy trung vị `t_decode` của năm lượt sau làm nóng.

## Kiểm thử sau thay đổi

- Release trên Windows đạt 4/4 CTest và 203/203 ca CLI. Q16 nén và giải nén file 600 MiB ở cả `seq` và `par`. Bộ unit test có cả chunk `pad` và `pack`, mã 15 bit đọc sát biên, offset sai và bit đệm khác 0. Bộ CLI đối chiếu file nén `seq`/`par` từng byte. [Log Release](../logs/t2_16_release.log)
- TSan + Archer và ASan + UBSan bật phát hiện rò rỉ chạy trên Debian 12 x86-64 với Clang 16 và LLVM OpenMP. Mỗi bản đạt 4/4 CTest và 201/201 ca CLI, với 0 chẩn đoán sanitizer. Cả hai log ghi đúng commit `fe6d808`. Phạm vi file 600 MiB thuộc lượt Release. [Log TSan](../logs/t2_16_tsan.log) · [Log ASan](../logs/t2_16_asan.log) · [Cách tái lập sanitizer](../tests/README.md#t2-08--tái-lập-kiểm-thử-với-sanitizer)
