# 03 — Ghi chú nghiên cứu OpenMP cho Huffman

> T2-01 · Phụ trách TV2 · Review TV1

Luồng nén dự kiến là đếm tần suất song song → dựng một bảng mã Huffman chuẩn tắc cho cả file → tính số bit của từng chunk → tính vị trí bắt đầu → ghi bit song song. Bảng mã được dựng tuần tự từ 256 bộ đếm và dùng chung ở chế độ chỉ đọc.

## 1. Hai cách đếm tần suất byte

| Cách làm | Cách chia việc | Chi phí cần đo |
|---|---|---|
| Mảng dùng chung + `atomic` | Khởi tạo 256 bộ đếm về 0. Mỗi luồng đọc một phần dữ liệu và tăng bộ đếm tương ứng bằng `atomic update`. | Bộ nhớ phụ nhỏ. Khi nhiều luồng gặp cùng một byte, chúng phải cập nhật cùng một ô. Dữ liệu lệch mạnh về một vài giá trị dễ làm chi phí tranh chấp tăng. |
| Mảng riêng từng luồng + gộp | Mỗi luồng đếm vào 256 ô riêng. Chờ tất cả luồng đếm xong rồi cộng các mảng theo từng giá trị byte để có histogram chung. | Tốn 2 KiB mỗi luồng cho 256 bộ đếm 64 bit, chưa tính căn hàng. Bù lại, vòng lặp đếm tránh được cập nhật nguyên tử trên từng byte. Chi phí khởi tạo và gộp có thể đáng kể với file nhỏ. |

Nếu đặt các mảng riêng liên tiếp trong cùng một vùng nhớ, căn hàng và bố trí để hai luồng tránh ghi lên cùng một dòng cache. Hai luồng ghi vào các ô khác nhau trên cùng dòng cache vẫn có thể làm chậm nhau (false sharing).

Ở Q08, so sánh từng ô của cả hai histogram với bản tuần tự và kiểm tra tổng 256 ô bằng kích thước đầu vào. Chạy với 1, 2, 4, 8 luồng trên dữ liệu phân phối đều, lệch mạnh, rỗng và chỉ có một giá trị byte. Khi khảo sát T3-11, giữ nguyên dữ liệu, số luồng và máy giữa hai cách. Ghi riêng thời gian pha histogram, tính cả khởi tạo và gộp, rồi so median của ít nhất 5 lần chạy mỗi cấu hình.

## 2. Tính vị trí bit bằng tổng tiền tố

Với file có `N` byte và kích thước chunk `C > 0`, số chunk là `N / C + (N % C != 0)` theo phép chia nguyên. File rỗng có 0 chunk. Với `C = 1 MiB`, file 1 GiB có 1.024 chunk.

1. Tính song song `L[i]` bằng cách cộng độ dài mã của từng byte gốc thuộc chunk `i`. Mỗi lượt chỉ ghi vào một phần tử `L[i]`.
2. Đặt `S[i]` bằng `L[i]` ở chế độ `pack`, hoặc bằng `L[i]` làm tròn lên bội tiếp theo của 8 nếu còn dư ở chế độ `pad`.
3. Tính tổng tiền tố loại trừ. Chunk đầu bắt đầu ở bit 0. Vị trí của mỗi chunk sau bằng vị trí chunk trước cộng `S` của chunk trước.

Giữ riêng hai tổng 64 bit: `sum(L)` là số bit hữu ích ghi vào `payload_bits`, còn `sum(S)` dùng để tính dung lượng buffer. Số byte cần cấp phát là `sum(S) / 8 + (sum(S) % 8 != 0)`. Kiểm tra tràn khi làm tròn, cộng dồn và đổi sang kích thước cấp phát.

Đề xuất cho T2-04 là tính `L[i]` song song và lấy tổng tiền tố tuần tự ở mốc 1 MiB/chunk. Nếu phép đo ở chunk nhỏ cho thấy tổng tiền tố chiếm thời gian đáng kể, chia mảng `S` thành các đoạn, tính tổng tiền tố trong mỗi đoạn song song, rồi cộng tổng độ dài của các đoạn đứng trước vào offset của từng đoạn.

Ví dụ kiểm Q09 với `L = [3, 2, 4]` và ba chuỗi bit `101`, `11`, `0111`:

| Chế độ | Offset bắt đầu (bit) | Payload (hex) | Bit hữu ích |
|---|---|---|---|
| `pad` | `[0, 8, 16]` | `A0 C0 70` | 9 |
| `pack` | `[0, 3, 5]` | `BB 80` | 9 |

Q09 cũng cần kiểm mảng rỗng, chunk đã đủ byte và tổng vượt `2^32` bit. Có thể kiểm trường hợp cuối bằng mảng kích thước giả lập, không cần cấp phát payload lớn.

## 3. Thứ tự ghi bit và byte biên

Theo đặc tả, bit đầu tiên trong mỗi byte nằm ở vị trí cao nhất (MSB trước). Bit toàn cục `k` nằm trong byte `k / 8` và dùng mặt nạ `1 << (7 - k % 8)`.

