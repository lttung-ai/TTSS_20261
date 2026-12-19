# Bài 1 — Đặc tả biến thể, độ chính xác và quy tắc đo

> Chủ sở hữu: TV1/TV2. **Bản NHÁP do AI đề xuất**; nhóm chốt và sửa cho khớp với cài đặt thật.

## 1. Biến thể và tên (khớp CLI `dotprod --variant ...`)
| `--variant` | Hàm | Mô tả |
|---|---|---|
| `seq` | `dot_product_seq` | Vòng lặp tuần tự thuần, không pragma; **mốc** để tính speedup |
| `omp` | `dot_product_omp_reduction` | `parallel for reduction(+:sum)` |
| `simd` | `dot_product_omp_simd` | `parallel for simd reduction(+:sum)` |
| `block_simd` | `dot_product_omp_block_simd(…, block)` | Chia block, tính tổng SIMD cho từng block rồi gộp bằng OpenMP reduction. `--block 0` dùng 2048 phần tử. |
| `comp` | `dot_product_compensated` | (tùy chọn) cộng bù sai số |

### Rà soát P1-04

- `omp` chia vòng lặp theo phần tử và dùng tổng riêng của mỗi luồng. `simd` thêm phép gộp cho các làn SIMD. Cả hai dùng `schedule(static)`.
- `block_simd` chia theo block, giới hạn block cuối theo số phần tử còn lại và chỉ tạo nhóm đa luồng khi có ít nhất hai block. Mỗi block tính tổng cục bộ rồi gộp qua reduction. Cách này tránh việc các luồng cùng ghi vào các ô liền kề trong một mảng tổng tạm.
- CLI dùng `static` cho `block_simd` khi không đặt `OMP_SCHEDULE`. Đặt `OMP_SCHEDULE=dynamic,1` để mỗi luồng nhận một block mỗi lần phân việc. Số `1` ở đây tính theo block, còn `--block` tính theo phần tử.
- Đề xuất để TV1 duyệt: giữ `comp` ngoài phạm vi P1-04. Dùng đáp án cộng bù Neumaier sẵn có để kiểm độ chính xác. Chỉ bổ sung `comp` riêng nếu nhóm cần đo chi phí đổi lấy độ chính xác cao hơn.

## 2. Độ chính xác (kiểm đúng)
- Cộng dấu phẩy động không có tính kết hợp: song song đổi thứ tự cộng, nên **kết quả có thể khác ở bit cuối** giữa các biến thể và giữa các số thread (đôi khi giữa các lần chạy).
- **Đáp án tham chiếu**: cộng bù Neumaier trong `long double` (`src/lib/reference.cpp`) và `math.fsum` (Python, độc lập) cho dữ liệu mẫu.
- **Dung sai** dùng trong kiểm thử: `|s_tính − s_ref| ≤ n · 2⁻⁵³ · Σ|aᵢbᵢ|` (chặn sai số làm tròn của phép cộng tuần tự; cộng song song/theo cặp thường nhỏ hơn).
  Không dùng sai số tương đối `|Δ|/|s|` khi `s` gần 0 do triệt tiêu (dữ liệu có dấu), vì khi đó chuẩn này vô nghĩa.
- Các trường hợp **số nguyên** (tổng < 2⁵³) phải **khớp chính xác** ở mọi biến thể (mọi thứ tự cộng cho cùng kết quả).
- Ghi vào báo cáo: kết quả có giống từng bit giữa các lần chạy không (test in dòng `INFO … repeat x5`).

## 3. Dữ liệu vào
- Vector sinh **tất định** theo `(seed, stream, chỉ số)` bằng hàm băm splitmix64: cùng `--n`, `--seed` cho cùng dữ liệu với **mọi số thread** → so sánh công bằng và tái lập.
- Giá trị phân phối đều trong [0, 100) (giống mã đo hiện có). Có thể đổi khoảng giá trị nhưng phải ghi lại.
- Dữ liệu mẫu nhỏ ở `data/sample/` (do `scripts/gen_vectors.py` sinh, kèm đáp án `expected.json`).

## 4. Quy tắc đo
- **Chỉ tính thời gian phần compute** cho speedup/efficiency; thời gian khởi tạo vector (`t_init`) và I/O (`t_io_read`) ghi riêng, `t_total` = tổng ba phần.
- **Khởi động nóng** (`--warmup`, mặc định 1 lần) trước khi đo; chống tối ưu bỏ phép tính bằng biến `volatile`.
- Mỗi cấu hình chạy ≥ 5 **lần tiến trình** (`run_bench.py --reps 5`); báo median + min–max + IQR + độ lệch chuẩn.
- speedup = median(t_compute của `seq`, cùng n) / median(t_compute của cấu hình song song);  efficiency = speedup / số thread.
- Băng thông hiệu dụng = 16·n byte / t_compute; GFLOPS = 2·n / t_compute / 10⁹.
- Số thread: 1, 2, 4, … tới số lõi vật lý và số luồng logic của máy (ghi rõ SMT).
- Benchmark chính thức chạy trên mã đóng băng (tag `bai1-v1.0`), một máy cố định, không chạy ứng dụng khác.
- Ghi rõ nếu đã bật/tắt `-O3`, `-march=native`, `-ffast-math` (ảnh hưởng thứ tự cộng và kết quả).

## 5. Quyết định đã chốt (09/12/2026)
- **Biến thể `comp`:** tùy chọn; không nằm trong benchmark chính. Nếu cài thì đo thêm một cấu hình 1 thread để so sánh sai số và thời gian với `seq`; nếu không cài thì phân tích bằng lý thuyết.
- **Kích thước n:** 10⁶, 10⁷, 10⁸ phần tử (hai vector lần lượt 16 MB, 160 MB, 1,6 GB); mức lớn nhất vừa bộ nhớ của máy đo.
- **Khảo sát block size:** {1024, 4096, 16384, 65536} phần tử cho `block_simd`; mặc định 4096.
- **Số thread:** 1, 2, 4, 6, 8, 12, 14, 16, 20 (máy có 14 lõi vật lý, 20 luồng logic; xem docs/03_environment.md).
