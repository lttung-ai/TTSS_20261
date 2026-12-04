# 01 — Thiết kế song song theo PCAM (Huffman)

> Chủ sở hữu: TV1 (review: TV2) · Nhiệm vụ T1-03.
> Bản hoàn chỉnh, **soạn với sự hỗ trợ của AI** (ghi trong `AI_USAGE.md`). Người chịu trách nhiệm phải đọc, sửa cho đúng với cài đặt thật
> và giải thích được từng ô (có bộ câu hỏi tự kiểm ở mục 5).
> Dựa trên các quyết định đã chốt: [00_scope.md](00_scope.md), [02_format_spec.md](02_format_spec.md)
> (một cây toàn cục, mã canonical, độ dài mã ≤ 15, chunk có offset 64-bit trong header, chế độ byte biên `pad`).

## 1. Bài toán và các pha

Ký hiệu: n = số byte dữ liệu, C = số chunk (= n / chunk_size), T = số thread.

| Pha | Việc | Chi phí | Song song? |
|---|---|---|---|
| P0 | Đọc file vào bộ nhớ | O(n), I/O | Không (tuần tự) |
| P1 | Histogram: đếm tần suất 256 giá trị byte | O(n) | **Có** |
| P2 | Dựng mã: cây Huffman, giới hạn 15 bit, gán canonical | O(256·log 256) | Không (quá nhỏ) |
| P3a | Số bit mã của từng chunk | O(n) | **Có** |
| P3b | Bit offset đầu mỗi chunk (prefix sum) | O(C) | Không (đủ nhỏ) |
| P3c | Mã hóa: ghi bit vào vùng của chunk | O(n) | **Có** |
| P4 | Ghi header (+CRC) và file nén | O(n), I/O | Không (tuần tự) |
| D | Giải nén: đọc header, dựng bảng tra, giải mã từng chunk, ghi | O(n) | **Có** (giải mã chunk) |

Mỗi pha song song chỉ quét dữ liệu một lần và làm rất ít phép tính trên mỗi byte, nên bài toán **bị giới hạn bởi băng thông bộ nhớ** (xem mục 4).

## 2. PCAM theo từng pha

### 2.1 Histogram (P1)

| Bước | Nội dung |
|---|---|
| Partition | Mỗi byte vào làm tăng đúng một trong 256 bộ đếm. Chia mảng đầu vào thành các chunk (cùng chunk với định dạng file) và coi mỗi chunk là một tác vụ. |
| Communication | Bộ đếm là dữ liệu **ghi chung**. Phương án A (atomic): mọi thread cùng tăng 256 bộ đếm dùng chung, xung đột nặng khi phân phối lệch mạnh (vài giá trị byte chiếm gần hết, cùng địa chỉ). Phương án B (cục bộ): mỗi thread có histogram riêng (256 × 8 byte = 2 KiB, căn theo 64 byte để tránh false sharing), cuối cùng cộng T mảng, chi phí O(256·T), không đáng kể. |
| Agglomeration | Một histogram cho **mỗi thread** (không phải mỗi chunk); nhiều chunk gộp cho một thread. |
| Mapping | `omp parallel for` với `schedule(static)`; thread nhận các dải liên tiếp (tốt cho cache và prefetch). |

Quyết định: **B là mặc định**, A để so sánh ở T3-11. Kết quả A, B và bản tuần tự phải bằng nhau (Q08). Tổng các số nguyên có tính kết hợp nên tần suất không phụ thuộc số thread.

*Phương án mở rộng (không bắt buộc):* giữ histogram theo từng chunk (C × 2 KiB; 1 GiB dữ liệu, chunk 1 MiB là khoảng 2 MiB). Khi đã có độ dài mã, số bit của chunk = Σ hist_chunk[s] · len[s], chỉ cần O(256) thay vì quét lại chunk, nên **bỏ được pass P3a**, giảm số lần quét dữ liệu từ 3 xuống 2. Đánh giá nếu còn thời gian ở T3-11.

