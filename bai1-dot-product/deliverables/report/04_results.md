# Bài 1 — thực nghiệm (bản thảo ngày 3)

## Môi trường, dữ liệu và phương pháp

Máy cố định: Mac M3 Pro, 11 lõi vật lý/11 luồng logic, RAM 18 GiB; Docker Debian 12 aarch64, 11 vCPU, RAM VM khoảng 7,75 GiB. GCC 12.2/libgomp, Release với cờ hiệu lực `-O3 -Wall -Wextra -Wpedantic -fopenmp -std=c++17`. Ghim luồng `OMP_DYNAMIC=FALSE`, `OMP_PROC_BIND=close`, `OMP_PLACES=cores`. Xem [môi trường đầy đủ](../../../docs/tv3/day2/ENVIRONMENT.md) và [dấu vết build](../../../docs/tv3/day2/evidence/frozen_builds.json).

Nguồn đóng băng `bai1-v1.0`, SHA `6cf2ac06bf2a8df48480d7023b6f5d71342d6d43`, checkout sạch. Dữ liệu hai vector double do chương trình sinh ở n=10⁶, 10⁷, 10⁸; n=10⁸ chiếm khoảng 1,6 GB cho hai vector. Các biến thể seq, omp, simd, block_simd (block=4096); thread 1/2/4/8/11, seq=1. Mỗi cấu hình chạy 5 tiến trình độc lập, warmup=1 và 1 mẫu tính thời gian trong mỗi tiến trình. `--verify` bật; chi phí đối chiếu đáp án nằm sau số đo compute.

Tổng 240 mẫu/48 cấu hình, giữ toàn bộ giá trị, không bỏ ngoại lai. Median là chỉ số chính; CSV kèm min–max, Q1/Q3 nội suy inclusive, IQR=Q3−Q1 và độ lệch chuẩn mẫu (mẫu số n−1). Validator độc lập tính lại các thống kê và kiểm đủ ma trận, rep và thời gian hữu hạn. Speedup S=T_seq_compute/T_variant_compute; efficiency E=S/p. GFLOPS=2n/T/10⁹; băng thông hiệu dụng=16n/T/10⁹ GB/s.

## Kiểm đúng

Trên tag trên, bộ kiểm thử ngày 1 đạt 1.241 unit test và 64/64 cấu hình CLI; mỗi lượt benchmark ngày 2 bật verify. [Log test](../../../docs/tv3/day1/evidence/bai1/tests_raw.log), [manifest ma trận chính](../../../docs/tv3/day2/evidence/bai1_combined_validation.json), [CSV thô](../../results/day2/raw.csv), [thống kê](../../results/day2/summary.csv).

## Kết quả

Bảng chọn thread nhanh nhất *trong từng biến thể và kích thước đã đo*, không khẳng định tối ưu toàn cục. Độ phân tán đi kèm giúp đánh giá các thời gian ngắn.

| n | Biến thể | Thread chọn | Median compute (ms) | S | E | Băng thông hiệu dụng GB/s | IQR/median |
|---|---|---|---|---|---|---|---|
| 1,000,000 | seq | 1 | 1.1159 | 1.000 | 1.000 | 14.34 | 4.9% |
| 1,000,000 | omp | 4 | 0.2852 | 3.913 | 0.978 | 56.11 | 4.5% |
| 1,000,000 | simd | 4 | 0.1487 | 7.504 | 1.876 | 107.59 | 50.7% |
| 1,000,000 | block_simd | 4 | 0.1772 | 6.299 | 1.575 | 90.31 | 19.0% |
| 10,000,000 | seq | 1 | 11.0662 | 1.000 | 1.000 | 14.46 | 2.9% |
| 10,000,000 | omp | 8 | 2.0515 | 5.394 | 0.674 | 77.99 | 1.1% |
| 10,000,000 | simd | 4 | 1.5636 | 7.077 | 1.769 | 102.33 | 40.2% |
| 10,000,000 | block_simd | 11 | 1.6594 | 6.669 | 0.606 | 96.42 | 12.6% |
| 100,000,000 | seq | 1 | 105.3023 | 1.000 | 1.000 | 15.19 | 4.7% |
| 100,000,000 | omp | 11 | 17.1005 | 6.158 | 0.560 | 93.56 | 30.9% |
| 100,000,000 | simd | 4 | 14.5018 | 7.261 | 1.815 | 110.33 | 3.6% |
| 100,000,000 | block_simd | 4 | 13.8678 | 7.593 | 1.898 | 115.38 | 0.5% |

