# 3. Cài đặt Huffman song song

Phần này mô tả bản `v0.2` tại commit `e4bd8d3437bd1f9122898cbf8e0dcd03bbc6dcad`. Hai chế độ tuần tự và song song dùng chung quy tắc tạo mã Huffman chuẩn tắc và định dạng file `HUFP`. Bản song song chia dữ liệu gốc thành các chunk, lưu vị trí bắt đầu từng chunk trong header và dùng OpenMP để xử lý các chunk độc lập. [Đặc tả file nén](../../docs/02_format_spec.md) · [Bàn giao phiên bản v0.2](../../docs/05_handoff_h05.md)

## 3.1. Các pha nén

Gọi `N` là số byte gốc, `B` là kích thước chunk và `C = ⌈N/B⌉` là số chunk. Chunk `i` lấy dữ liệu ở khoảng byte `[i × B, min((i + 1) × B, N))`. File rỗng có `C = 0`, còn chunk cuối có thể ngắn hơn `B`.

| Pha | Cách cài đặt |
|---|---|
| Đếm tần suất | `histogram_local` chia vòng lặp theo byte bằng `schedule(static)`. Mỗi luồng tăng 256 bộ đếm riêng. Sau vùng song song, chương trình cộng các histogram để thu tần suất toàn file. `histogram_atomic` dùng bộ đếm chung và được giữ để đối chiếu trong Q08. |
| Dựng mã chuẩn tắc | Luồng gọi dựng một bộ mã dùng chung từ tần suất toàn file, giới hạn độ dài mã ở 15 bit. Quy tắc phá hòa cố định giúp bản tuần tự và song song dựng cùng bộ mã. Với một ký hiệu duy nhất, mã là `0` dài một bit. |
| Tính độ dài và offset | Mỗi lượt OpenMP cộng độ dài mã của các byte thuộc một chunk và ghi kết quả vào phần tử tương ứng của `sizes`. Sau khi pha này kết thúc, `exclusive_prefix_sum` tính các offset bit 64 bit theo thứ tự chunk và kiểm tràn số. |
| Ghi payload và header | `encode_chunks` dùng bảng mã chung, ghi mỗi chunk vào vùng đã xác định. `compress_par` kiểm kích thước payload, tuần tự hóa header có CRC-32 rồi ghép header với payload. CLI đọc và ghi file tuần tự. |

Tham số `--threads` đặt số luồng yêu cầu và `--chunk` đặt số byte gốc mỗi chunk khi nén. Với các vòng lặp theo chunk, `--schedule static` là mặc định. `--schedule dynamic` cấp mỗi lượt một chunk khi luồng sẵn sàng. Lớp `ScopedChunkSchedule` đặt lịch cho vòng lặp `schedule(runtime)` và khôi phục lịch của luồng gọi sau khi pha kết thúc. Các vòng lặp theo chunk chạy tuần tự khi chỉ có một chunk. [Mã điều phối pha](../../src/par/par_codec.cpp) · [Histogram](../../src/par/histogram.cpp) · [Offset](../../src/par/offsets.cpp) · [Thiết lập lịch OpenMP](../../src/par/schedule.hpp)

## 3.2. Ranh giới chunk và thứ tự bit

Gọi `L[i]` là số bit mã hữu ích của chunk `i`. Chế độ `pad` làm tròn kích thước mỗi chunk lên bội tiếp theo của 8 khi còn dư và đệm bằng bit `0`. Tổng tiền tố dùng kích thước sau khi làm tròn.

```text
S[i] = 8 × ⌈L[i] / 8⌉
offset[i] = tổng S[j] với j < i
payload_bits = tổng L[i]
kích thước payload tính theo byte = (tổng S[i]) / 8
```

Offset được tính từ đầu payload, theo đơn vị bit. Chunk `i` sở hữu khoảng byte `[offset[i] / 8, (offset[i] + S[i]) / 8)`. Hai khoảng liền nhau chạm đúng ranh giới byte, nên phép ghi có thể dùng bộ đệm bit 32 bit cục bộ và xả từng byte theo thứ tự bit cao trước.