- **`pad` (mặc định).** Khởi tạo buffer bằng 0 và ghi mỗi chunk vào vùng byte riêng. Các bit đệm cuối chunk giữ giá trị 0. Cách này không cần đồng bộ ở byte biên và tốn tối đa 7 bit đệm mỗi chunk.
- **`pack` (phương án so sánh).** Nối các chunk sát nhau theo bit. Một byte có thể chứa bit của nhiều chunk, như byte đầu trong ví dụ trên. Với cách `or`, khởi tạo buffer bằng 0 và dùng `atomic update` với phép OR cho **mọi** cập nhật vào byte dùng chung. Ghi thường chỉ ở byte do một chunk sở hữu. Một cách khác là lưu riêng mặt nạ của mỗi chunk rồi ghép sau khi tất cả luồng ghi xong. Kiểm riêng trường hợp nhiều chunk ngắn dùng chung một byte.

Ở T2-05, ưu tiên `pad` để có bản chạy đầu tiên. Với cùng bảng mã, kích thước chunk và chế độ ghi, so sánh file nén giữa bản tuần tự và song song. Kiểm tra nén rồi giải nén trên nhiều số luồng. Nếu bổ sung `or`, chạy thêm ThreadSanitizer trên các đầu vào có byte biên dùng chung (Q11).

### Quyết định T2-05

`encode_chunks` triển khai `pad`. Offset từ T2-04 xác định vùng byte mỗi chunk được ghi. Offset tiếp theo đánh dấu điểm kết thúc của vùng đó. Riêng chunk cuối, hàm tính số bit từ bảng mã để xác định kích thước payload. Các luồng đọc chung bảng mã và ghi vào những byte riêng, nên phần ghi không cần `atomic OR`. `--boundary or` thuộc phương án `pack` tùy chọn.

Ca kiểm `T2_05_encode` đối chiếu từng byte với ví dụ tính tay và bộ ghi tham chiếu tuần tự. Chạy `ctest --test-dir build -R T2_05 --output-on-failure` từ thư mục `bai2-huffman/` sau khi build. Khi tích hợp header, ghi tổng **bit hữu ích** vào `payload_bits` và dùng kích thước payload đã đệm để kiểm giới hạn offset, theo điểm cần TV1 chốt ở mục 4.

## 4. Giải nén theo chunk

Mỗi luồng bắt đầu tại `chunk_bit_offset[i]`, tra bảng giải mã chuẩn tắc từ T1-17 và ghi đúng số byte gốc của chunk vào vùng đầu ra riêng. Chunk cuối ghi số byte gốc còn lại. Giới hạn đọc ở offset chunk kế tiếp hoặc ở cuối payload thực đối với chunk cuối. Với `pack`, giới hạn chunk cuối còn phải tính đến số bit hữu ích. Khi tra bảng với ít bit còn lại, chỉ lấy các bit có sẵn và kiểm tra độ dài mã trả về nằm trong giới hạn. Nếu phát hiện mã sai hoặc thiếu bit trong vùng OpenMP, ghi nhận lỗi và báo sau khi các luồng kết thúc.

Ở chế độ `pad`, ví dụ mục 2 có offset 16 và chỉ 9 bit hữu ích. Trình đọc header hiện kiểm offset theo kích thước payload thực và yêu cầu căn byte. Bộ giải nén kiểm thêm padding toàn bit 0 và đối chiếu tổng bit đã dùng với `payload_bits` sau khi các luồng kết thúc.

T2-06 dùng bảng tra tiền tố dựng một lần từ mã chuẩn tắc. CLI giải nén định dạng `pad` do bản nén tuần tự tạo. Kiểm thử `T2_06_decode` còn dùng payload `pack` đã tách header để kiểm ranh giới bit dùng chung một byte. Chạy `ctest --test-dir build -R T2_06_decode --output-on-failure` từ thư mục `bai2-huffman/` sau khi build.

## 5. Lịch chia việc

Dùng `--schedule static` mặc định cho các vòng lặp tính kích thước bit, mã hóa và giải mã theo chunk. `--schedule dynamic` phân mỗi lượt một chunk. Bộ đếm histogram theo byte dùng `static`. Sau mỗi pha theo chunk, chương trình khôi phục thiết lập lịch OpenMP của luồng gọi. So sánh thời gian của hai lịch theo từng pha ở T3-11.

T2-07 nối các bước nén song song thành một lệnh CLI. Chế độ `pad` dùng chung định dạng với bản tuần tự. Header lưu tổng bit hữu ích và offset đã tính cả phần đệm ở từng chunk. Khi giải nén, kích thước chunk được lấy từ header.

## 6. Nguồn tham khảo

- OpenMP 5.1, §2.19.7, quy tắc cập nhật nguyên tử và phép OR. Đọc ngày 04/12/2026. [Atomic Construct](https://www.openmp.org/spec-html/5.1/openmpsu105.html)
- OpenMP 5.2, §5.5.8, bản sao riêng và phép gộp. Đọc ngày 04/12/2026. [Reduction Clause](https://www.openmp.org/spec-html/5.2/openmpsu52.html)
- OpenMP 5.1, §2.11.4, chia vòng lặp theo `static` và `dynamic`. Đọc ngày 04/12/2026. [Worksharing-Loop Construct](https://www.openmp.org/spec-html/5.1/openmpsu48.html)
- Tài liệu dự án về định dạng và kiểm thử. [Đặc tả file nén](02_format_spec.md) · [Danh sách ca kiểm thử](../tests/README.md)
