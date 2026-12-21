# Bàn giao cuối ngày 1

## Phiên bản đã khóa cho kiểm chứng

| Phần | Tag | SHA nguồn |
|---|---|---|
| Tích vô hướng | `bai1-v1.0` | `6cf2ac06bf2a8df48480d7023b6f5d71342d6d43` |
| Huffman, chuẩn bị và test seq | `v0.2` | `e4bd8d3437bd1f9122898cbf8e0dcd03bbc6dcad` |

`main` có thể vẫn chứa khung ở một số phần; không build trực tiếp `main` rồi gắn nhãn như tag trên. Công cụ ngày 1 tự kiểm SHA thay vì chỉ tin tên tag.

## Cần TV1/TV2 xác nhận

- **TV1:** review hướng giải mã seq/par và chốt SHA phát hành Huffman; xác nhận máy chính thức cùng TV3.
- **TV2:** bàn giao `v1.0` cùng SHA, log kiểm thử và TSan/ASan trên đúng bản phát hành; xử lý các điểm liên quan thuật toán nếu xuất hiện lỗi.
- **Đề nghị hạn bàn giao:** cuối ngày 2 của kế hoạch. Đây là đề nghị, **chưa được TV1/TV2 xác nhận**; không tự tạo hay di chuyển tag `v1.0`.
- **TV1/TV2:** review dữ liệu mẫu, manifest, biên bản công cụ và minh chứng ngày 1. Task chỉ nghiệm thu khi có review thật và người xác nhận.

Nguồn bàn giao hiện tại: [H05](https://github.com/lttung-ai/TTSS_20261/blob/feature/tv2-t2-09/bai2-huffman/docs/05_handoff_h05.md), [H09](https://github.com/lttung-ai/TTSS_20261/blob/feature/tv2-t2-10/bai2-huffman/docs/06_handoff_h09.md).

## Công việc để lại ngày 2

1. Chạy Huffman par với 1/2/4/8 thread, static/dynamic; đối chiếu seq và kiểm tất định.
2. Chạy Q16 600 MiB và đọc offset thực vượt `2^32`; kiểm lại log sanitizer theo SHA.
3. Chạy benchmark thử, kiểm số mẫu và thống kê; trao đổi điểm nghẽn với TV2.
4. Đo bài 1 trên `bai1-v1.0`; nhận `v1.0` trước benchmark chính thức Huffman.

Các việc trên chưa được thực hiện trong ngày 1. Nhận xét từ rà soát tĩnh không được coi là lỗi thuật toán đã tái hiện. Nếu chưa có `v1.0`, benchmark chính thức Huffman tiếp tục BLOCKED.