### 2.2 Dựng mã (P2)

| Bước | Nội dung |
|---|---|
| Partition | Cây Huffman dựng tham lam: mỗi bước gộp 2 nút nhỏ nhất, các bước **phụ thuộc tuần tự**. Chỉ có tối đa 256 ký hiệu. |
| Communication | Không đáng kể (đầu vào 256 số, đầu ra 256 độ dài mã). |
| Agglomeration | Gộp toàn bộ thành một tác vụ. |
| Mapping | Thread chính (hoặc `omp single`). Chi phí cỡ vài chục micro-giây, nhỏ hơn rất nhiều so với quét n byte nên không đáng song song. |

Đây là phần tuần tự theo Amdahl nhưng rất nhỏ. Tính **xác định**: dùng quy tắc phá hòa ở spec mục 4 (tần suất nhỏ trước, rồi giá trị byte nhỏ nhất trong cây con); nếu độ sâu > 15 thì thu nhỏ tần suất `f ← 1 + f/2` và dựng lại.

### 2.3 Số bit từng chunk và offset (P3a, P3b)

| Bước | Nội dung |
|---|---|
| Partition | bits(c) = tổng len[byte] của các byte trong chunk c: tác vụ độc lập theo chunk. |
| Communication | Đọc chung bảng len[256] (256 byte, chỉ đọc). Kết quả là mảng C số 64-bit, mỗi thread ghi phần tử riêng. |
| Agglomeration | Chunk gán cho thread theo khối (static). |
| Mapping | `omp parallel for`. |

**Offset (prefix sum):** offset[i] = tổng bit của các chunk trước i; ở chế độ `pad` mỗi chunk được làm tròn lên bội của 8 bit khi cộng. Với C cỡ vài trăm đến vài nghìn, chạy tuần tự chỉ mất vài micro-giây, **rẻ hơn chi phí mở vùng song song**; chỉ cân nhắc prefix sum song song khi C rất lớn (chunk cỡ KiB trên file cỡ GiB). Pha P3b là điểm đồng bộ: cần bit của **tất cả** chunk trước đó.

### 2.4 Mã hóa (P3c)

| Bước | Nội dung |
|---|---|
| Partition | Sau khi có offset, mỗi chunk là một tác vụ **độc lập hoàn toàn**. |
| Communication | Đọc chung code[256] và len[256] (khoảng 3 KiB, nằm trong L1). Ghi: mỗi chunk vào vùng byte riêng [offset/8, offset/8 + ceil(bits/8)). Ở chế độ `pad` các vùng **không chồng nhau**, nên không cần atomic và không có race. Chế độ `pack` (phương án so sánh): byte biên giữa hai chunk bị hai thread cùng chạm, cần atomic OR hoặc ghép byte biên ở pha thứ hai. |
| Agglomeration | Mỗi thread có bộ ghi bit 64-bit cục bộ, xả ra bộ nhớ theo từng khối 8 byte (ít thao tác ghi bộ nhớ hơn ghi từng bit/byte). |
| Mapping | `schedule(static)` vì chi phí tỉ lệ với số byte và các chunk bằng nhau (trừ chunk cuối). `dynamic` để so sánh. Buffer đầu ra cấp phát **một lần** theo tổng kích thước đã biết. |

### 2.5 Giải nén (D)

| Bước | Nội dung |
|---|---|
| Partition | Chunk giải mã độc lập nhờ `chunk_bit_offset[i]` lưu trong header (đây là lý do phải lưu offset). |
| Communication | Bảng tra giải mã 2^15 × 2 byte = 64 KiB, chỉ đọc (nằm trong L2). Đầu ra chunk i ghi vào [i·chunk_size, …) đã biết trước, không chồng nhau. |
| Agglomeration | Như mã hóa: nhiều chunk cho một thread. |
| Mapping | `omp parallel for` + `schedule(static)`. |

