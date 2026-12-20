# Bàn giao ngày 2 cho TV1/TV2

Máy đo: Mac M3 Pro/Docker của ngày 1, được TV3 xác nhận trong hội thoại ngày 16/12/2026. Clone/tag/SHA và thông tin compiler/affinity có trong các JSON môi trường. Review của TV1/TV2 chưa được tự đánh dấu đạt.

## Sản phẩm

- Kiểm thử Huffman `v0.2` theo thread/schedule; các lượt tất định, file hỏng và file 600 MiB có SHA-256/offset thực.
- Sanitizer trên đúng nguồn `e4bd8d3437bd1f9122898cbf8e0dcd03bbc6dcad`; log tự chạy tách với log TV2 đã đối chiếu.
- Pilot text 10 MiB/random 100 MiB, static/dynamic; CSV/biểu đồ và thống kê kiểm lại độc lập.
- Benchmark bài 1 trên `bai1-v1.0` / `6cf2ac06bf2a8df48480d7023b6f5d71342d6d43`; ba kích thước, năm lần/cấu hình, seq và ba biến thể OpenMP.

Kết quả/đường dẫn chính xác trong [STATUS.md](STATUS.md). TV2 có thể dùng số liệu pilot để xem ảnh hưởng số chunk, số thread và phần giải mã seq/par 1 thread. Chênh lệch decoder không được diễn giải hoàn toàn thành lợi ích của nhiều thread. Các chỉ số trên VM/CPU hỗn hợp cần trình bày đúng môi trường.

## Cần nhận để đo Huffman chính thức

TV1 review và chốt SHA phát hành; TV2 kiểm lại đúng SHA, gắn `v1.0`, bàn giao log cuối (Release, test biên/Q16, TSan/ASan), ghi H09. TV3 đối chiếu tag, SHA, Git sạch và bộ đo trước khi bắt đầu benchmark chính thức. Chưa tự tạo tag hoặc ghi nhận đã nhận bàn giao.

Không đóng các issue dài hạn chỉ vì có CSV/log: T3-10/T3-11/T3-13 và các sản phẩm báo cáo cuối còn phụ thuộc ngày 3/4. Các file trạng thái ngày 1 được giữ nguyên như một snapshot, đọc hồ sơ ngày 2 để biết tiến độ mới nhất.
