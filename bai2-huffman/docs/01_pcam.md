# 01 — Thiết kế song song theo PCAM

> Chủ sở hữu: TV1 (review: TV2). Hạn: ngày 4 (T1-03).
> **Đây là bản NHÁP do AI đề xuất làm điểm xuất phát** (ghi trong AI_USAGE.md mục 2). Nhóm phải đọc, phản biện, sửa
> cho đúng với cài đặt thật và tự giải thích được từng ô.

## Bốn pha của thuật toán
1. **Histogram** — đếm tần suất 256 giá trị byte trên toàn bộ dữ liệu.
2. **Dựng mã** — dựng cây Huffman từ 256 tần suất, giới hạn độ dài mã, sinh canonical code.
3. **Mã hóa** — thay mỗi byte bằng mã, ghi liên tiếp theo bit.
4. **Giải nén** — đọc dòng bit, tra bảng giải mã, ghi lại byte gốc.

## Bảng PCAM

| Pha | Partition (chia) | Communication (trao đổi) | Agglomeration (gộp) | Mapping (gán) |
|---|---|---|---|---|
| Histogram | Mỗi byte là 1 tác vụ đếm; dữ liệu chia theo mảng | Cập nhật bộ đếm dùng chung (xung đột) hoặc không (bộ đếm cục bộ) | Gộp thành khối theo thread; 2 phương án: `atomic` trên mảng 256 hoặc histogram cục bộ + reduction | `omp for` (static) trên các khối; reduction cuối |
| Dựng mã | Chỉ 256 ký hiệu — khối lượng rất nhỏ | Không đáng kể | Giữ **tuần tự** (1 thread) | Thread chính; chi phí tính vào phần tuần tự (Amdahl) |
| Mã hóa | Dữ liệu chia thành chunk độc lập | Cần **bit offset** đầu mỗi chunk (prefix sum trên tổng bit từng chunk); byte biên giữa 2 chunk | Mỗi chunk gán cho 1 thread; 2 bước: tính số bit từng chunk → prefix sum → ghi | `omp for schedule(static\|dynamic)` trên chunk; chunk cuối có thể ngắn |
| Giải nén | Mỗi chunk giải mã độc lập từ bit offset trong header | Chỉ đọc header (offset, độ dài mã); không phụ thuộc giữa chunk | Chunk → thread; mỗi thread ghi vùng đầu ra riêng (biết nhờ `chunk_size`) | `omp for` trên chunk |

## Sơ đồ phụ thuộc dữ liệu (điền/vẽ lại)
```
file vào ──► histogram (song song) ──reduction──► dựng mã (tuần tự) ──► bảng mã + độ dài
                                                                 │
        ┌────────────────────────────────────────────────────────┘
        ▼
 tính bit từng chunk (song song) ─► prefix sum offset ─► ghi bit theo offset (song song) ─► file nén
```

## Điểm cần nhóm tự phân tích (đừng để nguyên)
- [ ] Ảnh hưởng chunk size tới cân bằng tải, overhead (header 8 byte/chunk) và compression ratio.
- [ ] Chi phí `pad` (mất tối đa 7 bit/chunk) so với `or` (tranh chấp ở byte biên).
- [ ] Giới hạn Amdahl: I/O, dựng mã, prefix sum, header.
- [ ] Bộ nhớ phụ: buffer đầu ra từng chunk, bảng giải mã dùng chung.
- [ ] Tính xác định: kết quả không phụ thuộc số thread (quy tắc phá hòa trong cây Huffman).
