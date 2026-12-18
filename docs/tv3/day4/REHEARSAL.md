# Kịch bản tổng duyệt thực nghiệm

## Lượt 1: trình bày khoảng 6 phút

| Slide | Thời gian | Điểm cần nói |
|---|---:|---|
| 1. Thực nghiệm | 25 giây | Giới thiệu tích vô hướng và Huffman. Nêu phạm vi số liệu của từng bài. |
| 2. Môi trường và cách đo | 55 giây | Cùng Mac/Docker. Tích vô hướng so thời gian `compute`, Huffman so thời gian tổng cho từng thao tác. |
| 3. Kiểm đúng | 60 giây | Giải thích round-trip SHA-256, ca 600 MiB và hai lỗi Q13 có phạm vi phiên bản riêng. |
| 4. Tích vô hướng | 70 giây | Nêu 7,59× ở `n=10⁸`, `block_simd`, 4 luồng. Giải thích IQR và lợi ích SIMD trong tỷ số so với seq. |
| 5. Huffman | 65 giây | Nêu cả hai baseline `seq` và `par1`, giải thích vì sao chúng cho tỷ số khác nhau. |
| 6. Khảo sát và kết luận | 60 giây | Nêu cấu hình của khảo sát thử, giới hạn chọn chunk và các mục cần cập nhật khi có `v1.0`. |

## Lượt 2: hỏi đáp chéo

| Câu hỏi | Ý chính cần giải thích |
|---|---|
| Vì sao so SHA-256 sau giải nén? | So cùng kích thước và mã băm của nội dung ban đầu và nội dung giải nén. Chạy lại cùng cấu hình rồi so byte file nén là phép kiểm tính tất định riêng. |
| Median, IQR và min–max khác nhau thế nào? | Median mô tả trung tâm, IQR là Q3−Q1 của nửa giữa, min–max cho thấy toàn dải đã quan sát. Xem cả ba trước khi diễn giải chênh lệch nhỏ. |
| Speedup và efficiency dùng mẫu số gì? | `S=T_seq/T_par`, `E=S/p`. Bài 1 dùng compute, Huffman dùng tổng theo từng thao tác. Có thể thêm `G=T_par1/T_par(p)` khi hai đường triển khai khác nhau. |
| Vì sao IQR cao ở hai cỡ nhỏ của Bài 1? | Đoạn tính ngắn khiến nhiễu hệ thống có tỷ trọng lớn hơn. Lượt đo lại 15 lần giúp kiểm độ ổn định cho hai cấu hình đã chọn, phạm vi hẹp hơn ma trận chính. |
| Ca 600 MiB xác nhận offset 64-bit ra sao? | Header ghi offset cuối 5.024.776.192 bit, lớn hơn 2³². Kiểm cả offset thực và SHA-256 sau giải nén. |
| `pad` tránh ghi đè byte tại biên chunk thế nào? | Mỗi chunk bắt đầu ở byte riêng sau khi đệm. Các worker ghi vào vùng byte không chồng lấn. Chi phí là bit đệm và header offset. |
| Vì sao thêm luồng có thể chậm hơn? | Hạt việc nhỏ, chi phí tạo và đồng bộ luồng, giới hạn băng thông, pha nối tiếp và I/O đều có thể ảnh hưởng. Nêu yếu tố đã đo và yếu tố còn là giả thuyết. |
| Hai lỗi Q13 ảnh hưởng mốc phát hành thế nào? | Bộ cũ bỏ sót hai ca. Trên ứng viên, seq trả thành công và ghi đè đầu ra cho file hỏng. Cần kiểm mã lỗi và bảo toàn đầu ra trên SHA phát hành. |

Hai lượt là kịch bản chuẩn bị. Ghi ngày, người tham gia và góp ý khi nhóm đã thực hiện từng lượt.
