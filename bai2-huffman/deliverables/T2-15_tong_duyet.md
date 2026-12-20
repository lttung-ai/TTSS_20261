# T2-15 – Hỏi đáp chéo và biên bản tổng duyệt của TV2

Bản dùng cho hai buổi hỏi đáp chéo bên dưới đã được chạy thử kỹ thuật ngày 20/12/2026. Nhóm chưa tổ chức hai buổi tổng duyệt. TV1 điều phối, từng thành viên giải thích phần mình làm và trả lời câu hỏi chéo của hai bài. Khi trình bày, mở đúng mã nguồn theo tag, chỉ ra biến dùng chung, biến cục bộ, ranh giới đọc/ghi và dự đoán đầu ra trước khi chạy ví dụ. [T2-15](https://github.com/lttung-ai/TTSS_20261/issues/45) · [T1-16](https://github.com/lttung-ai/TTSS_20261/issues/29) · [Quy định hỏi đáp chéo](../../CONTRIBUTING.md#5-hỏi-đáp-chéo)

| Bài | Phiên bản dùng khi hỏi đáp |
|---|---|
| Bài 1 – Tích vô hướng | `bai1-v1.0` tại `6cf2ac06bf2a8df48480d7023b6f5d71342d6d43`. [Mã nguồn Bài 1](https://github.com/lttung-ai/TTSS_20261/tree/bai1-v1.0/bai1-dot-product) |
| Bài 2 – Huffman | `v1.0` tại `9c67da455f6444b19fccb49beb664cb3b803e25d`. [Mã nguồn Bài 2](https://github.com/lttung-ai/TTSS_20261/tree/v1.0/bai2-huffman) |

## Kịch bản hai buổi tổng duyệt

Mỗi buổi dự kiến khoảng 20 phút cho phần của TV2. TV1 xác nhận lịch và ghi nhận các câu hỏi thực tế sau buổi họp.

| Buổi | Phần TV2 trình bày | Câu hỏi gợi ý để đối chiếu với mã |
|---|---|---|
| 1 — Chia việc và biên chunk | Chạy Bài 1 với 13 phần tử, block 5 và 8 luồng yêu cầu. Bài 2 tính tay ví dụ `BAACA` với chunk 2 byte, rồi đối chiếu file thực. | Bài 1 có ba block dài 5, 5, 3. Luồng gộp tổng ở đâu? Bài 2 dùng offset 0, 8, 16 bit. Vì sao mỗi chunk ghi vùng byte riêng và mã cuối chunk đọc tối đa tới đâu? |
| 2 — Lỗi, sai số và hiệu năng | Giải thích sai số chấm động và ngưỡng `--verify`. Mở hai kết quả Q13 trên `v1.0`, trình bày việc giữ đầu ra có sẵn, rồi đọc các cột thời gian của bản phân tích pilot. | Vì sao thay thứ tự cộng có thể đổi kết quả Bài 1? Hai lỗi Q13 được chặn ở phép kiểm nào? Khi nào dùng `T_seq/T_par(p)`, khi nào dùng `T_par(1)/T_par(p)`, và I/O ảnh hưởng thế nào đến hiệu suất? |

[Mã tích vô hướng tại bai1-v1.0](https://github.com/lttung-ai/TTSS_20261/blob/bai1-v1.0/bai1-dot-product/src/lib/dot_product.cpp) · [Bộ giải mã theo chunk tại v1.0](https://github.com/lttung-ai/TTSS_20261/blob/v1.0/bai2-huffman/src/par/decode.cpp) · [Bản sửa Q13](https://github.com/lttung-ai/TTSS_20261/pull/103) · [Phân tích pilot T2-12](report/04a_t2_12_speedup.md)

### Chạy ví dụ trong buổi họp

Dùng Bash và bản build Release của từng tag. Ở thư mục `bai1-dot-product/` thuộc `bai1-v1.0`, chạy ví dụ block cuối.

```bash
OMP_DYNAMIC=FALSE OMP_SCHEDULE=dynamic,1 build/dotprod   --variant block_simd --n 13 --threads 8 --block 5 --seed 2026 --warmup 0 --verify
```

Trên bản chạy thử, CLI in `verify=PASS`. Khi thuyết trình, chỉ ba block `[0,5)`, `[5,10)`, `[10,13)`, vòng SIMD trong mỗi block và phép reduction gộp kết quả.

Ở thư mục `bai2-huffman/` thuộc `v1.0`, đối chiếu ví dụ `BAACA`.

```bash
mkdir -p build/rehearsal-v1.0
printf BAACA > build/rehearsal-v1.0/input.bin
build/huffman compress --mode seq --chunk 2   --in build/rehearsal-v1.0/input.bin --out build/rehearsal-v1.0/seq.huf
build/huffman compress --mode par --threads 4 --schedule dynamic --chunk 2   --in build/rehearsal-v1.0/input.bin --out build/rehearsal-v1.0/par.huf
cmp build/rehearsal-v1.0/seq.huf build/rehearsal-v1.0/par.huf
build/huffman decompress --mode par --threads 4 --schedule static   --in build/rehearsal-v1.0/par.huf --out build/rehearsal-v1.0/output.bin
cmp build/rehearsal-v1.0/input.bin build/rehearsal-v1.0/output.bin
od -An -t x1 -j 321 build/rehearsal-v1.0/par.huf
```

Hai lệnh `cmp` trả mã 0. Byte payload là `80 60 00` sau header 321 byte, với 7 bit hữu ích. Để trình bày hai ca Q13 đã sửa, chạy `bash scripts/run_tests.sh build` và tìm `nonzero_tail_padding` cùng `empty_with_payload` trong log. Kết quả mong đợi là mã lỗi `1` và giữ nguyên tệp đầu ra có sẵn ở cả ba chế độ. [Cách đọc Q13](../tests/README.md#hồi-quy-q13-cho-t2-10)

### Kết quả chạy thử ngày 20/12/2026

| Bài | Kết quả kiểm chứng trên Windows, MinGW GCC 14.2 và OpenMP 4.5 |
|---|---|
| Tích vô hướng tại `bai1-v1.0` | 1.241 kiểm thử đơn vị và 64/64 ca CLI mẫu đạt. Ví dụ 13 phần tử chạy với `dynamic,1` đạt `verify=PASS`. |
| Huffman tại `v1.0` | 4/4 CTest và 56/56 lượt nén–giải nén đạt (7 đầu vào × 2 lịch × 4 mức luồng yêu cầu). File nén khớp từng byte với `seq`. SHA-256 của dữ liệu giải nén khớp bản gốc. Hai ca Q13 đã sửa đều trả mã 1 và giữ nguyên đầu ra ở `seq`, `par static` và `par dynamic`, đạt 6/6 lượt. |

Số liệu hiệu năng dùng để luyện hỏi đáp hiện lấy từ pilot. H09 chứa kết quả kiểm thử phát hành trên đúng tag. [Bàn giao T2-10](https://github.com/lttung-ai/TTSS_20261/pull/105) · [Benchmark chính thức T3-10](https://github.com/lttung-ai/TTSS_20261/issues/56)

## Bài 2 – Huffman song song

Phần hỏi đáp và lượt chạy bên dưới ghi lại quá trình chuẩn bị trên `v0.2` và ứng viên trước phát hành. Dùng kịch bản `v1.0` ở trên khi tổng duyệt.

### Đếm tần suất và dựng mã

1. **Từ CLI, dữ liệu đi qua những pha nào?** `main` đọc file và chọn `compress_par` hoặc `decompress_par`. Khi nén, `compress_par` lần lượt đếm tần suất, dựng một bộ mã chuẩn tắc chung, tính số bit và offset từng chunk, mã hóa payload, rồi ghép header. Khi giải nén, `decompress_par` đọc và kiểm tra header, dựng bảng tra chung rồi giải mã các chunk. CLI ghi file sau khi bộ mã hóa hoặc giải mã trả kết quả thành công. [CLI](https://github.com/lttung-ai/TTSS_20261/blob/v0.2/bai2-huffman/src/main.cpp) · [Điều phối các pha](https://github.com/lttung-ai/TTSS_20261/blob/v0.2/bai2-huffman/src/par/par_codec.cpp)
2. **Hai phiên bản histogram tránh ghi đè bộ đếm ra sao?** Với `histogram_atomic`, các luồng dùng chung `counts` và `atomic update` bảo vệ phép tăng một ô. Với `histogram_local`, mỗi luồng chọn ô `partials[omp_get_thread_num()]` và tự tăng mảng 256 bộ đếm của mình. Sau đó luồng gọi cộng từng ô theo ký hiệu. Q08 đối chiếu hai cách với bản tuần tự. [Histogram](https://github.com/lttung-ai/TTSS_20261/blob/v0.2/bai2-huffman/src/par/histogram.cpp) · [Các ca kiểm thử](../tests/README.md)
3. **Bỏ chờ bằng `nowait` có làm mất lượt đếm không?** Phép gộp nằm sau vùng `parallel`, nơi mọi luồng đã kết thúc. Mỗi mảng cấp phát dùng `256 × 8 = 2.048` byte cho bộ đếm. `alignas(64)` tách các mảng riêng theo dòng cache 64 byte. False sharing là việc hai luồng ghi hai địa chỉ khác nhau nhưng cùng dòng cache. Việc ghi đồng thời vào cùng một bộ đếm cần đồng bộ để tránh data race. [Histogram](https://github.com/lttung-ai/TTSS_20261/blob/v0.2/bai2-huffman/src/par/histogram.cpp)
4. **Vì sao bản tuần tự và song song nén ra cùng byte?** Hai bản thu được cùng tần suất toàn file và dùng quy tắc phá hòa cùng cách gán mã chuẩn tắc. Với cùng kích thước chunk, mỗi chunk có cùng mã, bit đệm và offset. Kết quả được ghi theo vị trí định trước dù lịch OpenMP đổi thứ tự hoàn thành. File rỗng có 0 chunk. Một ký hiệu duy nhất nhận mã `0` dài một bit để decoder biết mỗi lần đọc đã tiêu thụ một mã. [Mã chuẩn tắc](https://github.com/lttung-ai/TTSS_20261/blob/v0.2/bai2-huffman/src/common/canonical.cpp) · [Bản tuần tự](https://github.com/lttung-ai/TTSS_20261/blob/v0.2/bai2-huffman/src/seq/seq_codec.cpp)

### Offset và ghi dữ liệu nén

5. **Chunk cuối lấy bao nhiêu byte?** Với `N` byte và kích thước chunk `B > 0`, `C = N/B + (N%B != 0)` khi chia nguyên. Chunk `i` bắt đầu tại `i*B`, lấy `min(B, N-i*B)` byte. `chunk_bit_sizes` cộng độ dài mã của các byte đó vào biến `bits` cục bộ, rồi ghi vào đúng `sizes[i]`. [Tính số bit và offset](https://github.com/lttung-ai/TTSS_20261/blob/v0.2/bai2-huffman/src/par/offsets.cpp)
6. **Tính offset thế nào và vì sao cần 64 bit?** Gọi `L[i] = sizes[i]`, `S[i] = L[i] + (8-L[i]%8)%8` là số bit sau đệm. Sau khi `sizes` hoàn tất, `exclusive_prefix_sum` đi tuần tự và ghi `offset[i] = sum(S[j], j < i)`. Hàm kiểm cả `L[i] + padding` lẫn tổng tích lũy trước khi cộng. `payload_bits` trong header là `sum(L[i])`, còn dung lượng payload vật lý là `sum(S[i])/8` byte. [Tổng tiền tố](https://github.com/lttung-ai/TTSS_20261/blob/v0.2/bai2-huffman/src/par/offsets.cpp) · [Đặc tả](../docs/02_format_spec.md)
7. **Hai luồng ghi ở biên chunk ra sao?** Với `pad`, chunk `i` sở hữu đúng khoảng byte `[offset[i]/8, (offset[i]+S[i])/8)`. `write_padded_chunk` giữ một bộ đệm `uint32_t` cục bộ, ghép mã rồi xả các byte theo thứ tự bit cao trước. `pending` có tối đa 7 bit trước khi nạp thêm một mã dài tối đa 15 bit. Cuối chunk, hàm dịch phần còn lại sang trái để đệm `0`, rồi xác nhận đã ghi vừa đến `output_end`. `encode_chunks` gộp trạng thái bằng `reduction(&&:valid)` sau vòng lặp. Nếu dùng `pack` và hai chunk chung một byte, cần ghép các phần byte ở pha sau hoặc đồng bộ phép cập nhật byte biên. CLI `v0.2` dùng `pad`. [Mã ghi payload](https://github.com/lttung-ai/TTSS_20261/blob/v0.2/bai2-huffman/src/par/encode.cpp) · [Ghi chú thiết kế](../docs/03_parallel_notes.md)
8. **Tính tay với `BAACA`, chunk 2 byte.** Bảng mã là `A=0`, `B=10`, `C=11`. Ba chunk `BA`, `AC`, `A` lần lượt tạo `100`, `011`, `0`. Mỗi chunk chiếm một byte sau đệm, cho offset bit `0, 8, 16` và payload hex `80 60 00`. Header ghi 7 bit hữu ích, còn vị trí 16 là hợp lệ vì payload vật lý có 24 bit. [Ví dụ và minh chứng](../logs/v0.2_release.log)

### Giải mã sát cuối chunk

9. **Header xác định ranh giới nào trước khi tạo luồng?** CRC-32 xác minh các trường header. Bộ giải mã kiểm số chunk từ kích thước gốc và `chunk_size`, offset đầu bằng 0, các offset tăng nghiêm ngặt, căn byte khi dùng `pad`, và nằm dưới giới hạn payload. Mỗi lượt lấy `end` từ offset kế tiếp hoặc cuối payload. `start` và `count` xác định khoảng đầu ra riêng bằng cách chia trên dữ liệu gốc. [Đọc header](https://github.com/lttung-ai/TTSS_20261/blob/v0.2/bai2-huffman/src/common/format.cpp) · [Giải mã theo chunk](https://github.com/lttung-ai/TTSS_20261/blob/v0.2/bai2-huffman/src/par/decode.cpp)
10. **Bảng có bao nhiêu mục và mỗi mục chứa gì?** Với `Lmax` là độ dài mã tối đa, bảng có `2^Lmax` mục `uint16_t`, tối đa 64 KiB khi `Lmax = 15`. Mã ngắn lấp mọi mục chung tiền tố. Byte cao chứa độ dài mã, byte thấp chứa ký hiệu. Bảng dựng một lần và các luồng dùng chung ở chế độ chỉ đọc. File rỗng bỏ qua bước dựng bảng. [Bảng tra](https://github.com/lttung-ai/TTSS_20261/blob/v0.2/bai2-huffman/src/common/decode_table.cpp)
11. **Còn ít bit hơn độ rộng bảng thì tra thế nào?** `available = min(Lmax, end-bit)` giới hạn số bit đọc. `prefix_index` chỉ đọc `available` bit rồi thêm `0` vào chỉ số tra. Nếu mục tra có độ dài bằng 0 hoặc vượt `available`, chunk báo lỗi. Ví dụ mã `0` dài một bit, bảng rộng hai bit và biên chỉ còn một bit `0` thì lấy mục `00` và chỉ tiến một bit. Điều kiện này cũng cần giữ khi dùng hàm đọc bit nhận kích thước toàn payload như trong PR #72. [Giải mã theo chunk](https://github.com/lttung-ai/TTSS_20261/blob/v0.2/bai2-huffman/src/par/decode.cpp) · [Review PR #72](../tests/README.md#t1-17--review-tương-thích-pr-72)
12. **Khi nào kết quả được đưa ra ngoài?** Mỗi lượt giải đúng `count` ký hiệu rồi kiểm phần đệm còn dưới 8 bit và toàn `0` với `pad`. `reduction(&&:valid)` gộp trạng thái, còn `reduction(+:useful_bits)` gộp số bit dùng thực tế. Sau vùng OpenMP, luồng gọi báo lỗi nếu có chunk sai hoặc tổng số bit lệch `payload_bits`. `out.swap(decoded)` công bố vector kết quả sau các kiểm tra. CRC của `HUFP` bao phủ header. Kiểm cấu trúc payload gồm kiểm mã, giới hạn chunk, bit đệm và số bit hữu ích. [Giải mã theo chunk](https://github.com/lttung-ai/TTSS_20261/blob/v0.2/bai2-huffman/src/par/decode.cpp) · [Đặc tả](../docs/02_format_spec.md)

### Lịch OpenMP và giới hạn thực nghiệm

13. **Khi nào dùng `static`, khi nào thử `dynamic`?** `static` phân lượt trước, còn `dynamic` cấp tiếp một chunk dữ liệu khi luồng rảnh. `ScopedChunkSchedule` đặt lịch cho `schedule(runtime)` và khôi phục lịch cũ khi rời pha. Vòng tính số bit, mã hóa và giải mã dùng các lịch này. Histogram vẫn dùng `static`. `--threads` là số yêu cầu. Runtime có thể tạo ít luồng hơn, và vòng lặp theo chunk dùng `if(num_chunks > 1)` để tránh mở nhóm luồng khi chỉ có một chunk. `OMP_DYNAMIC` điều khiển việc runtime điều chỉnh kích thước nhóm luồng. [Lịch OpenMP](https://github.com/lttung-ai/TTSS_20261/blob/v0.2/bai2-huffman/src/par/schedule.hpp) · [Điều kiện giải mã](https://github.com/lttung-ai/TTSS_20261/blob/v0.2/bai2-huffman/src/par/decode.cpp)
14. **Điều gì thay đổi khi giảm kích thước chunk?** Số lượt OpenMP, offset và phần đệm có thể tăng. Mỗi chunk thêm 8 byte offset và tối đa 7 bit đệm. Lúc ghép file nén, buffer payload và vùng chứa header kèm payload cùng tồn tại. Đây là phân tích theo dung lượng logic. Số đo peak RAM, speedup và thời gian theo pha lấy từ các lượt benchmark có ghi cấu hình. [Phân tích bộ nhớ và cách đo](report/03_parallel.md)
15. **Mỗi nhóm kiểm thử trả lời câu hỏi nào?** Q08 đối chiếu bộ đếm, Q09 kiểm offset và tràn số. So file nén từng byte kiểm tính xác định, rồi kiểm đầu ra giải nén với dữ liệu gốc. TSan + Archer dò tranh chấp đã xảy ra trong lượt chạy. ASan + UBSan dò lỗi bộ nhớ và hành vi không xác định trong các đường mã được chạy. Đối với đầu vào hỏng, theo dõi mã thoát và file đầu ra. [Ánh xạ ca kiểm thử](../tests/README.md) · [Log TSan](../logs/tsan.log) · [Log ASan](../logs/asan.log)

## Bài 1 – Tích vô hướng

1. **Mở `dot_product.cpp` và chỉ chỗ chia việc.** `seq` đi lần lượt mỗi phần tử. `omp` dùng `parallel for reduction(+:result)` theo lịch `static` để mỗi luồng cộng tổng riêng và OpenMP gộp lại. `simd` thêm SIMD vào vòng lặp song song để trình biên dịch có thể xử lý nhiều phần tử mỗi nhóm lệnh. `block_simd` chia vòng lặp ngoài theo block và dùng `simd reduction(+:local_sum)` để cộng từng block ở vòng trong. [Bốn biến thể tại `bai1-v1.0`](https://github.com/lttung-ai/TTSS_20261/blob/bai1-v1.0/bai1-dot-product/src/lib/dot_product.cpp)
2. **Trace `N=13`, block 5 và yêu cầu 8 luồng.** Có 3 block bắt đầu tại `0, 5, 10`. `min(block_size, n-start)` cho chiều dài `5, 5, 3`. `schedule(runtime)` của vòng ngoài chọn lịch. CLI chọn `static` khi chưa đặt `OMP_SCHEDULE`, còn `OMP_SCHEDULE=dynamic,1` cấp từng block. Có 3 lượt để chia cho nhóm luồng ở ví dụ này. [Biến thể `block_simd`](https://github.com/lttung-ai/TTSS_20261/blob/bai1-v1.0/bai1-dot-product/src/lib/dot_product.cpp) · [CLI đặt lịch](https://github.com/lttung-ai/TTSS_20261/blob/bai1-v1.0/bai1-dot-product/src/main.cpp)
3. **Vì sao kết quả song song có thể lệch vài bit cuối?** Phép cộng số chấm động làm tròn và thứ tự gộp thay đổi. CLI dùng tham chiếu Neumaier với `long double` và so sai số tuyệt đối với ngưỡng kiểm thử dựa trên `N × 2^-53 × sum(abs(a[i]*b[i]))`. Sai số tuyệt đối xử lý được trường hợp tổng gần 0 do triệt tiêu. Bộ mẫu có tham chiếu riêng tính bằng `math.fsum`. [Mã tham chiếu](https://github.com/lttung-ai/TTSS_20261/blob/bai1-v1.0/bai1-dot-product/src/lib/reference.cpp) · [CLI kiểm sai số](https://github.com/lttung-ai/TTSS_20261/blob/bai1-v1.0/bai1-dot-product/src/main.cpp) · [Dữ liệu mẫu](https://github.com/lttung-ai/TTSS_20261/tree/bai1-v1.0/bai1-dot-product/data/sample)
4. **Dùng thời gian nào để so tốc độ?** Cố định dữ liệu, cấu hình, số lượt lặp và lượt làm nóng. Dùng trung vị `t_compute` của `seq` chia cho trung vị `t_compute` của biến thể song song. Hiệu suất là speedup chia cho số luồng dùng để so sánh. Đọc riêng các cột khởi tạo, I/O và tổng thời gian trong CSV để giải thích chi phí ngoài phép tính. `comp` là nhánh mã dự trữ tại tag này. Bốn biến thể nêu trên là các biến thể dùng trong lượt chạy thử. [CLI và CSV](https://github.com/lttung-ai/TTSS_20261/blob/bai1-v1.0/bai1-dot-product/src/main.cpp)

## Kết quả chạy thử kỹ thuật ngày 13/12/2026

Môi trường dùng Windows, MinGW GCC 14.2 và OpenMP 4.5. Kết quả dưới đây được đo trên đúng hai phiên bản đã ghi ở đầu tài liệu.

| Kiểm tra | Kết quả quan sát |
|---|---|
| Bài 1, kiểm thử đơn vị Release | `PASS=1241`, `FAIL=0`. |
| Bài 1, CLI với dữ liệu mẫu | 64/64 ca so với tham chiếu `math.fsum` trong `expected.json`. 4 tập mẫu × 4 biến thể × 4 mức luồng yêu cầu (`1, 2, 4, 8`). Ví dụ `block_simd` với 13 phần tử và block 5 dưới đây cũng báo `verify=PASS`. |
| Bài 2, CTest Release | 4/4 đạt gồm `Q08_histogram`, `Q09_offsets`, `T2_05_encode` và `T2_06_decode`. |
| Bài 2, nén và giải nén qua CLI | 56/56 ca có file nén song song khớp từng byte với bản tuần tự và SHA-256 của file giải nén khớp bản gốc. 7 đầu vào × 2 lịch × 4 mức luồng (`1, 2, 4, 8`). Đầu vào gồm file rỗng, một byte, một ký hiệu lặp, `BAACA`, toàn bộ 256 giá trị byte, dữ liệu 4.099 byte có chunk lẻ, và file chỉ có một chunk. |
| Bài 2, ví dụ và đường báo lỗi | `BAACA` có header và payload khớp phép tính tay. Giải nén song song trả mã thoát 1 cho cả 3 ca sai magic, thiếu byte cuối, bit đệm cuối khác 0. Tệp đầu ra đã có giữ nguyên nội dung trong cả ba ca. |

Repo lưu thêm kết quả phát hành trước đó tại `v0.2`, gồm 201/201 ca CLI cho từng lượt Release, TSan + Archer và ASan + UBSan. [Log Release](../logs/v0.2_release.log) · [Log TSan](../logs/tsan.log) · [Log ASan](../logs/asan.log)

Để trình bày ví dụ dưới đây, chạy từ thư mục `bai2-huffman` trong checkout `v0.2`, bằng Bash và bản build Release.

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel
ctest --test-dir build --output-on-failure
mkdir -p build/rehearsal
printf BAACA > build/rehearsal/input.bin
build/huffman compress --mode seq --chunk 2 --in build/rehearsal/input.bin --out build/rehearsal/seq.huf
build/huffman compress --mode par --threads 4 --schedule dynamic --chunk 2 \
  --in build/rehearsal/input.bin --out build/rehearsal/par.huf
cmp build/rehearsal/seq.huf build/rehearsal/par.huf
build/huffman decompress --mode par --threads 4 --schedule static \
  --in build/rehearsal/par.huf --out build/rehearsal/out.bin
cmp build/rehearsal/input.bin build/rehearsal/out.bin
od -An -t x1 -j 321 build/rehearsal/par.huf
```

Hai lệnh `cmp` trả mã 0 khi khớp. `od` in `80 60 00` sau header dài `297 + 8 × 3 = 321` byte. Chạy ở thư mục `bai1-dot-product` trong checkout `bai1-v1.0` để trình bày block cuối.

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel
OMP_SCHEDULE=dynamic,1 build/dotprod --variant block_simd --n 13 --threads 8 --block 5 --verify
```

## Rà soát kỹ thuật ngày 18/12/2026

Dựng lại bản Release trên Windows với MinGW GCC 14.2.0 và OpenMP 4.5. Bài 1 giữ `bai1-v1.0`. Bài 2 dùng ứng viên `fee1c9efc78d61fcb93ee93c0076a427df9af509` của PR #75. Các câu hỏi và kết quả ngày 13/12 ở trên gắn với `v0.2`. Khi mở mã của ứng viên trong buổi tổng duyệt, dùng phần cập nhật bên dưới. [Tag Bài 1](https://github.com/lttung-ai/TTSS_20261/tree/bai1-v1.0/bai1-dot-product) · [Ứng viên Bài 2](https://github.com/lttung-ai/TTSS_20261/tree/fee1c9efc78d61fcb93ee93c0076a427df9af509/bai2-huffman) · [PR #75](https://github.com/lttung-ai/TTSS_20261/pull/75)

| Phần kiểm tra | Kết quả trên bản dựng mới |
|---|---|
| Tích vô hướng | `test_dotprod` đạt 1.241 ca. 64/64 ca CLI khớp đáp án độc lập trong `expected.json`. Ví dụ 13 phần tử, block 5, yêu cầu 8 luồng với lịch `dynamic,1` đạt `verify=PASS`. |
| Huffman, dữ liệu hợp lệ | CTest 7/7 đạt. 56/56 ca nén song song khớp từng byte với bản tuần tự và giải nén song song khớp SHA-256. Giữ ma trận 7 đầu vào, 2 lịch, 4 mức luồng như lần trước. Với `BAACA`, header dài 321 byte, offset là 0, 8, 16 bit, payload là `80 60 00` với 7 bit hữu ích. |
| Huffman, file sai định dạng | 15/15 lượt thuộc năm dạng đầu vào Q13 (sai magic, đổi byte trong header, thiếu header, thiếu payload, file đầu vào 0 byte) trả mã 1 và giữ nguyên tệp đầu ra đã có. Hai ca kiểm thêm được ghi riêng dưới đây. |

**Câu hỏi để trình bày trên ứng viên**

1. **Bộ đệm bit giữ ranh giới chunk bằng biến nào?** `next` theo dõi vị trí nạp, `buffered` đếm số bit đã nạp còn trong đệm và `next - buffered` là vị trí bit đã tiêu thụ. Hàm chỉ nạp trong phạm vi `next < end`, với tối đa `min(8, end - next)` bit mỗi lượt nạp. Khi số bit còn lại ít hơn độ rộng bảng, hàm bổ sung 0 vào chỉ số tra và chỉ chấp nhận mã có độ dài nằm trong số bit thực có. Mỗi luồng giữ bộ đệm cục bộ và ghi vào khoảng đầu ra riêng của chunk. [Bộ giải mã song song của ứng viên](https://github.com/lttung-ai/TTSS_20261/blob/fee1c9efc78d61fcb93ee93c0076a427df9af509/bai2-huffman/src/par/decode.cpp)
2. **Vì sao cần báo cả `seq → par11` lẫn `par1 → par11`?** `seq` dùng `CanonDecoder`, còn `par` dùng bảng tra. Với giải nén random 100 MiB trong pilot, tỷ số trung vị `seq/par11` là 5,485 lần. Khi giữ cùng đường `par` và chỉ tăng từ 1 lên 11 luồng, tỷ số là 3,808 lần. Khi trình bày, nêu rõ hai baseline và phạm vi số liệu pilot. [Phân tích T2-12](https://github.com/lttung-ai/TTSS_20261/blob/58fb2369b9d2c043dd6e4ddc670e0f4098179f30/bai2-huffman/deliverables/report/04a_t2_12_speedup.md)
3. **Hai đường giải nén phản ứng thế nào với bit đệm hoặc payload thừa?** Từ file nén của `BAACA`, lật bit thấp nhất ở byte cuối. Từ file nén hợp lệ của dữ liệu rỗng, nối thêm một byte `00`. Bản `par` với cả `static` và `dynamic` từ chối và giữ nguyên đầu ra ở cả hai ca. Bản `seq` trả mã 0 ở cả hai ca, lần lượt ghi `BAACA` và ghi tệp rỗng đè lên đầu ra có sẵn. Đường `seq` trả về sớm nếu kích thước gốc bằng 0 và không kiểm bit đệm sau mỗi chunk. Hai quan sát này cần TV1 rà soát với đặc tả trước khi chốt ứng viên. [Đặc tả HUFP](../docs/02_format_spec.md) · [Mã tuần tự của ứng viên](https://github.com/lttung-ai/TTSS_20261/blob/fee1c9efc78d61fcb93ee93c0076a427df9af509/bai2-huffman/src/seq/seq_codec.cpp) · [T2-10](https://github.com/lttung-ai/TTSS_20261/issues/40)

Các ví dụ trình bày đã chạy trên đúng phiên bản ghi ở trên. Phần chạy thử này là rà soát kỹ thuật ngày 18/12. Hai buổi hỏi đáp chéo của nhóm và xác nhận từ TV1 được ghi vào bảng bên dưới khi có kết quả thực tế.

## Biên bản hai buổi tổng duyệt của nhóm

TV1 điều phối và xác nhận. Trong mỗi buổi, TV2 trình bày cả hai bài, chạy ví dụ và ghi lại câu hỏi chéo phát sinh. Điền bảng sau buổi họp và cập nhật kết quả ở issue #45 khi TV1 đã rà soát. [T2-15](https://github.com/lttung-ai/TTSS_20261/issues/45) · [T1-16](https://github.com/lttung-ai/TTSS_20261/issues/29)

| Buổi | Ngày, người tham dự | Nội dung chuẩn bị | Câu hỏi thực tế, phần cần sửa, người phụ trách và hạn | Xác nhận TV1 |
|---|---|---|---|---|
| 1 | Chờ tổng duyệt | Bài 1 trace block cuối và phép reduction. Bài 2 trace `BAACA` từ histogram đến ghi payload, sau đó đọc mã sát cuối chunk. | Điền sau buổi 1. | Chờ xác nhận. |
| 2 | Chờ tổng duyệt | Bài 1 giải thích sai số và cách đọc CSV benchmark. Bài 2 đổi lịch OpenMP, demo file hỏng và trả lời lại các mục cần sửa từ buổi 1. | Điền sau buổi 2. | Chờ xác nhận. |
