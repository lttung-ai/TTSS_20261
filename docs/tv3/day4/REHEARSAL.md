# Tổng duyệt phần thực nghiệm của TV3

Dùng [PowerPoint 6 slide](../../../bai2-huffman/deliverables/slides/04_experiments_TV3_draft.pptx), [báo cáo Bài 1](../../../bai1-dot-product/deliverables/report/04_results.md) và [báo cáo Huffman](../../../bai2-huffman/deliverables/report/04_results.md). Mở mã ở `bai1-v1.0` (`6cf2ac0`) và Huffman `v1.0` (`9c67da4`). Có thể dùng bản dựng từ mục [Chạy nhanh](README.md#chạy-nhanh-từ-checkout-sạch).

## Lượt 1 — trình bày 6 phút

| Slide | Thời gian | Lời nói gợi ý |
|---|---:|---|
| 1. Thực nghiệm | 0:00–0:30 | “Em trình bày cách nhóm kiểm đúng và đo hai bài OpenMP, sau đó giải thích trường hợp thêm luồng có lợi và trường hợp thời gian bắt đầu bão hòa.” |
| 2. Môi trường và cách đo | 0:30–1:15 | “Cả hai bài dùng Mac M3 Pro/Docker, GCC Release và cấu hình ghim luồng đã ghi. Bài 1 lấy thời gian tính tích vô hướng. Huffman lấy thời gian tổng, gồm I/O, và tách nén với giải nén. Mỗi cấu hình chính có 5 lượt và dùng trung vị.” |
| 3. Kiểm đúng | 1:15–2:10 | “Tích vô hướng có 1.241 ca đơn vị và 64 cấu hình CLI. Huffman kiểm SHA-256 sau giải nén, kiểm tệp hỏng giữ nguyên đầu ra cũ, và kiểm tệp 600 MiB có offset vượt 2³² bit. Trong hai ma trận Huffman, cả 520 lượt giải nén đều khớp SHA-256.” |
| 4. Tích vô hướng | 2:10–3:10 | “Ở 10⁸ phần tử, `block_simd` block 4096, 4 luồng đạt 13,868 ms so với 105,302 ms của `seq`, tức 7,59×. Tỷ số gồm lợi ích SIMD. Ở hai cỡ nhỏ, trung vị có độ phân tán lớn hơn. Nhóm giữ ma trận chính và lưu riêng lượt kiểm lại.” |
| 5. Huffman | 3:10–4:25 | “`skewed` 100 MiB ở 11 luồng giải nén nhanh 9,94× so với `seq`, và 5,79× so với `par1`. Bản tuần tự dùng `CanonDecoder`, bản song song dùng `DecodeTable`. Nhìn dòng `random` 1 GiB trên slide, I/O chiếm khoảng 66,5% thời gian nén, nên giảm thời gian tính toán có mức lợi ích hữu hạn.” |
| 6. Khảo sát và kết luận | 4:25–5:35 | “Khảo sát đo chunk 64 KiB đến 4 MiB với hai lịch trên `random` và `skewed` 100 MiB. Nén `skewed` qua `static` 1 MiB và `dynamic` 256 KiB chỉ chênh khoảng 0,11% ở trung vị và Q1–Q3 chồng nhau. Vì vậy, hãy đọc trung vị cùng độ phân tán. Hiệu năng phụ thuộc dữ liệu, thao tác và cấu hình.” |
| Chốt | 5:35–6:00 | “Các bảng trong slide truy vết về CSV, phiên bản và lệnh tái lập. Em có thể mở log kiểm đúng hoặc chạy lại ví dụ block cuối và ví dụ chunk ngay ở phần hỏi đáp.” |

Để giữ trong 6 phút, trình bày theo slide trước và chạy terminal trong lượt hỏi đáp. Chuẩn bị sẵn [bảng speedup theo pha](../../../bai2-huffman/results/day3/official_report/scaling.csv), [số liệu khảo sát](../../../bai2-huffman/results/day3/official_report/params.csv) và [log chạy thử kỹ thuật](evidence/rehearsal/rehearsal-demo.log).

## Lượt 2 — hỏi đáp chéo và demo

| Câu hỏi | Trả lời trong 20–40 giây |
|---|---|
| SHA-256 kiểm điều gì? | So mã băm nội dung đã giải nén với đầu vào gốc để kiểm round-trip. So từng byte file nén `seq`/ `par` với cùng cấu hình trả lời câu hỏi khác về tính tất định. Runner giải nén tệp nén cuối nhiều lần và kiểm SHA ở mỗi lượt. |
| Median, IQR và min–max dùng ra sao? | Median là giá trị giữa. IQR là Q3−Q1, mô tả độ rộng nửa giữa. Min–max cho thấy toàn bộ dải. Với 5 mẫu, đọc cả độ phân tán khi hai trung vị sát nhau. |
| Tính speedup, efficiency và throughput thế nào? | `S=T_seq/T_par`, `E=S/p`. Bài 1 dùng `compute`, Huffman dùng `t_total` theo từng thao tác. Throughput Huffman bằng byte gốc chia thời gian, đổi sang MB/s bằng 10⁶. Tỷ lệ nén bằng byte nén chia byte gốc. |
| Vì sao Huffman cần cả `seq` và `par1` làm mốc? | `seq/par11` trả lời người dùng nhanh hơn bao nhiêu khi đổi từ bản tuần tự sang bản song song. `par1/par11` giữ cùng đường giải mã để xem ảnh hưởng thêm luồng. Hai tỷ số của `skewed` 100 MiB lần lượt là 9,94× và 5,79×. |
| Ca 600 MiB chứng minh offset 64-bit thế nào? | Bản `v1.0` dùng 600 chunk 1 MiB. Đọc offset cuối trong header được 5.024.776.192 bit, lớn hơn 4.294.967.296 bit. Sau giải nén, so SHA-256 với tệp gốc. |
| Một byte biên giữa chunk có thể gây race ra sao? | Nếu ghép bit liên tục, hai luồng có thể cùng ghi vào hai vùng bit của một byte. `pad` bắt đầu mỗi chunk ở biên byte, nên các vùng ghi độc lập. Với `BAACA` chia theo 2 byte, offset là 0, 8, 16 bit và payload có 7 bit hữu ích. |
| Hai lỗi Q13 đã sửa xuất hiện ở đâu? | Seq trên ứng viên chấp nhận bit đệm cuối khác 0, và payload thừa của dữ liệu rỗng. Tag `v1.0` từ chối cả hai, trả mã 1 và giữ nguyên tệp đầu ra đã tồn tại. Dùng log cùng tag để cho xem ca kiểm. |
| Vì sao thêm luồng đôi khi chậm hơn? | Mở `text` 1 GiB. Median nén là 1,333 s ở 8 luồng và 1,511 s ở 11. Đo tổng thấy phần I/O lớn. Đồng bộ, phân việc, băng thông và cách Docker/macOS lập lịch là các yếu tố có thể góp phần. Mức đóng góp của từng yếu tố chưa được đo riêng. |
| Ước lượng Amdahl so với số đo ra sao? | Nén `random` 1 GiB có khoảng 38,3% thời gian `par1` ở I/O và dựng mã. Mô hình với phần này cố định ước lượng 2,28× ở 11 luồng. Số đo là 1,79× cùng mốc `par1`. Xem thêm các ví dụ trong [phân tích đã đối chiếu của TV2](https://github.com/lttung-ai/TTSS_20261/pull/108). |
| Vì sao efficiency của Bài 1 có thể >100%? | So `block_simd` với seq đổi cả cách tính và số luồng. `7,59/4≈1,90` bao gồm lợi ích SIMD và nguồn dữ liệu/cache; để bàn riêng mở rộng số luồng, giữ nguyên biến thể và so với bản 1 luồng. |
| So histogram atomic/cục bộ ở đâu? | TV3 đo trực tiếp hai hàm của TV2 trên buffer 100 MiB với 11 luồng, cùng SHA phát hành. Tỷ số thời gian pha histogram là 127,54× trên `random` và 146,04× trên `skewed`. Binary benchmark chính dùng histogram cục bộ. |
| Khi review hỏi cách ngăn ghép số liệu khác máy hoặc khác phiên bản? | Mỗi checkpoint ghi tag/SHA nguồn, SHA binary, CPU affinity và biến OpenMP. Trước khảo sát, runner kiểm đủ 12 checkpoint, đối chiếu từng mã băm và `env.json`. [Các góp ý và minh chứng](REVIEW.md#review-pr-76-và-77) |

### Demo ngắn

Trong checkout `bai1-v1.0`, dự đoán ba block `[0,5)`, `[5,10)`, `[10,13)`, rồi chạy:

```bash
OMP_DYNAMIC=FALSE OMP_SCHEDULE=dynamic,1 build/dotprod \
  --variant block_simd --n 13 --threads 8 --block 5 --seed 2026 --warmup 0 --verify
```

CLI in `verify=PASS`. Khi được hỏi, chỉ vòng lặp SIMD trong block và phép reduction gộp tổng. [Mã tích vô hướng](https://github.com/lttung-ai/TTSS_20261/blob/bai1-v1.0/bai1-dot-product/src/lib/dot_product.cpp)

Trong checkout Huffman `v1.0`, dự đoán các chunk `BA` / `AC` / `A`. Bộ mã của ví dụ là `A=0`, `B=10`, `C=11`. Mở hai lệnh `cmp` để lần lượt kiểm file nén và round-trip:

```bash
mkdir -p build/rehearsal
printf BAACA > build/rehearsal/input.bin
build/huffman compress --mode seq --chunk 2 \
  --in build/rehearsal/input.bin --out build/rehearsal/seq.huf
build/huffman compress --mode par --threads 4 --schedule dynamic --chunk 2 \
  --in build/rehearsal/input.bin --out build/rehearsal/par.huf
cmp build/rehearsal/seq.huf build/rehearsal/par.huf
build/huffman decompress --mode par --threads 4 --schedule static \
  --in build/rehearsal/par.huf --out build/rehearsal/output.bin
cmp build/rehearsal/input.bin build/rehearsal/output.bin
od -An -t x1 -j 321 build/rehearsal/par.huf
```

Kết quả dự kiến `80 60 00` từ byte 321. Nếu không tiện chạy tệp 600 MiB trong buổi, mở dòng `Q16` đã ghi và chỉ hai trị số offset và SHA-256. [Log demo và Q16](evidence/rehearsal/rehearsal-demo.log) · [Đặc tả header trên tag](https://github.com/lttung-ai/TTSS_20261/blob/v1.0/bai2-huffman/docs/02_format_spec.md) · [Kịch bản của TV2](https://github.com/lttung-ai/TTSS_20261/pull/106)

## Biên bản của nhóm

| Lượt | Ngày và người tham dự | Nội dung cần kiểm | Câu hỏi thực tế, phần cần sửa, người phụ trách và hạn | Xác nhận của TV1 |
|---|---|---|---|---|
| 1 | Chờ nhóm thực hiện | Trình bày 6 phút, đối chiếu slide với CSV và chọn ví dụ cần làm rõ | Điền sau buổi | Chờ xác nhận |
| 2 | Chờ nhóm thực hiện | Hỏi đáp chéo hai bài, demo block cuối và chunk, kiểm lại các mục của lượt 1 | Điền sau buổi | Chờ xác nhận |

TV1 điều phối và xác nhận hai lượt. Tài liệu này ghi nội dung chuẩn bị của TV3. [Quy ước hỏi đáp](../../../CONTRIBUTING.md#5-hỏi-đáp-chéo) · [T1-16](https://github.com/lttung-ai/TTSS_20261/issues/29)

## Kiểm lịch sử Git cho T1-16

TV3 kiểm các nhánh `origin` đã tải ngày 21/12, gồm `main` tại `ec8870a`, nhánh ngày 4 tại `a610809` và các nhánh TV2 của PR #105, #106, #108. Số dưới đây đếm commit duy nhất theo ngày tác giả ở UTC+7, bỏ merge commit và dùng mốc quy ước 29/11/2026 của hồ sơ theo tuần. Ô ngày bắt đầu chính thức trong tracker vẫn trống.

| Thành viên | 29/11–05/12 | 06–12/12 | 13–19/12 | Từ 20/12 đến lúc kiểm |
|---|---:|---:|---:|---:|
| TV1 | 7 | 3 | 6 | 0 |
| TV2 | 5 | 12 | 14 | 4 |
| TV3 | 0 | 0 | 20 | 6 |

Hai commit tài liệu ở tuần 4 có tác giả Git là Claude, được ghi riêng. Lịch sử đã công bố có commit của cả ba tài khoản. Hai tuần đầu chưa thấy commit của TV3 trong các nhánh đã tải. TV1 xác nhận lại mốc tuần, kết quả kiểm lịch sử và checklist gói nộp khi chốt T1-16. [Đóng góp của nhóm](../../../CONTRIBUTIONS.md) · [Tracker](../../../Progress_Tracker_Huffman_Nhom_3TV_v3.xlsx)
