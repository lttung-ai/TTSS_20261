# Huffman — kết quả thực nghiệm

Benchmark chính thức dùng tag `v1.0`, commit `9c67da455f6444b19fccb49beb664cb3b803e25d`, trên Mac M3 Pro với Docker Debian 12 aarch64, 11 vCPU, GCC 12.2 và GNU OpenMP. TV1 xác nhận SHA phát hành ở PR #104. TV3 nhận H09 và kiểm cả nội dung lẫn SHA-256 của ba log kiểm thử do TV2 bàn giao ở PR #105. [Môi trường thực nghiệm](../../docs/04_environment.md) · [H09](https://github.com/lttung-ai/TTSS_20261/blob/ddd0f7e13a9b0ceb47da4e6c60ad481508ffa506/bai2-huffman/docs/06_handoff_h09.md) · [Hồ sơ xác minh](../../../docs/tv3/day3/evidence/release_acceptance.json)

## Dữ liệu và phương pháp đo

Ma trận chính gồm bốn loại dữ liệu tổng hợp (`text`, `random`, `skewed`, `binary`), mỗi loại có ba kích thước 10 MiB, 100 MiB và 1 GiB. Mỗi tệp được đo ở chế độ `seq` và `par` 1, 2, 4, 8, 11 luồng, với chunk 1 MiB, `static`, boundary `pad`. Dữ liệu công khai *Alice’s Adventures in Wonderland* được lưu và truy vết riêng; ma trận tốc độ dùng 12 tệp đã định trước. Khảo sát thay đổi chunk (64, 256, 1.024, 4.096 KiB) và lịch `static`/`dynamic` trên `random` và `skewed` 100 MiB, so `seq` với `par` 11 luồng. Mỗi cấu hình nén và giải nén có 5 lần đo. [Manifest dữ liệu và seed](../../../docs/tv3/day1/evidence/data_manifest.json) · [Lệnh tái lập](../../../docs/tv3/day3/README.md)

Thời gian trong báo cáo là trung vị của `t_total` cho từng thao tác, gồm I/O. CSV còn ghi min–max, IQR và độ lệch chuẩn mẫu. Speedup `S = T_seq / T_par` so cùng tệp, thao tác, chunk và lịch. Hiệu suất `E = S/p` với `p` là số luồng song song. Dùng thêm `G = T_par1 / T_par` ở ma trận chính để mô tả mở rộng số luồng trên cùng đường cài đặt. Giải nén tuần tự dùng `CanonDecoder`; phiên bản song song dùng `DecodeTable`. Do đó, `S` của giải nén bao gồm chênh lệch do đường giải mã. Throughput bằng số byte đầu vào gốc chia trung vị tổng thời gian và tính theo MB/s thập phân. Tỷ lệ nén bằng byte nén chia byte gốc. [Bảng định dạng và pha đo](../../results/day3/official_report/04_results_v1.0.md)

Luồng OpenMP ghim vào vCPU với `OMP_PROC_BIND=close`, `OMP_PLACES=cores` và `OMP_DYNAMIC=FALSE`. Runner đọc trước dữ liệu để kiểm SHA-256, ghi đầu ra tạm trong container, không xóa cache giữa các lượt và không đồng bộ ghi bằng `fsync`. Kết quả phản ánh điều kiện cache và đường I/O của Docker trên máy này. Các cụm lõi hỗn hợp, cách macOS lập lịch và số chunk có thể ảnh hưởng scaling. [Môi trường và giới hạn](../../docs/04_environment.md)

## Kiểm thử và toàn vẹn dữ liệu đo

TV2 báo Release đạt 4/4 CTest và 219/219 CLI, gồm round-trip 600 MiB ở cả `seq` và `par`. ASan + UBSan và TSan + Archer đều đạt 4/4 CTest, 217/217 CLI và 21/21 lượt kiểm Q13 trong mỗi bản dựng; TSan xác nhận đã nạp Archer. TV3 chạy lại kiểm thử trên đúng tag, gồm hai hồi quy Q13 của PR #103. Ở lượt đọc header ngày 2 trên `v0.2`, TV3 đo offset cuối 5.024.776.192 bit cho file 600 MiB, vượt 2³². [Log TV2](../../../docs/tv3/day3/evidence/release_acceptance.json) · [Header Q16 trên v0.2](../../../docs/tv3/day2/evidence/verification.json) · [Kiểm thử độc lập của TV3](../../../docs/tv3/day3/updates/2026-12-19/README.md)

Mỗi lượt giải nén được so SHA-256 với đầu vào gốc. Runner dùng tệp nén cuối để lặp năm lượt giải nén. Trình kiểm tra độc lập đối chiếu kích thước, nguồn, cấu hình, số lượt, cờ xác minh và các thống kê CSV, rồi kiểm `git_commit`, `git_tag_exact`, trạng thái sạch, SHA-256 của binary và môi trường OpenMP ở từng checkpoint. [Minh chứng benchmark](../../../docs/tv3/day3/evidence/official.json) · [Minh chứng khảo sát](../../../docs/tv3/day3/evidence/params.json)