Dữ liệu `BAACA` với kích thước chunk hai byte tạo ba chunk `BA`, `AC`, `A`. Bảng dưới dùng mã `A = 0`, `B = 10` và `C = 11`.

| Chunk | Bit hữu ích | Offset bit | Byte sau khi đệm |
|---|---|---:|---|
| `BA` | `100` | 0 | `80` |
| `AC` | `011` | 8 | `60` |
| `A` | `0` | 16 | `00` |

Header lưu `payload_bits = 7`, còn payload thực chiếm 3 byte. Ví dụ này cho thấy vì sao trình giải nén dùng kích thước payload thực để giới hạn offset ở chế độ `pad`. Tổng phần đệm tối đa là `7 × C` bit. Header chiếm `297 + 8 × C` byte, gồm 293 byte trường cố định, 8 byte cho mỗi offset và 4 byte CRC-32. CLI của `v0.2` dùng `pad`. Với phương án `pack`, hai chunk có thể chia sẻ một byte biên và cần cập nhật nguyên tử hoặc ghép phần byte đó ở pha sau. [Mã ghi payload](../../src/par/encode.cpp) · [Mã đọc và ghi header](../../src/common/format.cpp) · [Minh chứng ví dụ](../../logs/v0.2_release.log)

## 3.3. Giải nén và đồng bộ

`decompress_par` đọc header, kiểm CRC-32 và các trường định dạng, rồi dựng lại bộ mã từ các độ dài mã. Bảng tra có `2^Lmax` mục, với `Lmax` là độ dài mã lớn nhất thực tế. Mỗi mục `uint16_t` chứa độ dài mã ở byte cao và ký hiệu ở byte thấp. Một tiền tố hợp lệ xác định ký hiệu và số bit cần tiến. Gần cuối vùng đọc, hàm chỉ lấy số bit còn sẵn, thêm bit `0` để tra bảng và kiểm lại độ dài mã trước khi tiêu thụ bit.

Mỗi chunk bắt đầu đọc tại `chunk_bit_offset[i]` và dừng ở offset của chunk kế tiếp hoặc cuối payload đối với chunk cuối. Khoảng đầu ra là `[i × B, min((i + 1) × B, N))`, với `B` và `N` lấy từ header. Các luồng đọc chung payload và bảng tra, đồng thời ghi vào các khoảng byte đầu ra riêng. Sau khi tạo đủ byte của chunk, hàm kiểm phần dư của `pad` có tối đa 7 bit và toàn bit `0`. [Bảng tra giải mã](../../src/common/decode_table.cpp) · [Mã giải mã theo chunk](../../src/par/decode.cpp)

Mỗi pha công bố kết quả ở các điểm đồng bộ sau.

- `nowait` bỏ điểm chờ cuối vòng lặp histogram. Kết thúc vùng `parallel` vẫn đồng bộ toàn bộ luồng trước khi ghép các mảng đếm.
- Các lượt tính `sizes` hoàn tất trước khi lấy tổng tiền tố. Vòng mã hóa dùng offset đã tính và cùng đọc bộ mã chuẩn tắc.
- Sau mã hóa hoặc giải mã, `reduction(&&:valid)` gộp trạng thái hợp lệ. Giải mã còn dùng `reduction(+:useful_bits)` rồi đối chiếu tổng số bit với header. Việc ném ngoại lệ diễn ra trên luồng gọi sau khi vùng OpenMP kết thúc. Kết quả chỉ chuyển vào vector đầu ra khi kiểm tra thành công.

