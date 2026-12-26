# Huffman — Phân tích tăng tốc và hiệu suất (T2-12)

## Kết quả chính thức trên Huffman v1.0

TV3 đo trên tag `v1.0` tại `9c67da455f6444b19fccb49beb664cb3b803e25d`, bằng Docker Debian aarch64 trên Mac M3 Pro. Ma trận gồm 12 tệp (4 loại × 3 kích thước), `seq` và `par` ở 1, 2, 4, 8, 11 luồng, hai thao tác và 5 lần lặp. Chunk là 1 MiB, lịch `static`, chế độ biên `pad`. TV2 đối chiếu 720 dòng thô, 144 cấu hình, 120 dòng thống kê song song và 360 lượt giải nén khớp SHA-256. Cả 12 hồ sơ môi trường ghi cùng SHA phát hành, tag, mã băm binary, affinity và cấu hình OpenMP. [Benchmark PR #76](https://github.com/lttung-ai/TTSS_20261/pull/76) · [CSV thô](https://github.com/lttung-ai/TTSS_20261/blob/adbc790f9800f7b029dc30256c244125af00e428/bai2-huffman/results/day3/official_report/bench_raw.csv) · [CSV tổng hợp](https://github.com/lttung-ai/TTSS_20261/blob/adbc790f9800f7b029dc30256c244125af00e428/bai2-huffman/results/day3/official_report/bench_summary.csv) · [Hồ sơ môi trường](https://github.com/lttung-ai/TTSS_20261/blob/adbc790f9800f7b029dc30256c244125af00e428/bai2-huffman/docs/04_environment.md)

### Speedup và hiệu suất theo số luồng

Với mỗi tệp và thao tác, dùng trung vị `t_total` qua 5 lượt, gồm cả đọc và ghi tệp. Tính `S(p) = T_seq / T_par(p)`, `E(p) = S(p) / p`, và `G(p) = T_par(1) / T_par(p)`. Bảng lấy trung vị của 12 giá trị theo tệp ở từng thao tác và số luồng. Mỗi tệp có trọng số bằng nhau trong bảng. CSV ghi đầy đủ giá trị theo từng tệp.

| Luồng yêu cầu | Nén S | Nén E | Nén G | Giải nén S | Giải nén E | Giải nén G |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0,99× | 99,5% | 1,00× | 1,46× | 145,5% | 1,00× |
| 2 | 1,66× | 82,8% | 1,66× | 2,50× | 125,0% | 1,78× |
| 4 | 2,42× | 60,6% | 2,36× | 4,06× | 101,5% | 2,86× |
| 8 | 2,83× | 35,4% | 2,80× | 5,45× | 68,1% | 3,94× |
| 11 | 2,94× | 26,7% | 2,97× | 6,47× | 58,8% | 4,45× |

Khi tăng từ 8 lên 11 luồng, trung vị speedup của nén tăng từ **2,83× lên 2,94×**, còn hiệu suất giảm từ **35,4% xuống 26,7%**. Với giải nén, trung vị speedup tăng từ **5,45× lên 6,47×**, còn hiệu suất giảm từ **68,1% xuống 58,8%**. Hiệu suất giải nén tính theo `seq` có thể vượt 100% ở ít luồng vì `seq` dùng `CanonDecoder`, còn `par` dùng bảng tra. Ở 11 luồng, hiệu suất tính riêng trên đường `par` qua `G(p)/p` có trung vị **27,0% khi nén** và **40,5% khi giải nén**. [Bảng scaling của TV3](https://github.com/lttung-ai/TTSS_20261/blob/adbc790f9800f7b029dc30256c244125af00e428/bai2-huffman/results/day3/official_report/scaling.csv) · [Đường tuần tự](https://github.com/lttung-ai/TTSS_20261/blob/v1.0/bai2-huffman/src/seq/seq_codec.cpp) · [Đường song song](https://github.com/lttung-ai/TTSS_20261/blob/v1.0/bai2-huffman/src/par/par_codec.cpp)

Trong 24 cặp tệp–thao tác, 19 cặp có thời gian trung vị thấp nhất ở 11 luồng và 5 cặp ở 8 luồng. Với `text` 1 GiB, trung vị nén tăng từ 1,333 s ở 8 luồng lên 1,511 s ở 11 luồng. Với nén `random` 100 MiB, chênh lệch chỉ khoảng 0,012 ms và các khoảng Q1–Q3 chồng nhau. Số luồng phù hợp vì thế phụ thuộc vào dữ liệu, thao tác và độ phân tán của phép đo. [CSV thống kê](https://github.com/lttung-ai/TTSS_20261/blob/adbc790f9800f7b029dc30256c244125af00e428/bai2-huffman/results/day3/official_report/bench_summary.csv)

### Dựng cây, I/O và giới hạn Amdahl

CLI đọc tệp trước khi gọi codec và ghi tệp sau khi codec trả kết quả. Khi nén, `t_tree` đo dựng độ dài mã Huffman và gán mã canonical. Khi giải nén song song, cột này đo dựng bảng tra từ độ dài mã trong header. Ở giải nén tuần tự, thời gian khởi tạo `CanonDecoder` nằm trong `t_decode`. Các tỷ trọng dưới đây là trung vị của tỷ số thời gian pha trên `t_total` ở từng lượt. Tỷ trọng I/O gộp `t_io_read` và `t_io_write` trong cùng lượt trước khi lấy trung vị. [Điểm đo I/O](https://github.com/lttung-ai/TTSS_20261/blob/v1.0/bai2-huffman/src/main.cpp) · [Điểm đo codec song song](https://github.com/lttung-ai/TTSS_20261/blob/v1.0/bai2-huffman/src/par/par_codec.cpp)

Ở 11 luồng, I/O chiếm **32,2–66,5%** thời gian nén và **22,3–59,8%** thời gian giải nén. Pha dựng mã hoặc bảng tra luôn dưới **0,3%**. Ví dụ khi nén `random` 1 GiB, thời gian I/O trung vị là **1,355 s** và pha dựng mã khoảng **0,040 ms** ở 11 luồng. Giảm thời gian dựng mã ở cấu hình này chỉ tác động lên một phần rất nhỏ của tổng thời gian. [CSV thô](https://github.com/lttung-ai/TTSS_20261/blob/adbc790f9800f7b029dc30256c244125af00e428/bai2-huffman/results/day3/official_report/bench_raw.csv)

Để minh họa Amdahl khi giữ nguyên đường cài đặt `par`, ước lượng `f` từ trung vị của `(t_io_read + t_tree + t_io_write) / t_total` ở một luồng. Nếu phần này giữ nguyên và mọi phần còn lại chia đều cho `p` luồng, mô hình cho `A(p) = 1 / (f + (1 - f) / p)` và trần lý tưởng `1/f`. So sánh mô hình với `G`, cùng mốc `par1`. [Amdahl, 1967](https://doi.org/10.1145/1465482.1465560)

| Ví dụ | f ở par1 | I/O ở par11 | t_tree ở par11 | A(11) | G(11) đo được | Trần 1/f |
|---|---:|---:|---:|---:|---:|---:|
| Nén random 1 GiB | 38,3% | 66,5% | 0,0021% | 2,28× | 1,79× | 2,61× |
| Giải nén skewed 100 MiB | 4,9% | 27,6% | 0,0410% | 7,37× | 5,79× | 20,33× |
| Giải nén binary 1 GiB | 21,1% | 54,0% | 0,0009% | 3,54× | 3,59× | 4,75× |
| Nén text 1 GiB | 18,4% | 50,9% | 0,0008% | 3,87× | 3,67× | 5,42× |

Khi nén `random` 1 GiB, `f` khoảng **38,3%**, nên mô hình cho **2,28× ở 11 luồng** và trần lý tưởng **2,61×**. Thực tế đạt **1,79× so với par1**. Ở giải nén `binary` 1 GiB, `G(11)` là 3,59×, hơi cao hơn ước lượng 3,54×. Thời gian I/O ở đây giảm từ khoảng **1,179 s ở một luồng xuống 0,911 s ở 11 luồng**, nên giả định I/O cố định chỉ là xấp xỉ. Mô hình chỉ tính phần tuần tự đã đo ở ba cột này. Chi phí OpenMP, cache, đường I/O của Docker và các phần việc còn lại có thể làm đường đo khác mô hình. [CSV thô](https://github.com/lttung-ai/TTSS_20261/blob/adbc790f9800f7b029dc30256c244125af00e428/bai2-huffman/results/day3/official_report/bench_raw.csv) · [Giới hạn môi trường đo](https://github.com/lttung-ai/TTSS_20261/blob/adbc790f9800f7b029dc30256c244125af00e428/bai2-huffman/docs/04_environment.md)

## Phụ lục pilot trên ứng viên

Phân tích sơ bộ cho báo cáo Bài 2. TV3 đo trên ứng viên `fee1c9efc78d61fcb93ee93c0076a427df9af509` bằng Docker trên Mac M3 Pro. Pilot gồm 60 lượt, 12 cấu hình, mỗi cấu hình chạy 5 lần. Hai tệp đầu vào là `text_10MiB.bin` và `random_100MiB.bin`. Mỗi tệp được nén và giải nén với `seq`, `par` 1 luồng và `par` 11 luồng, chunk 1 MiB, lịch `static`, byte biên `pad`. Cả 30 lượt giải nén khớp SHA-256. [Ứng viên PR #75](https://github.com/lttung-ai/TTSS_20261/pull/75) · [CSV text 10 MiB](https://github.com/lttung-ai/TTSS_20261/blob/19ec2617b05b0087d142b9f2f507e0ce7a51cb6e/bai2-huffman/results/day3/candidate_pilot/static/text_10MiB/raw.csv) · [CSV random 100 MiB](https://github.com/lttung-ai/TTSS_20261/blob/19ec2617b05b0087d142b9f2f507e0ce7a51cb6e/bai2-huffman/results/day3/candidate_pilot/static/random_100MiB/raw.csv) · [Hồ sơ pilot](https://github.com/lttung-ai/TTSS_20261/blob/19ec2617b05b0087d142b9f2f507e0ce7a51cb6e/docs/tv3/day3/evidence/candidate_pilot.json)

### Speedup và hiệu suất trên pilot

Với cùng tệp, thao tác, chunk và lịch, gọi `T_seq`, `T_par(1)`, `T_par(p)` là trung vị của `t_total` qua các lần lặp tương ứng. `t_total` bao gồm xử lý Huffman và đọc/ghi tệp. Mức tăng tốc đầu cuối là `S(p) = T_seq / T_par(p)`, hiệu suất so với bản tuần tự là `E(p) = S(p) / p`. Để đo khả năng mở rộng trên cùng đường cài đặt song song, tính thêm `G(p) = T_par(1) / T_par(p)` và `G(p) / p`.

| Tệp | Thao tác | Seq (ms) | Par 1 (ms) | Par 11 (ms) | S(1) | S(11) | E(11) | G(11) | G(11)/11 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| text 10 MiB | Nén | 41,311 | 41,497 | 14,360 | 0,996 | 2,877 | 26,2% | 2,890 | 26,3% |
| text 10 MiB | Giải nén | 68,779 | 50,875 | 12,966 | 1,352 | 5,305 | 48,2% | 3,924 | 35,7% |
| random 100 MiB | Nén | 275,139 | 232,981 | 103,800 | 1,181 | 2,651 | 24,1% | 2,245 | 20,4% |
| random 100 MiB | Giải nén | 561,472 | 389,724 | 102,356 | 1,441 | 5,485 | 49,9% | 3,808 | 34,6% |

Ở một luồng, `par` giải nén đã nhanh gấp 1,352–1,441 lần so với `seq`. Ứng viên dùng bảng tra theo chunk ở đường `par` và `CanonDecoder` ở đường `seq`, nên `S(11)` gộp chênh lệch giữa hai đường cài đặt với lợi ích tăng luồng. Khi giữ cùng đường `par`, tăng từ 1 lên 11 luồng giúp giải nén nhanh gấp khoảng 3,8–3,9 lần. Với nén text 10 MiB, chênh lệch trung vị giữa `seq` và `par` một luồng chỉ 0,186 ms, trong khi IQR của từng nhóm lần lượt khoảng 1,17 ms và 1,33 ms. Pilot chưa đủ để kết luận đường nào nhanh hơn ở cấu hình này.

### Phần tuần tự và giới hạn Amdahl

Khi nén, `t_tree` đo dựng độ dài mã Huffman và gán mã canonical sau histogram. Khi giải nén, `par` dùng `t_tree` để đo khâu dựng bảng tra từ độ dài mã trong header. Ở `seq`, khởi tạo `CanonDecoder` được đo cùng `t_decode`, nên giá trị `t_tree = 0` của đường này phản ánh phạm vi bộ đo. CLI đọc tệp trước khi gọi codec và ghi tệp sau khi codec trả về. [Bộ đo CLI](https://github.com/lttung-ai/TTSS_20261/blob/5ffc4fcadfbae572726493fce01d1e84f964bffe/bai2-huffman/src/main.cpp#L85-L95) · [Codec song song](https://github.com/lttung-ai/TTSS_20261/blob/5ffc4fcadfbae572726493fce01d1e84f964bffe/bai2-huffman/src/par/par_codec.cpp) · [Codec tuần tự](https://github.com/lttung-ai/TTSS_20261/blob/5ffc4fcadfbae572726493fce01d1e84f964bffe/bai2-huffman/src/seq/seq_codec.cpp)

Tỷ trọng một pha trong bảng là trung vị của tỷ số `thời gian pha / t_total` tính riêng trên từng lượt đo. I/O là tổng `t_io_read + t_io_write`. Để minh họa Amdahl trên cùng đường `par`, lấy `f` từ `par` một luồng bằng trung vị của `(t_io_read + t_tree + t_io_write) / t_total`.

| Tệp | Thao tác | I/O ở 11 luồng | t_tree ở 11 luồng | f ở 1 luồng | A(11) theo f | G(11) đo được |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| text 10 MiB | Nén | 39,6% | 0,051% | 14,5% | 4,484 | 2,890 |
| text 10 MiB | Giải nén | 42,9% | 0,024% | 7,2% | 6,387 | 3,924 |
| random 100 MiB | Nén | 56,1% | 0,036% | 23,5% | 3,286 | 2,245 |
| random 100 MiB | Giải nén | 45,7% | 0,006% | 11,0% | 5,238 | 3,808 |

Với kích thước đầu vào cố định, mô hình Amdahl cho `A(p) = 1 / (f + (1 - f) / p)`, tiến tới `1/f` khi số luồng tăng vô hạn. Giá trị minh họa trong bảng giả định thời gian I/O và dựng mã giữ nguyên, đồng thời mọi phần còn lại chia đều theo số luồng. Chẳng hạn với nén random 100 MiB, mô hình cho khoảng 3,29 lần ở 11 luồng và giới hạn lý tưởng khoảng 4,26 lần khi giữ nguyên `f`. Tỷ trọng I/O tăng lên 56,1% ở 11 luồng trong khi dựng mã chỉ chiếm 0,036%, nên riêng việc tối ưu dựng mã có ít dư địa cải thiện thời gian đầu cuối trong lượt đo này. [Amdahl, 1967](https://doi.org/10.1145/1465482.1465560)

Cả bốn `G(11)` đo được đều thấp hơn mô hình minh họa. Phần còn lại có thể gồm công việc tuần tự ngoài các pha đã chọn, chi phí OpenMP, chênh lệch tải giữa chunk, giới hạn bộ nhớ và khác biệt giữa các lõi. Với text 10 MiB và chunk 1 MiB, chỉ có 10 chunk cho các vòng lặp phân việc theo chunk. I/O đo qua hệ thống tệp của Docker và chịu ảnh hưởng cache. Pilot chỉ có 1 và 11 luồng ở đường `par`, nên chưa xác định được điểm bão hòa hay định lượng đóng góp riêng của từng nguyên nhân. [Môi trường đo](https://github.com/lttung-ai/TTSS_20261/blob/19ec2617b05b0087d142b9f2f507e0ce7a51cb6e/docs/tv3/day2/ENVIRONMENT.md)
