# Bài 1 — Phạm vi và quyết định kỹ thuật (tích vô hướng 2 vector)

> Chủ sở hữu: TV1. Cập nhật khi có quyết định mới (ghi ngày, người quyết).
> Đề (A1, bài thực hiện chung): "Thực hiện bài tính tích vô hướng của 2 vecto". Áp dụng mọi yêu cầu chung ở mục B, B.1, B.2 của đề.

## Bài toán
Cho hai vector a, b gồm n số thực double, tính s = Σ a[i]·b[i]. Mỗi phần tử đọc 16 byte, 2 phép tính dấu phẩy động → **bị giới hạn bởi băng thông bộ nhớ**, nên speedup thường bão hòa sớm; đây là điểm cần phân tích trong báo cáo.

## Phạm vi
- Có: bản tuần tự; các biến thể OpenMP (`reduction`, `simd`, `block + simd`; tùy chọn bản cộng bù sai số); đo thời gian theo phạm vi (khởi tạo dữ liệu, I/O, tính toán, tổng); speedup/efficiency theo số thread và kích thước; ≥ 3 kích thước (có một kích thước đủ lớn); ≥ 5 lần/cấu hình (median, min–max, IQR, độ lệch chuẩn); kiểm thử; báo cáo; slide.
- Ghi chú: nhóm đã có mã chạy được (thư mục Drive `TTSS_20261/…/Nhan_VoHuong`). Khung này chỉ **tổ chức lại** mã đó theo yêu cầu kho Git; nội dung mã do nhóm đưa vào và phải hiểu từng dòng.

## Quyết định (đã chốt)
| # | Quyết định | Lựa chọn | Ngày | Người quyết | Lý do |
|---|---|---|---|---|---|
| D1 | Kiểu dữ liệu | `double` | 09/12/2026 | Lê Thanh Tùng | Khớp mã hiện có |
| D2 | Các biến thể bắt buộc | `seq`, `omp` (reduction), `simd`, `block_simd` | 09/12/2026 | Lê Thanh Tùng | Khớp mã hiện có; đủ để so sánh reduction, vector hóa và chia khối |
| D3 | Biến thể `comp` (cộng bù) | Tùy chọn, **không** đưa vào benchmark chính. Nếu đã cài thì đo thêm 1 cấu hình 1 thread để so sai số và thời gian; nếu chưa thì phân tích lý thuyết | 09/12/2026 | Lê Thanh Tùng | Không làm tăng rủi ro tiến độ; vẫn có phần phân tích sai số |
| D4 | Dung sai kiểm đúng | \|lỗi\| ≤ n·2⁻⁵³·Σ\|aᵢbᵢ\|; số nguyên phải khớp chính xác | 09/12/2026 | Lê Thanh Tùng | Xem 02_variants_accuracy |
| D5 | Block size của `block_simd` | Mặc định 4096 phần tử (32 KiB mỗi mảng); khảo sát {1024, 4096, 16384, 65536} | 09/12/2026 | Lê Thanh Tùng | Khối vừa cache L1/L2 nhưng đủ lớn để bù chi phí lập lịch; chọn bằng số đo thật |
| D6 | Ba kích thước n | 10⁶ (hai vector 16 MB), 10⁷ (160 MB), 10⁸ (1,6 GB) | 09/12/2026 | Lê Thanh Tùng | Từ mức có thể nằm trong cache L3 tới mức vượt xa cache; 1,6 GB vừa RAM WSL 7,6 GiB |
| D7 | Máy benchmark chính thức | Cùng máy với bài 2 (xem D10 trong `bai2-huffman/docs/00_scope.md`) | 09/12/2026 | Lê Thanh Tùng | Một máy cố định cho cả hai bài |
| D8 | Tag đóng băng | `bai1-v1.0` | 09/12/2026 | Lê Thanh Tùng | Benchmark chỉ chạy trên tag này |

## Ghi chú chuyển mã cũ vào khung
- Đưa `dot_product.cpp/h` và `random_generator.cpp/h` cũ vào `src/lib/`, thay phần thân hàm `throw` trong `dot_product.cpp`.
- Bỏ `<windows.h>`, `SetPriorityClass`, `SetThreadPriority` (chỉ chạy trên Windows, làm kho không build được trên Linux). Nếu muốn nâng ưu tiên tiến trình khi đo, ghi rõ cách làm theo từng hệ điều hành trong `docs/03_environment.md`.
- Đổi tham số kích thước từ `int` sang `size_t` (n ≥ 2³¹ gây tràn số).
- Chương trình đo trong mã cũ nhập tay (`std::cin`); khung dùng tham số dòng lệnh để script chạy được tự động.