Sự độc lập của vùng ghi loại bỏ tranh chấp trên cùng byte dữ liệu. Hai vùng lân cận vẫn có thể nằm chung một dòng cache, nên false sharing ở biên là một khả năng cần phân biệt với việc hai luồng ghi cùng địa chỉ. Histogram căn hàng 64 byte cho các mảng riêng để các mảng nằm trên các dòng cache riêng khi dòng cache có kích thước 64 byte. [Histogram và các điểm đồng bộ](../../src/par/histogram.cpp) · [Mã hóa](../../src/par/encode.cpp) · [Giải mã](../../src/par/decode.cpp)

## 3.4. Bộ nhớ phụ

Gọi `T` là số histogram riêng được cấp phát và `P` là số byte payload đã đệm. Bảng tính theo kích thước dữ liệu logic. Bộ nhớ sử dụng thực tế còn phụ thuộc vào dung lượng dự trữ của vector và chi phí bộ cấp phát.

| Thành phần | Dung lượng và thời điểm tồn tại |
|---|---|
| Histogram cục bộ | `256 × 8 × T` byte, tức 2 KiB cho mỗi histogram, tồn tại trong pha đếm. |
| Kích thước chunk và offset khi nén | Hai mảng `uint64_t` cần tổng `16 × C` byte. Mảng offset dùng khi giải nén cần `8 × C` byte trong bộ nhớ, ngoài bản sao offset nằm trong file nén. |
| Bảng mã và bảng tra | Bảng mã chuẩn tắc có 256 độ dài và 256 mã. Bảng tra giải mã được dựng một lần, dùng chung giữa các luồng, cần `2 × 2^Lmax` byte và tối đa 64 KiB. File rỗng bỏ qua bước dựng bảng tra. |
| Bộ đệm dữ liệu | Khi nén, CLI giữ đầu vào `N` byte. Lúc ghép file, payload riêng `P` byte và vector chứa header cùng payload cùng tồn tại. Khi giải nén, CLI giữ file nén trong bộ nhớ và cấp một vector `N` byte cho kết quả. Trạng thái đọc hoặc ghi bit của mỗi lượt xử lý chunk có kích thước hằng số. |

Khi `B` giảm, số chunk tăng và OpenMP có nhiều việc nhỏ hơn để phân cho các luồng. Mỗi chunk đóng góp thêm 8 byte offset trong header và tối đa 7 bit đệm. Khi `B` tăng, overhead theo số chunk giảm, và số chunk có thể thấp hơn số luồng yêu cầu. Đây là các đặc điểm để đối chiếu với số đo theo pha ở phần thực nghiệm. [Pha nén và giải nén](../../src/par/par_codec.cpp) · [Bảng tra](../../src/common/decode_table.cpp)

## 3.5. Kiểm chứng trên v0.2

| Kiểm thử | Kết quả |
|---|---|
| Release | 4/4 bài CTest và 201/201 ca CLI. Q08 đối chiếu hai cách đếm với bản tuần tự. Q09 kiểm tổng tiền tố, offset 64 bit và tràn số. |
| Đối chiếu và tính xác định | 24 lượt đối chiếu file nén trong bộ CLI khớp từng byte. 40 lượt nén bổ sung đều khớp bản tuần tự khi đổi giữa `static` và `dynamic` ở 1, 2, 4 và 8 luồng. |
| TSan + Archer | 4/4 bài CTest và 201/201 ca CLI. Log của lượt chạy ghi nhận 0 chẩn đoán sanitizer. |
| ASan + UBSan | 4/4 bài CTest và 201/201 ca CLI, bật kiểm tra rò rỉ. Log của lượt chạy ghi nhận 0 chẩn đoán sanitizer. |

Các kết quả trên kiểm tra tính đúng và hành vi của bản song song với các đầu vào đã chạy. Phần phân tích speedup và hiệu suất sử dụng số liệu benchmark của TV3 ở phần thực nghiệm. [Log Release](../../logs/v0.2_release.log) · [Log TSan](../../logs/tsan.log) · [Log ASan](../../logs/asan.log) · [Ánh xạ ca kiểm thử](../../tests/README.md)
