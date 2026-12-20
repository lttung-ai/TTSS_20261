# 00 — Phạm vi và quyết định kỹ thuật

> Chủ sở hữu: TV1. Hạn: ngày 2 của kế hoạch (T1-02). Cập nhật khi có quyết định mới; ghi ngày và người quyết.

## Bài toán
Nén/giải nén dữ liệu bằng mã Huffman (đề chủ đề 11). Bài chung (tích vô hướng 2 vector).

## Phạm vi
- Có: bản tuần tự, bản song song OpenMP, đo thời gian theo pha, benchmark (≥3 kích thước, ≥5 lần/cấu hình), phân tích speedup/efficiency, kiểm thử, báo cáo, slide.
- Không (trừ khi nhóm bổ sung có chủ đích): GPU/MPI, nén thích nghi nhiều khối với cây riêng từng chunk, tối ưu SIMD sâu.

## Quyết định (điền khi chốt)
| # | Quyết định | Lựa chọn | Ngày | Người quyết | Lý do |
|---|---|---|---|---|---|
| D1 | Ngôn ngữ / chuẩn | C++17 | 22/11 | Lê Thanh Tùng | Theo kế hoạch |
| D2 | Song song | OpenMP | 22/11 | Lê Thanh Tùng | Theo kế hoạch |
| D3 | Compiler + phiên bản | g++ (Ubuntu 15.2.0-16ubuntu1) 15.2.0 | | | |
| D4 | Cờ tối ưu | `-O3` (không `-march=native` trừ khi ghi rõ) | | | Dễ tái lập |
| D5 | Cây Huffman | Một cây toàn cục cho cả file | | | Đơn giản; đổi phải sửa format |
| D6 | Mã chuẩn tắc (canonical) | Có | | | Header gọn, giải mã bằng bảng tra |
| D7 | Độ dài mã tối đa | 15 bit (xem 02_format_spec) | | | Bảng tra 2^15 phần tử |
| D8 | Chunk mặc định | 1 MiB | | | Khảo sát lại ở T3-11 |
| D9 | Xử lý byte biên chunk | Mặc định `pad`; `or` là phương án so sánh | | | Xem R02 |
| D10 | Máy benchmark chính thức | Máy ảo KVM 2 vCPU (Intel Xeon 2,30 GHz, 7,8 GiB RAM, Ubuntu 24.04, g++ 13.3.0): xem [04_environment.md](04_environment.md) | 20/12 | Lê Thanh Tùng | Một máy cố định cho cả hai bài (R03). Số đo trên Mac M3 Pro/Docker (TV3) và Windows (TV2) chỉ để tham khảo |

## Môi trường
Xem [04_environment.md](04_environment.md).