Lưu ý quan trọng (liên quan Q13): **kiểm tra header, offset không giảm và nằm trong payload TRƯỚC khi vào vùng song song**; ngoại lệ C++ **không được ném ra khỏi vùng OpenMP**, nên khi gặp mã sai trong vùng song song, đặt một cờ lỗi (atomic), thoát sớm, và sau vùng song song mới kiểm cờ rồi ném lỗi.

### 2.6 I/O (P0, P4)

Đọc và ghi file là phần tuần tự cố định của Amdahl; đo riêng `t_io_read`, `t_io_write`. Lần chạy đầu đọc từ đĩa, các lần sau từ bộ nhớ đệm của hệ điều hành: ghi cách xử lý (chạy nóng hay xóa cache) trong `04_environment.md`.

## 3. Sơ đồ phụ thuộc dữ liệu

Nén:

```mermaid
flowchart TD
    A["P0: Đọc file (tuần tự)"] --> B["P1: Histogram (song song)"]
    B --> C["Cộng các histogram cục bộ (reduction)"]
    C --> D["P2: Dựng độ dài mã 15 bit + canonical (tuần tự, 256 ký hiệu)"]
    D --> E["P3a: Số bit từng chunk (song song)"]
    E --> F["P3b: Prefix sum, offset từng chunk (tuần tự)"]
    F --> G["Ghi header + CRC (tuần tự)"]
    F --> H["P3c: Mã hóa từng chunk vào vùng riêng (song song)"]
    G --> I["P4: Ghi file nén (tuần tự)"]
    H --> I
```

Giải nén:

```mermaid
flowchart TD
    A["Đọc file nén (tuần tự)"] --> B["Đọc và kiểm tra header + CRC (tuần tự)"]
    B --> C["Dựng bảng tra giải mã 2^15 (tuần tự)"]
    C --> D["Giải mã từng chunk từ chunk_bit_offset (song song)"]
    D --> E["Kiểm tra cờ lỗi, đủ original_size byte"]
    E --> F["Ghi file đã giải nén (tuần tự)"]
```

## 4. Giới hạn hiệu năng và phân tích cần làm khi có số đo

**Amdahl.** S(p) = 1 / (s + (1 − s)/p), với s = phần tuần tự = (t_io_read + t_tree + t_io_write + các phần tuần tự khác) / t_total của **bản tuần tự**. Lấy s từ CSV đo thật (cột `t_*`), **không điền số ước đoán**.

**Băng thông bộ nhớ.** Mỗi pha song song đọc n byte; khi các thread đã dùng hết băng thông, thêm thread không tăng tốc nữa dù s nhỏ. Cách kiểm: vẽ throughput (MB/s) theo số thread; nếu đường phẳng đi thì bị giới hạn bởi bộ nhớ.

**Máy đo (xem D10 trong `00_scope.md`).** Intel Core i7-13650HX: 14 lõi vật lý, 20 luồng logic, kiến trúc lai (theo thông số hãng: lõi hiệu năng có SMT và lõi tiết kiệm; kiểm lại trong tài liệu hãng). Speedup có thể không tăng đều khi vượt số lõi hiệu năng; SMT cho lợi ích nhỏ với bài toán giới hạn bộ nhớ. Ghi cách ghim luồng (`OMP_PROC_BIND`, `OMP_PLACES`) và chạy WSL2 trên máy ảo nên dao động có thể lớn hơn máy Linux thật.

**Chi phí khởi tạo song song.** Với file rất nhỏ, mở vùng song song và đồng bộ có thể làm bản song song **chậm hơn** bản tuần tự; dùng để giải thích kết quả ở kích thước nhỏ.

**Chọn chunk size.**

