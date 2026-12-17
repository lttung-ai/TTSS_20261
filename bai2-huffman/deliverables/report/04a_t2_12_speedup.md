# Huffman — Phân tích tăng tốc và hiệu suất (T2-12)

Phân tích sơ bộ cho báo cáo Bài 2. TV3 đo trên ứng viên `fee1c9efc78d61fcb93ee93c0076a427df9af509` bằng Docker trên Mac M3 Pro. Pilot gồm 60 lượt, 12 cấu hình, mỗi cấu hình chạy 5 lần. Hai tệp đầu vào là `text_10MiB.bin` và `random_100MiB.bin`. Mỗi tệp được nén và giải nén với `seq`, `par` 1 luồng và `par` 11 luồng, chunk 1 MiB, lịch `static`, byte biên `pad`. Cả 30 lượt giải nén khớp SHA-256. [Ứng viên PR #75](https://github.com/lttung-ai/TTSS_20261/pull/75) · [CSV text 10 MiB](https://github.com/lttung-ai/TTSS_20261/blob/19ec2617b05b0087d142b9f2f507e0ce7a51cb6e/bai2-huffman/results/day3/candidate_pilot/static/text_10MiB/raw.csv) · [CSV random 100 MiB](https://github.com/lttung-ai/TTSS_20261/blob/19ec2617b05b0087d142b9f2f507e0ce7a51cb6e/bai2-huffman/results/day3/candidate_pilot/static/random_100MiB/raw.csv) · [Hồ sơ pilot](https://github.com/lttung-ai/TTSS_20261/blob/19ec2617b05b0087d142b9f2f507e0ce7a51cb6e/docs/tv3/day3/evidence/candidate_pilot.json)

## Speedup và hiệu suất trên pilot

Với cùng tệp, thao tác, chunk và lịch, gọi `T_seq`, `T_par(1)`, `T_par(p)` là trung vị của `t_total` qua các lần lặp tương ứng. `t_total` bao gồm xử lý Huffman và đọc/ghi tệp. Mức tăng tốc đầu cuối là `S(p) = T_seq / T_par(p)`, hiệu suất so với bản tuần tự là `E(p) = S(p) / p`. Để đo khả năng mở rộng trên cùng đường cài đặt song song, tính thêm `G(p) = T_par(1) / T_par(p)` và `G(p) / p`.

| Tệp | Thao tác | Seq (ms) | Par 1 (ms) | Par 11 (ms) | S(1) | S(11) | E(11) | G(11) | G(11)/11 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| text 10 MiB | Nén | 41,311 | 41,497 | 14,360 | 0,996 | 2,877 | 26,2% | 2,890 | 26,3% |
| text 10 MiB | Giải nén | 68,779 | 50,875 | 12,966 | 1,352 | 5,305 | 48,2% | 3,924 | 35,7% |
| random 100 MiB | Nén | 275,139 | 232,981 | 103,800 | 1,181 | 2,651 | 24,1% | 2,245 | 20,4% |
| random 100 MiB | Giải nén | 561,472 | 389,724 | 102,356 | 1,441 | 5,485 | 49,9% | 3,808 | 34,6% |

Ở một luồng, `par` giải nén đã nhanh gấp 1,352–1,441 lần so với `seq`. Ứng viên dùng bảng tra theo chunk ở đường `par` và `CanonDecoder` ở đường `seq`, nên `S(11)` gộp chênh lệch giữa hai đường cài đặt với lợi ích tăng luồng. Khi giữ cùng đường `par`, tăng từ 1 lên 11 luồng giúp giải nén nhanh gấp khoảng 3,8–3,9 lần. Với nén text 10 MiB, chênh lệch trung vị giữa `seq` và `par` một luồng chỉ 0,186 ms, trong khi IQR của từng nhóm lần lượt khoảng 1,17 ms và 1,33 ms. Pilot chưa đủ để kết luận đường nào nhanh hơn ở cấu hình này.

## Phần tuần tự và giới hạn Amdahl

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

## Bàn giao để chốt kết quả chính thức

Sau khi T2-10 bàn giao tag `v1.0` và TV3 có CSV T3-10 trên đúng SHA, tính lại `S(p)`, `E(p)` và `G(p)` cho 12 tệp ở `p = 1, 2, 4, 8, 11`. Giữ baseline `seq` riêng cho từng tệp và thao tác, đối chiếu IQR/min–max với các bước tăng luồng, rồi kiểm tra tỷ trọng I/O và dựng mã để giải thích những đoạn có mức tăng tốc giảm dần. TV2 và TV3 đưa phần phân tích đã đối chiếu vào `04_results.md` trong T3-13 để TV1 review. Số liệu hiện tại thuộc pilot của ứng viên. [T2-10](https://github.com/lttung-ai/TTSS_20261/issues/40) · [T3-10](https://github.com/lttung-ai/TTSS_20261/issues/56) · [T3-13](https://github.com/lttung-ai/TTSS_20261/issues/59) · [T2-12](https://github.com/lttung-ai/TTSS_20261/issues/42)