![Thời gian theo kích thước](../../results/day2/figures/time_vs_n.png)

![Speedup block_simd, block4096](../../results/day2/figures/speedup_block_simd_B4096.png)

Các hình speedup/efficiency/băng thông của cả ba biến thể có trong [thư mục 10 hình](../../results/day2/figures/). Biểu đồ giữ ma trận 5 lần ban đầu; đọc IQR cùng median, không chỉ đường nối các điểm.

## Độ ổn định và giới hạn diễn giải

Hai cấu hình nhanh nhất toàn ma trận ở n=10⁶ và 10⁷ đều là simd/4, nhưng IQR/median lần lượt 50,7% và 40,2%. Sau khi xem số liệu, TV3 đo chẩn đoán riêng 15 tiến trình/cấu hình cho seq và simd/4 (60 mẫu), giữ warmup=1. Không thay 240 mẫu hoặc biểu đồ chính bằng đợt mới. Kết quả đợt kiểm lại:

| n | Cấu hình kiểm lại | S trong đợt kiểm lại | IQR/median par |
|---|---|---|---|
| 1,000,000 | simd / 4 | 7.438 | 16.4% |
| 10,000,000 | simd / 4 | 6.998 | 2.7% |

Độ phân tán giảm ở đợt kiểm lại, nhưng đây là kiểm tra sau đo, không chứng minh các cấu hình khác có cùng độ ổn định. [CSV chẩn đoán](../../results/day2/stability_recheck/), [quy tắc chọn](../../../docs/tv3/day2/evidence/stability_recheck.json).

Ở n=10⁸, block_simd/4 nhanh nhất trong ma trận với S≈7,59; tăng lên 8 hoặc 11 thread không giảm median thêm. Quan sát này phù hợp với chi phí OpenMP, chia việc và giới hạn truy cập bộ nhớ, nhưng chưa có bộ đếm phần cứng để phân định nguyên nhân. SIMD/reduction thay cách thực hiện baseline seq; E>1 bao gồm lợi ích vector hóa và không được diễn giải là hiệu suất mở rộng thread thuần. Băng thông hiệu dụng tính theo dữ liệu thuật toán, có thể phản ánh cache, không phải phép đo trực tiếp băng thông RAM.

M3 Pro có lõi hỗn hợp; 11 vCPU không phải 11 lõi hiệu năng bằng nhau. Không khóa governor/xung/nhiệt độ hoặc đóng tự động mọi ứng dụng nền; benchmark hai bài và sanitizer không chạy đồng thời trong quy trình TV3. Kết quả áp dụng môi trường đã ghi, không suy rộng sang Windows/x86 hoặc máy khác.

## Tái lập và tình trạng review

Từ gốc kho: `bash scripts/tv3/docker.sh day2 bai1`, sau đó `bash scripts/tv3/docker.sh day2 recheck` nếu cần chẩn đoán theo quy tắc, và `bash scripts/tv3/docker.sh day3 report` để dựng lại bản thảo. Stage benchmark sẽ chạy lại phép đo; không cần chạy lại nếu chỉ muốn dựng báo cáo từ CSV đã công bố. Cần chuẩn bị image/clone theo [README ngày 1](../../../docs/tv3/day1/README.md).

Bản thảo do TV3 chuẩn bị, còn chờ TV1/TV2 review; không tự đánh dấu nghiệm thu hoặc thay phần phân tích thuật toán của thành viên khác.