| | Chunk nhỏ | Chunk lớn |
|---|---|---|
| Cân bằng tải | Tốt (nhiều chunk) | Kém nếu ít chunk hơn số thread |
| Overhead header | 8 byte mỗi chunk: 4 KiB → 0,195%; 64 KiB → 0,012%; 1 MiB → 0,00076% kích thước gốc | Rất nhỏ |
| Padding (chế độ `pad`) | Trung bình ~3,5 bit mỗi chunk | Rất nhỏ |
| Lập lịch | Nhiều lần hơn | Ít hơn |

Quy tắc kinh nghiệm: số chunk ≥ khoảng 4 đến 8 lần số thread. Với 20 luồng cần 80 đến 160 chunk: file 10 MB nên dùng chunk ≤ 128 KiB (≈ 80 chunk); file 100 MB với chunk 1 MiB được ≈ 100 chunk; file 1 GB với chunk 1 MiB được ≈ 1000 chunk. Khảo sát chunk ∈ {64 KiB, 256 KiB, 1 MiB, 4 MiB} ở T3-11.

**Tính xác định.** Histogram là tổng số nguyên (kết quả không đổi theo số thread); cây dựng tuần tự theo quy tắc phá hòa cố định; bit từng chunk và offset không phụ thuộc thread. Vì vậy **file nén giống nhau từng byte với mọi số thread** và giống bản tuần tự (kiểm bằng Q07, Q10).

**Bộ nhớ.** Đầu vào n + đầu ra khoảng n (dữ liệu ngẫu nhiên nén gần như không giảm, thêm header) + 2 KiB mỗi thread + 64 KiB bảng tra. WSL được cấp 7,6 GiB nên file 1 GiB vẫn vừa.

## 5. Câu hỏi tự kiểm (để hỏi đáp chéo)

1. **Vì sao dựng cây Huffman không song song?** Chỉ 256 ký hiệu nên chi phí cỡ micro-giây, rất nhỏ so với quét n byte; các bước gộp lại phụ thuộc tuần tự.
2. **Vì sao header phải lưu bit offset từng chunk?** Mã Huffman có độ dài thay đổi nên không thể biết chunk i bắt đầu ở bit nào nếu chưa giải mã các chunk trước; lưu offset cho phép giải nén các chunk song song.
3. **Vì sao chế độ `pad` không có race?** Mỗi chunk bắt đầu ở ranh giới byte và ghi vào vùng byte riêng, nên hai thread không bao giờ ghi vào cùng một byte.
4. **Histogram atomic và cục bộ khác nhau khi dữ liệu lệch mạnh thế nào?** Atomic: nhiều thread cùng cập nhật một vài bộ đếm nóng nên xếp hàng và chậm; cục bộ: mỗi thread cập nhật bộ đếm riêng, chỉ cộng một lần ở cuối.
5. **Vì sao file nén giống nhau với mọi số thread?** Xem mục "Tính xác định" ở trên.
6. **Vì sao speedup có thể bão hòa?** Phần tuần tự (I/O, dựng mã) theo Amdahl, và băng thông bộ nhớ hữu hạn; với chip lai còn do lõi tiết kiệm và SMT.
7. **File 10 MB, chunk 1 MiB, 20 luồng thì sao?** Chỉ có khoảng 10 chunk nên một nửa số luồng không có việc; cần chunk nhỏ hơn.
8. **Lỗi gặp trong vùng song song xử lý thế nào?** Dùng cờ lỗi atomic, thoát vùng, kiểm cờ sau vùng rồi mới ném lỗi (không ném ngoại lệ ra khỏi vùng OpenMP).

## 6. Nguồn

- I. Foster, *Designing and Building Parallel Programs*, Addison-Wesley, 1995 — phương pháp PCAM (chương 2).
- D. A. Huffman, "A Method for the Construction of Minimum-Redundancy Codes", *Proc. IRE* 40(9), 1952.
- Cách giới hạn độ dài mã bằng thu nhỏ tần suất: tham khảo hàm `BZ2_hbMakeCodeLengths` trong mã nguồn bzip2 (J. Seward).
