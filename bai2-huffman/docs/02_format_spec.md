# 02 — Đặc tả định dạng file nén (`.huf`)

> Chủ sở hữu: TV1. Hạn chốt: ngày 5 (T1-04, bàn giao H01). TV2 và TV3 phải đọc và xác nhận trước khi code.
> Bản **NHÁP do AI đề xuất** (ghi AI_USAGE.md mục 2), **đã chốt các quyết định ở mục 7**. Từ khi cả nhóm xác nhận (H01),
> **không đổi tùy tiện**: đổi định dạng kéo theo sửa cả mã hóa lẫn giải nén (rủi ro R01).

## 1. Quy ước chung
- Mọi số nguyên nhiều byte: **little-endian**.
- Bit trong dòng nén: ghi **MSB trước** trong mỗi byte (bit đầu tiên của dòng nằm ở bit 7 của byte 0).
- Mọi kích thước/offset dùng **64-bit không dấu** (file lớn: tổng bit nén có thể vượt 2^32).

## 2. Bố cục file

| Offset | Kích thước | Trường | Ghi chú |
|---|---|---|---|
| 0 | 4 | `magic` | ASCII `HUFP` |
| 4 | 1 | `version` | `1` |
| 5 | 1 | `flags` | bit0: `0` = `pad` (mỗi chunk bắt đầu ở ranh giới byte), `1` = `pack` (chunk nối liên tục theo bit). Các bit khác = 0 |
| 6 | 2 | `reserved` | `0` |
| 8 | 8 | `original_size` | số byte dữ liệu gốc |
| 16 | 4 | `chunk_size` | số byte gốc mỗi chunk (chunk cuối có thể ngắn hơn); phải > 0 nếu `original_size` > 0 |
| 20 | 8 | `num_chunks` | = ceil(`original_size` / `chunk_size`); = 0 nếu file rỗng |
| 28 | 8 | `payload_bits` | tổng số bit hữu ích của dòng nén (không tính padding) |
| 36 | 1 | `max_code_len` | độ dài mã tối đa đã dùng (≤ 15) |
| 37 | 256 | `code_len[256]` | độ dài mã của từng giá trị byte 0..255; `0` = không xuất hiện |
| 293 | 8 × `num_chunks` | `chunk_bit_offset[]` | offset bit (tính từ đầu payload) nơi chunk i bắt đầu; tăng ngặt theo i (trừ chunk rỗng) |
| tiếp | 4 | `header_crc32` | CRC-32 (đa thức IEEE) của mọi byte từ offset 0 đến ngay trước trường này |
| tiếp | ceil(`payload_bits`/8) hoặc hơn | `payload` | dòng bit đã nén (xem §5) |

Kích thước header = 293 + 8·`num_chunks` + 4 byte (khi chunk 1 MiB và file 1 GiB: ~8 KiB, không đáng kể).

## 3. Mã chuẩn tắc (canonical Huffman)
Chỉ lưu độ dài mã. Gán mã: sắp ký hiệu theo (độ dài tăng, giá trị byte tăng); mã đầu tiên của độ dài ngắn nhất là 0;
mã kế = (mã trước + 1), khi sang độ dài lớn hơn thì dịch trái bằng hiệu độ dài. Bộ giải mã dựng lại bảng từ `code_len`.

## 4. Độ dài mã tối đa và trường hợp suy biến
- `max_code_len` ≤ **15**. Nếu cây Huffman tự nhiên sâu hơn, phải giới hạn theo cách ở dòng kế tiếp.
  256 ký hiệu luôn thỏa được với 15 bit.
