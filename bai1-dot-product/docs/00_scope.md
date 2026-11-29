# Bài 1 — Phạm vi và quyết định kỹ thuật (tích vô hướng 2 vector)

> Chủ sở hữu: TV1. Cập nhật khi có quyết định mới (ghi ngày, người quyết).
> Đề (A1, bài thực hiện chung): "Thực hiện bài tính tích vô hướng của 2 vecto". Áp dụng mọi yêu cầu chung ở mục B, B.1, B.2 của đề.

## Bài toán
Cho hai vector a, b gồm n số thực double, tính s = Σ a[i]·b[i]. Mỗi phần tử đọc 16 byte, 2 phép tính dấu phẩy động → **bị giới hạn bởi băng thông bộ nhớ**, nên speedup thường bão hòa sớm; đây là điểm cần phân tích trong báo cáo.

## Phạm vi
- Có: bản tuần tự; các biến thể OpenMP (`reduction`, `simd`, `block + simd`; tùy chọn bản cộng bù sai số); đo thời gian theo phạm vi (khởi tạo dữ liệu, I/O, tính toán, tổng); speedup/efficiency theo số thread và kích thước; ≥ 3 kích thước (có một kích thước đủ lớn); ≥ 5 lần/cấu hình (median, min–max, IQR, độ lệch chuẩn); kiểm thử; báo cáo; slide.
- Ghi chú: nhóm đã có mã chạy được (thư mục Drive `TTSS_20261/…/Nhan_VoHuong`). Khung này chỉ **tổ chức lại** mã đó theo yêu cầu kho Git; nội dung mã do nhóm đưa vào và phải hiểu từng dòng.

## Quyết định (điền khi chốt)
| # | Quyết định | Lựa chọn | Ngày | Người quyết | Lý do |
|---|---|---|---|---|---|
| D1 | Kiểu dữ liệu | `double` | [điền] | [điền] | Khớp mã hiện có |
| D2 | Các biến thể bắt buộc | seq, omp_reduction, omp_simd, block_simd | | | Khớp mã hiện có |
| D3 | Biến thể tùy chọn (cộng bù/pairwise) | [có/không] | | | Phân tích sai số |
| D4 | Dung sai kiểm đúng | \|lỗi\| ≤ n·2⁻⁵³·Σ\|aᵢbᵢ\| | | | Xem 02_variants_accuracy |
| D5 | Block size mặc định của block_simd | [điền] | | | Khảo sát ở benchmark |
| D6 | Ba kích thước n (gợi ý 10⁶ / 10⁷ / 10⁸) | [điền theo RAM máy đo] | | | 8n byte mỗi vector |
| D7 | Máy benchmark chính thức | [điền] | | | Xem 03_environment |
| D8 | Tag đóng băng | `bai1-v1.0` | | | Benchmark chỉ chạy trên tag này |

## Ghi chú chuyển mã cũ vào khung
- Đưa `dot_product.cpp/h` và `random_generator.cpp/h` cũ vào `src/lib/`, thay phần thân hàm `throw` trong `dot_product.cpp`.
- Bỏ `<windows.h>`, `SetPriorityClass`, `SetThreadPriority` (chỉ chạy trên Windows, làm kho không build được trên Linux). Nếu muốn nâng ưu tiên tiến trình khi đo, ghi rõ cách làm theo từng hệ điều hành trong `docs/03_environment.md`.
- Đổi tham số kích thước từ `int` sang `size_t` (n ≥ 2³¹ gây tràn số).
- Chương trình đo trong mã cũ nhập tay (`std::cin`); khung dùng tham số dòng lệnh để script chạy được tự động.