## Kết quả benchmark chính thức

Ma trận gồm 720 lượt đo, 144 cấu hình và 360/360 lượt giải nén khớp SHA-256. Bảng dưới lấy cấu hình song song có trung vị thấp nhất cho từng tệp 1 GiB và từng thao tác. Tỷ lệ là kích thước nén chia kích thước gốc, hiển thị theo phần trăm. [CSV thô](../../results/day3/official_report/bench_raw.csv) · [Thống kê đầy đủ](../../results/day3/official_report/bench_summary.csv) · [Tăng tốc và thời gian theo pha](../../results/day3/official_report/scaling.csv)

| Tệp 1 GiB | Nén: luồng / median (s) | Nén: S / E | Nén (MB/s) | Giải nén: luồng / median (s) | Giải nén: S / E | Giải nén (MB/s) | Tỷ lệ nén |
|---|---:|---:|---:|---:|---:|---:|---:|
| `binary` | 8 / 1,763 | 2,43× / 30,4% | 609 | 8 / 1,444 | 5,37× / 67,1% | 744 | 88,521% |
| `random` | 11 / 2,038 | 1,74× / 15,8% | 527 | 11 / 1,494 | 4,35× / 39,5% | 719 | 100,0008% |
| `skewed` | 11 / 0,982 | 4,86× / 44,2% | 1.093 | 11 / 0,933 | 9,73× / 88,5% | 1.150 | 27,818% |
| `text` | 8 / 1,333 | 3,29× / 41,1% | 805 | 8 / 1,301 | 5,21× / 65,1% | 825 | 49,401% |

- **Dữ liệu và kích thước.** `skewed` nén còn khoảng 27,8% ở cả ba kích thước; `text` còn khoảng 49,4%, `binary` còn khoảng 88,5%. `random` nén xong lớn hơn nguồn một phần nhỏ, phù hợp với chi phí metadata trong định dạng. Với `random`, mức tăng tốc nén tốt nhất ở 100 MiB là 2,91×, giảm còn 1,74× ở 1 GiB. Tỷ trọng đọc + ghi ở hai cấu hình tương ứng là 52,2% và 66,5%. [Tỷ lệ nén](../../results/day3/official_report/figures/compression_ratio.png) · [Speedup nén random](../../results/day3/official_report/figures/speedup_random_compress.png)
- **Giải nén và baseline.** Mức tăng tốc cao nhất trong ma trận là 9,94× với `skewed` 100 MiB ở 11 luồng, đạt 1.198 MB/s. Cùng cấu hình tăng 5,79× so với `par1`. Ngay khi dùng 1 luồng, giải nén `par` đã nhanh 1,18–1,72× so với `seq` qua 12 tệp, nên không thể quy toàn bộ chênh lệch giữa hai đường cho số luồng. [Bảng tăng tốc](../../results/day3/official_report/scaling.csv)
- **Lợi ích khi thêm luồng.** Trong 24 cặp tệp–thao tác, 19 cặp đạt trung vị thấp nhất ở 11 luồng và 5 cặp ở 8 luồng. Ở `text` 1 GiB, tăng từ 8 lên 11 làm trung vị nén tăng từ 1,333 lên 1,511 s, giải nén tăng từ 1,301 lên 1,478 s. Trên `binary` 1 GiB, khoảng Q1–Q3 ở 8 và 11 luồng chồng nhau trong cả hai thao tác. Riêng giải nén 11 luồng có IQR bằng 39,0% trung vị, nên xếp hạng 8/11 ở cấu hình này có độ bất định rõ. [CSV theo cấu hình](../../results/day3/official_report/bench_summary.csv)
- **I/O và giới hạn.** Khi nén ở 11 luồng, tỷ trọng I/O trung vị nằm trong khoảng 32,2–66,5% giữa các tệp. Với `random` 1 GiB ở 11 luồng, tỷ trọng I/O là 66,5% khi nén và 59,8% khi giải nén. Thời gian còn lại và cách ghim lên vCPU giới hạn mức tăng có thể thấy trong thời gian tổng. Dữ liệu hiện tại không tách được ảnh hưởng của băng thông bộ nhớ, cache và lập lịch host. [Thống kê theo pha](../../results/day3/official_report/scaling.csv)

Bộ 25 hình chính gồm speedup, efficiency, throughput theo loại dữ liệu và thao tác, cùng một hình tỷ lệ nén. Dải sai số của speedup dùng min–max thời gian `par` và giữ trung vị `seq` làm mốc. [Biểu đồ chính thức](../../results/day3/official_report/figures/)

### Đối chiếu phân tích T2-12