- **Cách giới hạn độ dài mã** (phương pháp của bzip2, đơn giản và luôn cho mã đầy): dựng cây; nếu độ sâu lớn nhất > 15 thì với mọi ký hiệu có tần suất f > 0 đặt `f ← 1 + f/2` (chia nguyên) rồi dựng lại cây; lặp đến khi độ sâu ≤ 15. Dùng tần suất đã thu nhỏ **chỉ để tính độ dài mã**; histogram gốc không đổi. Kết quả tất định và luôn thỏa Kraft bằng 1 (khi có ≥ 2 ký hiệu).
- **Quy tắc phá hòa** khi dựng cây (để mọi cách chạy cho cùng kết quả): ưu tiên nút có tần suất nhỏ hơn; nếu bằng nhau,
  ưu tiên nút có giá trị byte nhỏ nhất trong cây con; nút lá đứng trước nút trong. Bản song song và tuần tự phải dùng đúng quy tắc này.
- File rỗng: `original_size = 0`, `num_chunks = 0`, mọi `code_len = 0`, `payload_bits = 0`, không có payload.
- Chỉ **một** loại byte (kể cả file 1 byte): gán độ dài 1 cho ký hiệu đó (mã `0`); `payload_bits = original_size`.

## 5. Payload và byte biên giữa hai chunk
- Chế độ `pad` (mặc định): chunk i bắt đầu ở bit offset là bội của 8; cuối chunk được đệm bit `0` cho tròn byte.
  `payload_bits` chỉ tính bit hữu ích; kích thước payload = byte kết thúc của chunk cuối.
  Dễ song song (mỗi chunk ghi vùng byte riêng, không tranh chấp), đổi lại tốn tối đa 7 bit/chunk.
- Chế độ `pack`: chunk nối liên tục; byte biên có thể chứa bit của 2 chunk → ghi bằng atomic OR hoặc 2 pha (ghép byte biên sau).
- Bộ giải nén luôn dùng `chunk_bit_offset[i]` để bắt đầu giải mã chunk i, và biết cần giải `chunk_size` ký hiệu (chunk cuối: phần dư).

## 6. Kiểm tra khi đọc (file hỏng phải báo lỗi rõ ràng, không crash — Q13)
1. Đủ byte cho phần header; `magic` đúng; `version` = 1; `reserved` = 0; `flags` hợp lệ.
2. `header_crc32` khớp.
3. `max_code_len` ≤ 15 và mọi `code_len[i]` ≤ `max_code_len`; thỏa Kraft (tổng 2^-len ≤ 1; bằng 1 nếu có ≥ 2 ký hiệu).
4. `num_chunks` = ceil(`original_size` / `chunk_size`); `chunk_bit_offset` không giảm và nằm trong [0, `payload_bits`].
5. Kích thước payload thực ≥ ceil(`payload_bits`/8); khi giải mã không đọc vượt payload; mã không khớp bảng → lỗi.
6. Kết thúc: số byte giải ra = `original_size`.

## 7. Quyết định đã chốt (do TV1 chọn phương án tốt nhất; TV2, TV3 xác nhận trên pull request)

| # | Câu hỏi | Quyết định | Lý do |
|---|---|---|---|
| 1 | `max_code_len` | **15** | Bảng tra giải mã 2^15 phần tử (64 KiB với `uint16_t`) vừa trong cache L2; 256 ký hiệu luôn mã hóa được với 15 bit |
| 2 | `header_crc32` | **Có** | Phát hiện header hỏng (Q13) ngay từ đầu, chi phí không đáng kể |
| 3 | Chế độ byte biên | **Cài `pad` trước**; `pack` (atomic OR) chỉ làm nếu còn thời gian, dùng để so sánh ở T3-11 | `pad` không tranh chấp giữa các thread, dễ chứng minh đúng |
| 4 | `chunk_size` mặc định | **1 MiB** | Header mỗi chunk chỉ 8 byte (~0,0008%). File 100 MB cho ≈ 100 chunk, file 1 GB cho ≈ 1000 chunk (đủ cho 20 luồng); file 10 MB chỉ được ≈ 10 chunk nên cần chunk nhỏ hơn (≤ 128 KiB). Khảo sát lại ở T3-11 |
