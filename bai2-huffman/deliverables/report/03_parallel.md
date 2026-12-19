# 3. Cài đặt Huffman song song

Phần này mô tả ứng viên Huffman của [PR #75](https://github.com/lttung-ai/TTSS_20261/pull/75). Mã đã được kiểm ở commit `5ffc4fcadfbae572726493fce01d1e84f964bffe`. Commit `fee1c9e` bổ sung H09 và log, giữ nguyên mã nguồn, CMake, test và script. Hai chế độ tuần tự và song song dùng định dạng `HUFP` và cùng quy tắc tạo mã chuẩn tắc. Bản song song dùng OpenMP để xử lý các chunk và lưu vị trí bit của từng chunk trong header. [H09 và trạng thái phát hành](https://github.com/lttung-ai/TTSS_20261/blob/fee1c9efc78d61fcb93ee93c0076a427df9af509/bai2-huffman/docs/06_handoff_h09.md) · [Đặc tả HUFP](https://github.com/lttung-ai/TTSS_20261/blob/5ffc4fcadfbae572726493fce01d1e84f964bffe/bai2-huffman/docs/02_format_spec.md)

## 3.1. Các pha nén

Gọi `N` là số byte gốc, `B` là kích thước chunk và `C = ⌈N/B⌉` là số chunk. Chunk `i` lấy dữ liệu ở khoảng byte `[i × B, min((i + 1) × B, N))`. File rỗng có `C = 0`, còn chunk cuối có thể ngắn hơn `B`.

| Pha | Cách cài đặt |
|---|---|
| Đếm tần suất | `histogram_local` chia vòng lặp theo byte bằng `schedule(static)`. Mỗi luồng tăng 256 bộ đếm riêng. Sau vùng song song, chương trình cộng các histogram để thu tần suất toàn file. `histogram_atomic` dùng bộ đếm chung và được giữ để đối chiếu trong Q08. |
| Dựng mã chuẩn tắc | Luồng gọi dựng một bộ mã dùng chung từ tần suất toàn file, giới hạn độ dài mã ở 15 bit. Quy tắc phá hòa cố định giúp bản tuần tự và song song dựng cùng bộ mã. Với một ký hiệu duy nhất, mã là `0` dài một bit. |
| Tính độ dài và offset | Mỗi lượt OpenMP cộng độ dài mã của các byte thuộc một chunk và ghi kết quả vào phần tử tương ứng của `sizes`. Sau khi pha này kết thúc, `exclusive_prefix_sum` tính các offset bit 64 bit bằng một lượt cộng dồn tuần tự và kiểm tràn số. |
| Ghi payload và header | `encode_chunks` dùng bảng mã chung, ghi mỗi chunk vào vùng đã xác định. `compress_par` kiểm kích thước payload, tuần tự hóa header có CRC-32 rồi ghép header với payload. CLI đọc và ghi file tuần tự. |

Tham số `--threads` đặt số luồng yêu cầu và `--chunk` đặt số byte gốc mỗi chunk khi nén. Với các vòng lặp theo chunk, `--schedule static` là mặc định. `--schedule dynamic` cấp mỗi lượt một chunk khi luồng sẵn sàng. Lớp `ScopedChunkSchedule` đặt lịch cho vòng lặp `schedule(runtime)` và khôi phục lịch của luồng gọi sau khi pha kết thúc. Các vòng lặp theo chunk chạy tuần tự khi chỉ có một chunk. [Mã điều phối pha](https://github.com/lttung-ai/TTSS_20261/blob/5ffc4fcadfbae572726493fce01d1e84f964bffe/bai2-huffman/src/par/par_codec.cpp) · [Histogram](https://github.com/lttung-ai/TTSS_20261/blob/5ffc4fcadfbae572726493fce01d1e84f964bffe/bai2-huffman/src/par/histogram.cpp) · [Offset](https://github.com/lttung-ai/TTSS_20261/blob/5ffc4fcadfbae572726493fce01d1e84f964bffe/bai2-huffman/src/par/offsets.cpp) · [Thiết lập lịch OpenMP](https://github.com/lttung-ai/TTSS_20261/blob/5ffc4fcadfbae572726493fce01d1e84f964bffe/bai2-huffman/src/par/schedule.hpp)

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

Header lưu `payload_bits = 7`, còn payload thực chiếm 3 byte. Ví dụ này cho thấy vì sao trình giải nén dùng kích thước payload thực để giới hạn offset ở chế độ `pad`. Tổng phần đệm tối đa là `7 × C` bit. Header chiếm `297 + 8 × C` byte, gồm 293 byte trường cố định, 8 byte cho mỗi offset và 4 byte CRC-32. CLI của ứng viên chỉ hỗ trợ `pad`. Với phương án `pack`, hai chunk có thể chia sẻ một byte biên và cần cập nhật nguyên tử hoặc ghép phần byte đó ở pha sau. [Mã ghi payload](https://github.com/lttung-ai/TTSS_20261/blob/5ffc4fcadfbae572726493fce01d1e84f964bffe/bai2-huffman/src/par/encode.cpp) · [Mã đọc và ghi header](https://github.com/lttung-ai/TTSS_20261/blob/5ffc4fcadfbae572726493fce01d1e84f964bffe/bai2-huffman/src/common/format.cpp) · [Minh chứng ví dụ](https://github.com/lttung-ai/TTSS_20261/blob/ed45c0284e041730674c96c4125f412671a81610/bai2-huffman/deliverables/T2-15_tong_duyet.md#rà-soát-kỹ-thuật-ngày-18122026)

## 3.3. Giải nén và đồng bộ

`decompress_par` đọc header, kiểm CRC-32 và các trường định dạng, rồi dựng bảng tra một lần từ độ dài mã trong header. Với `Lmax` là độ dài mã lớn nhất thực tế, bảng có `2^Lmax` mục `uint16_t`. Byte cao lưu độ dài mã, byte thấp lưu ký hiệu. Các luồng cùng đọc bảng. Đường tuần tự dùng `CanonDecoder`. Vì hai đường giải nén khác nhau, phần thực nghiệm báo riêng mức tăng tốc so với `seq` và mức tăng tốc khi tăng số luồng trên cùng đường `par`. [Bảng tra](https://github.com/lttung-ai/TTSS_20261/blob/5ffc4fcadfbae572726493fce01d1e84f964bffe/bai2-huffman/src/common/decode_table.cpp) · [Giải nén tuần tự](https://github.com/lttung-ai/TTSS_20261/blob/5ffc4fcadfbae572726493fce01d1e84f964bffe/bai2-huffman/src/seq/seq_codec.cpp) · [Phân tích pilot T2-12](https://github.com/lttung-ai/TTSS_20261/blob/58fb2369b9d2c043dd6e4ddc670e0f4098179f30/bai2-huffman/deliverables/report/04a_t2_12_speedup.md)

Với `pad`, chunk `i` đọc trong khoảng bit `[offset[i], end)`, trong đó `end` là offset của chunk kế tiếp hoặc kích thước payload tính bằng bit đối với chunk cuối. Mỗi lượt chỉ ghi vào khoảng byte đầu ra `[i × B, min((i + 1) × B, N))`. Bộ giải mã kiểm số chunk, kích thước bảng, offset đầu bằng 0, offset tăng nghiêm ngặt, căn byte và nằm trong payload trước khi mở vòng lặp OpenMP.

Tối ưu T2-16 giữ bit chưa dùng trong bộ đệm `uint32_t` cục bộ của `decode_chunk`. `next` là vị trí nạp kế tiếp và `buffered` là số bit còn trong bộ đệm. Khi thiếu bit để tra bảng, hàm nạp tối đa `min(8, end - next)` bit mỗi lượt. Do chỉ nạp khi `buffered < Lmax`, số bit hợp lệ đang giữ tối đa là `Lmax + 7 ≤ 22`. Nếu cuối chunk còn ít bit hơn độ rộng bảng, hàm bổ sung 0 vào chỉ số tra và từ chối mục có độ dài vượt số bit thực có. Sau khi giải đủ ký hiệu, `next - buffered` là vị trí bit đã tiêu thụ. Với `pad`, phần đệm còn lại phải dài dưới 8 bit và toàn 0. [Mã giải mã theo chunk](https://github.com/lttung-ai/TTSS_20261/blob/5ffc4fcadfbae572726493fce01d1e84f964bffe/bai2-huffman/src/par/decode.cpp) · [Tối ưu T2-16](https://github.com/lttung-ai/TTSS_20261/blob/beada83c5afb68f4bce0fc3b71b5f68dc3fab63c/bai2-huffman/docs/07_t2_16_decode_optimization.md)

Mỗi pha công bố kết quả ở các điểm đồng bộ sau.

- `nowait` bỏ điểm chờ cuối vòng lặp histogram. Kết thúc vùng `parallel` vẫn đồng bộ toàn bộ luồng trước khi ghép các mảng đếm.
- Các lượt tính `sizes` hoàn tất trước khi lấy tổng tiền tố. Vòng mã hóa dùng offset đã tính và cùng đọc bộ mã chuẩn tắc.
- Sau mã hóa hoặc giải mã, `reduction(&&:valid)` gộp trạng thái hợp lệ. Giải mã còn dùng `reduction(+:useful_bits)` rồi đối chiếu tổng số bit với header. Việc ném ngoại lệ diễn ra trên luồng gọi sau khi vùng OpenMP kết thúc. Sau kiểm tra, codec dùng `swap` để chuyển kết quả vào vector đầu ra và CLI mới ghi ra tệp.

Sự độc lập của vùng ghi loại bỏ tranh chấp trên cùng byte dữ liệu. Hai vùng lân cận vẫn có thể nằm chung một dòng cache, nên false sharing ở biên là một khả năng cần phân biệt với việc hai luồng ghi cùng địa chỉ. Histogram căn hàng 64 byte cho các mảng riêng để các mảng nằm trên các dòng cache riêng khi dòng cache có kích thước 64 byte. [Histogram và các điểm đồng bộ](https://github.com/lttung-ai/TTSS_20261/blob/5ffc4fcadfbae572726493fce01d1e84f964bffe/bai2-huffman/src/par/histogram.cpp) · [Mã hóa](https://github.com/lttung-ai/TTSS_20261/blob/5ffc4fcadfbae572726493fce01d1e84f964bffe/bai2-huffman/src/par/encode.cpp) · [Giải mã](https://github.com/lttung-ai/TTSS_20261/blob/5ffc4fcadfbae572726493fce01d1e84f964bffe/bai2-huffman/src/par/decode.cpp)

## 3.4. Bộ nhớ phụ

Gọi `T` là số histogram riêng được cấp phát và `P` là số byte payload đã đệm. Bảng tính theo kích thước dữ liệu logic. Bộ nhớ sử dụng thực tế còn phụ thuộc vào dung lượng dự trữ của vector và chi phí bộ cấp phát.

| Thành phần | Dung lượng và thời điểm tồn tại |
|---|---|
| Histogram cục bộ | `256 × 8 × T` byte, tức 2 KiB cho mỗi histogram, tồn tại trong pha đếm. |
| Kích thước chunk và offset khi nén | Hai mảng `uint64_t` cần tổng `16 × C` byte. Mảng offset dùng khi giải nén cần `8 × C` byte trong bộ nhớ, ngoài bản sao offset nằm trong file nén. |
| Bảng mã và bảng tra | Bảng mã chuẩn tắc có 256 độ dài và 256 mã. Bảng tra giải mã được dựng một lần, dùng chung giữa các luồng, cần `2 × 2^Lmax` byte và tối đa 64 KiB. File rỗng bỏ qua bước dựng bảng tra. |
| Bộ đệm dữ liệu | Khi nén, CLI giữ đầu vào `N` byte. Lúc ghép file, payload riêng `P` byte và vector chứa header cùng payload cùng tồn tại. Khi giải nén, CLI giữ file nén trong bộ nhớ và cấp một vector `N` byte cho kết quả. Mỗi lượt xử lý chunk giữ bộ đệm bit 32 bit và vài biến đếm cục bộ, với chi phí bộ nhớ hằng số trên một luồng đang xử lý. |

Khi `B` giảm, số chunk tăng và OpenMP có nhiều việc nhỏ hơn để phân cho các luồng. Mỗi chunk đóng góp thêm 8 byte offset trong header và tối đa 7 bit đệm. Khi `B` tăng, overhead theo số chunk giảm, và số chunk có thể thấp hơn số luồng yêu cầu. Đây là các đặc điểm để đối chiếu với số đo theo pha ở phần thực nghiệm. [Pha nén và giải nén](https://github.com/lttung-ai/TTSS_20261/blob/5ffc4fcadfbae572726493fce01d1e84f964bffe/bai2-huffman/src/par/par_codec.cpp) · [Bảng tra](https://github.com/lttung-ai/TTSS_20261/blob/5ffc4fcadfbae572726493fce01d1e84f964bffe/bai2-huffman/src/common/decode_table.cpp)

## 3.5. Kiểm chứng và phạm vi bàn giao

Các kết quả dưới đây lấy từ log của ứng viên ở commit `5ffc4fc`.

| Kiểm thử | Kết quả |
|---|---|
| Release | 7/7 CTest, 213/213 ca CLI có Q16 và 37/37 ca `--seq-only`. Q09 kiểm tính offset và tràn số. Q16 trên file 600 MiB ghi offset cuối 5.024.776.192 bit, vượt `2^32`. |
| TSan + Archer | 7/7 CTest và 211/211 ca CLI. Log xác nhận Archer được nạp và ghi nhận 0 chẩn đoán runtime. |
| ASan + UBSan | 7/7 CTest và 211/211 ca CLI, có bật kiểm tra rò rỉ. Log ghi nhận 0 chẩn đoán runtime. |

[Log Release](https://github.com/lttung-ai/TTSS_20261/blob/fee1c9efc78d61fcb93ee93c0076a427df9af509/bai2-huffman/logs/t2_10_candidate_release.log) · [Log TSan](https://github.com/lttung-ai/TTSS_20261/blob/fee1c9efc78d61fcb93ee93c0076a427df9af509/bai2-huffman/logs/t2_10_candidate_tsan.log) · [Log ASan](https://github.com/lttung-ai/TTSS_20261/blob/fee1c9efc78d61fcb93ee93c0076a427df9af509/bai2-huffman/logs/t2_10_candidate_asan.log) · [Kết quả thử trên v0.2](https://github.com/lttung-ai/TTSS_20261/blob/d4815a550c66ce3115f1232dd8ad956964a8f742/bai2-huffman/deliverables/report/03_parallel.md#35-kiểm-chứng-trên-v02)

Bộ Q13 đã chạy năm dạng file sai định dạng ở `seq`, `par static` và `par dynamic`. Trong lượt rà soát T2-15, hai ca bổ sung cho thấy `seq` vẫn chấp nhận bit đệm cuối khác 0 và payload thừa với dữ liệu rỗng. `par` từ chối cả hai ca và giữ nguyên tệp đầu ra. TV1 cần đối chiếu hành vi này với đặc tả trước khi chốt SHA phát hành. [Biên bản rà soát T2-15](https://github.com/lttung-ai/TTSS_20261/blob/ed45c0284e041730674c96c4125f412671a81610/bai2-huffman/deliverables/T2-15_tong_duyet.md#rà-soát-kỹ-thuật-ngày-18122026) · [T2-10](https://github.com/lttung-ai/TTSS_20261/issues/40)

Kết quả hiệu năng ở T2-12 lấy từ pilot của ứng viên. Khi TV3 có số đo chính thức trên đúng tag `v1.0`, dùng các số đo đó cho phần thực nghiệm. [Benchmark chính thức T3-10](https://github.com/lttung-ai/TTSS_20261/issues/56)