TV2 tổng hợp kết quả với 12 tệp có trọng số bằng nhau cho mỗi thao tác. Từ 8 lên 11 luồng, trung vị speedup của nén tăng từ 2,83× lên 2,94×, còn hiệu suất giảm từ 35,4% xuống 26,7%. Với giải nén, speedup tăng từ 5,45× lên 6,47×, còn hiệu suất giảm từ 68,1% xuống 58,8%. TV3 tính lại hai bảng từ CSV thô và đối chiếu với bản phân tích của TV2. [Phân tích T2-12](https://github.com/lttung-ai/TTSS_20261/blob/74bf952b8cfe3b06db859f403f3903a2cb7136e5/bai2-huffman/deliverables/report/04a_t2_12_speedup.md)

Khi nén `random` 1 GiB, tỷ trọng I/O và dựng mã ở `par1` là 38,3%. Giữ cố định tỷ trọng này, mô hình Amdahl ước lượng 2,28× ở 11 luồng, với trần lý tưởng 2,61×. Giá trị đo cùng mốc `par1` là 1,79×. Đây là ước lượng theo các pha tuần tự đã đo. Thời gian I/O, chi phí OpenMP và các pha còn lại có thể đổi khi tăng số luồng. [CSV thô](../../results/day3/official_report/bench_raw.csv)

## Khảo sát chunk và schedule

Khảo sát chính thức gồm 320 lượt, 64 cấu hình và 160/160 lượt giải nén khớp SHA-256. Bảng chọn chunk có trung vị nhỏ nhất ở mỗi lịch cho `par` 11 luồng trên tệp 100 MiB. [CSV khảo sát](../../results/day3/official_report/params.csv) · [CSV thô](../../results/day3/official_report/params_raw.csv) · [10 biểu đồ khảo sát](../../results/day3/official_report/params_figures/)

| Tệp | Thao tác | Static: chunk (KiB) / median (ms) | Dynamic: chunk (KiB) / median (ms) |
|---|---|---:|---:|
| `random` | Nén | 64 / 100,19 | 4.096 / 96,80 |
| `random` | Giải nén | 64 / 93,68 | 4.096 / 95,74 |
| `skewed` | Nén | 1.024 / 105,02 | 256 / 105,14 |
| `skewed` | Giải nén | 1.024 / 86,07 | 1.024 / 87,93 |

Nén `random` chênh 1,48× giữa cấu hình có trung vị cao nhất và thấp nhất. Hai lựa chọn đứng đầu là `dynamic` 4 MiB và 1 MiB, chỉ cách 1,08% và có Q1–Q3 chồng nhau. Với nén `skewed`, `static` 1 MiB và `dynamic` 256 KiB cách 0,11%, nhỏ hơn mức phân tán trong mỗi cấu hình. Với giải nén `skewed`, cả hai lịch đạt trung vị thấp nhất ở 1 MiB, và median của `dynamic` cao hơn 2,17% so với `static`. Kết quả ủng hộ việc chọn theo loại tệp và thao tác. Phạm vi khảo sát là hai đầu vào 100 MiB, 11 luồng và năm lần đo mỗi cấu hình. [Tăng tốc, I/O và Q1–Q3 trong khảo sát](../../results/day3/official_report/params_scaling.csv)

## Histogram atomic và cục bộ

TV3 đo riêng hai hàm histogram do TV2 triển khai ở cùng tag `v1.0`, với 11 luồng và dữ liệu 100 MiB đã nằm trong RAM. Sau một lượt khởi động cho mỗi hàm, phép đo luân phiên thứ tự atomic/cục bộ trong năm lần. Ở cả 20 lượt tính thời gian, toàn bộ 256 bộ đếm khớp đáp án tuần tự. Thời gian chỉ bao gồm đếm tần suất và cộng các bảng đếm cục bộ khi dùng phương án đó. [Mã của TV2](https://github.com/lttung-ai/TTSS_20261/pull/84) · [20 mẫu thô](../../results/day3/histogram/raw.csv) · [Môi trường và thống kê](../../results/day3/histogram/summary.json)

| Tệp | Atomic: median / IQR (ms) | Cục bộ: median / IQR (ms) | Tỷ số atomic/cục bộ |
|---|---:|---:|---:|
| `random` | 1.183,98 / 51,10 | 9,28 / 0,89 | 127,54× |
| `skewed` | 2.634,60 / 122,28 | 18,04 / 2,77 | 146,04× |

Các cập nhật atomic tập trung cạnh tranh trên ít bộ đếm hơn ở `skewed`. Phương án cục bộ cho mỗi luồng bảng đếm riêng và chỉ gộp sau khi đếm. Các tỷ số trong bảng áp dụng cho pha histogram trên hai buffer này. Binary phát hành dùng histogram cục bộ và boundary `pad`; kết quả thời gian tổng chỉ phản ánh cấu hình phát hành. Phép đo riêng do TV3 thực hiện. Hai ma trận chính được kiểm lại từ CSV và chờ TV1/TV2 review. [Mã gọi histogram ở tag](https://github.com/lttung-ai/TTSS_20261/blob/v1.0/bai2-huffman/src/par/par_codec.cpp) · [Đối chiếu điều kiện hoàn thành](../../../docs/tv3/day3/AUDIT.md)
