# Huffman — thực nghiệm (bản thảo ngày 3)

**Cập nhật 19/12/2026.** Tag `v1.0` trỏ tới `9c67da4`. Trên đúng tag, TV3 đã kiểm lại hai ca Q13, round-trip 600 MiB, ASan/UBSan và TSan/Archer. Phần số liệu hiệu năng chính thức còn chờ TV2 xác nhận H09. [Hồ sơ kiểm tra](../../../docs/tv3/day3/updates/2026-12-19/README.md)

> **Cập nhật 18/12/2026 — lỗi đúng/sai Q13 đã tái hiện.** Bộ CLI mới trên nhánh hồi quy TV2 đạt 215 PASS, 2 FAIL. Hai ca seq chấp nhận bit đệm cuối khác 0 hoặc payload thừa cho dữ liệu rỗng và ghi đè đầu ra cũ; par static/dynamic từ chối đúng. Kết quả 211/211 bên dưới thuộc bộ test cũ ngày 17/12, không chứng minh hai ca mới đã đạt. Chưa đủ điều kiện đóng băng hoặc đo chính thức. [Hồ sơ cập nhật](../../../docs/tv3/day3/updates/2026-12-18/README.md), [log/ca tái hiện](../../../docs/tv3/day3/updates/2026-12-18/evidence/regression.json).

## Phiên bản và trạng thái hiện tại

Kiểm GitHub lúc 2026-12-17T14:14:22+07:00: [PR #75](https://github.com/lttung-ai/TTSS_20261/pull/75) là ứng viên mới, head `fee1c9efc78d61fcb93ee93c0076a427df9af509`, chưa phải tag đóng băng. Trạng thái chính thức **BLOCKED_NO_V1_0**; chưa có bộ số liệu chính thức v1.0, chưa hoàn tất T3-10/T3-11/T3-13. [Snapshot](../../../docs/tv3/day3/evidence/github_snapshot.json), [tag remote](../../../docs/tv3/day3/evidence/release.json), [H09 ứng viên](../../../docs/tv3/day3/evidence/upstream/H09_candidate.md).

Môi trường Mac M3 Pro/Docker đã chọn như [hồ sơ ngày 2](../../../docs/tv3/day2/ENVIRONMENT.md), cùng affinity/compiler/Release, không chạy các phép đo đồng thời. Dữ liệu sinh seed 1 với SHA-256 từ ngày 1, gồm text/random/skewed/binary ở 10 MiB/100 MiB/1 GiB. Không tự chuyển số đo v0.2 hoặc ứng viên thành số liệu v1.0.

## Kiểm thử và thử công cụ trên ứng viên mới

TV3 chạy lại Release CTest 7/7 và CLI 211/211 trên head ứng viên; không chạy lại Q16 600 MiB hoặc sanitizer ngày 3. Log Q16/sanitizer của TV2 được lưu riêng, tested SHA `5ffc4fcadfbae572726493fce01d1e84f964bffe`; mã nguồn, CMake, test và script của head ứng viên được so Git diff và không thay đổi so với SHA TV2 đã kiểm. Đây là đối chiếu nguồn, không phải khai báo đã kiểm sanitizer trên commit head. [Log TV3](../../../docs/tv3/day3/evidence/candidate/), [manifest](../../../docs/tv3/day3/evidence/candidate.json).

Runner với `--require-tag v1.0` đã từ chối ứng viên trước khi ghi CSV/env. Pilot mới chỉ dùng static, chunk1MiB, seq/par1/par11, text10MiB/random100MiB, 5 lần/cấu hình: 60 lượt và 12 nhóm. Mọi lượt giải nén khớp SHA-256. Đo tổng thời gian riêng cho nén/giải nén:

| File | Thao tác | Par thread | Seq median total (s) | Par median total (s) | S |
|---|---|---|---|---|---|
| random_100MiB.bin | compress | 1 | 0.275139 | 0.232981 | 1.181 |
| random_100MiB.bin | compress | 11 | 0.275139 | 0.103800 | 2.651 |
| random_100MiB.bin | decompress | 1 | 0.561472 | 0.389724 | 1.441 |
| random_100MiB.bin | decompress | 11 | 0.561472 | 0.102356 | 5.485 |
| text_10MiB.bin | compress | 1 | 0.041311 | 0.041497 | 0.996 |
| text_10MiB.bin | compress | 11 | 0.041311 | 0.014360 | 2.877 |
| text_10MiB.bin | decompress | 1 | 0.068779 | 0.050875 | 1.352 |
| text_10MiB.bin | decompress | 11 | 0.068779 | 0.012966 | 5.305 |

[CSV/env/biểu đồ ứng viên](../../results/day3/candidate_pilot/). Thay đổi T2-16 nằm ở bộ đệm bit của đường giải mã par; baseline seq vẫn dùng CanonDecoder. Số đo này khác ngày 2 về phiên bản và thời điểm; không suy ra mức cải thiện nhân quả bằng cách chia hai đợt đo. TV2 có [phép đo cặp trước/sau trên Windows](https://github.com/lttung-ai/TTSS_20261/blob/feature/tv2-t2-16/bai2-huffman/docs/07_t2_16_decode_optimization.md); không trộn số liệu đó với máy Mac.

## Đối chiếu phân tích TV2, cập nhật 18/12

TV3 đã tính lại 52 ô số trong báo cáo T2-12 từ CSV pilot gốc; tất cả khớp ở độ làm tròn công bố. Bảng bổ sung giữ nguyên pilot ứng viên, không phải số liệu chính thức. G(11)=T_par1/T_par11 giúp xem scaling trên cùng đường par, còn S(11)=T_seq/T_par11 gồm cả khác biệt decoder.

| File | Thao tác | S(11) | E(11) | G(11) | I/O ở par11 | A(11) minh họa |
|---|---|---|---|---|---|---|
| text_10MiB.bin | compress | 2.877 | 26.2% | 2.890 | 39.6% | 4.484 |
| text_10MiB.bin | decompress | 5.305 | 48.2% | 3.924 | 42.9% | 6.387 |
| random_100MiB.bin | compress | 2.651 | 24.1% | 2.245 | 56.1% | 3.286 |
| random_100MiB.bin | decompress | 5.485 | 49.9% | 3.808 | 45.7% | 5.238 |

I/O là median của (t_io_read+t_io_write)/t_total tính từng lượt, không phải tỷ số hai median. Mô hình Amdahl dùng f=median((t_io_read+t_tree+t_io_write)/t_total) ở par1 và A(p)=1/(f+(1−f)/p). Đây là mô hình minh họa khi giả định phần còn lại chia đều, không phải phép đo giới hạn phần cứng. Đường seq đo khởi tạo CanonDecoder trong t_decode, còn par đo dựng bảng ở t_tree; không so t_tree=0 của seq như chi phí dựng bảng bằng 0.

Ở par11, I/O chiếm khoảng 39,6–56,1% tổng thời gian, còn t_tree chỉ khoảng 0,006–0,051%; tối ưu dựng mã riêng có ít dư địa trong pilot này. G(11) giải nén khoảng 3,8–3,9 lần, thấp hơn S(11) vì par1 đã nhanh hơn seq. Chỉ có par1 và par11 nên chưa xác định điểm bão hòa hoặc phân định chi phí OpenMP/bộ nhớ/lõi hỗn hợp. [Đối chiếu số liệu](../../../docs/tv3/day3/updates/2026-12-18/evidence/analysis_audit.json), [CSV dẫn xuất](../../../docs/tv3/day3/updates/2026-12-18/evidence/pilot_scaling_audit.csv), [báo cáo TV2](https://github.com/lttung-ai/TTSS_20261/blob/58fb2369b9d2c043dd6e4ddc670e0f4098179f30/bai2-huffman/deliverables/report/04a_t2_12_speedup.md).

## Chạy thử khảo sát tham số, v0.2

Vì chưa có v1.0, ma trận khảo sát được chạy để kiểm quy trình trên v0.2: random/skewed100MiB × chunk64/256/1024/4096KiB × static/dynamic × seq/par11 × compress/decompress ×5 = 320 lượt/64 nhóm. Đây là **REHEARSAL_V0_2_NOT_OFFICIAL**, phải đo lại trên bản đóng băng sau T3-10. Không thay kết quả khảo sát v1.0 bằng bảng dưới.

| File | Thao tác | Schedule | Chunk nhanh nhất trong khảo sát (KiB) | Median total (s) | IQR/median |
|---|---|---|---|---|---|
| random_100MiB.bin | compress | static | 1024 | 0.098119 | 4.0% |
| random_100MiB.bin | compress | dynamic | 64 | 0.093627 | 2.6% |
| random_100MiB.bin | decompress | static | 1024 | 0.107910 | 5.5% |
| random_100MiB.bin | decompress | dynamic | 64 | 0.101333 | 6.7% |
| skewed_100MiB.bin | compress | static | 256 | 0.103223 | 2.0% |
| skewed_100MiB.bin | compress | dynamic | 64 | 0.097737 | 0.1% |
| skewed_100MiB.bin | decompress | static | 64 | 0.132900 | 1.9% |
| skewed_100MiB.bin | decompress | dynamic | 64 | 0.129083 | 5.1% |

[CSV thô/tổng hợp](../../results/day3/params_rehearsal_v0_2/), [10 biểu đồ khảo sát thử](../../results/day3/params_rehearsal_v0_2/figures/). Mỗi chunk/schedule có baseline seq riêng, không ghép baseline trùng. Kết quả "nhanh nhất" chỉ là lựa chọn từ 4 chunk đã đo; cần xem IQR/min–max/std và không chọn một chunk tối ưu chung cho mọi loại dữ liệu dựa trên bảng này.

## Phương pháp đo, công thức và giới hạn

Mỗi cấu hình gồm 5 lần chạy tiến trình độc lập. Median, min–max, Q1/Q3 inclusive, IQR và độ lệch chuẩn mẫu được ghi trong summary và tính lại độc lập từ raw. S=T_seq_total/T_par_total theo cùng file/chunk/schedule/op; E=S/p. Throughput=byte dữ liệu gốc/T_total/10⁶ MB/s; ratio=byte nén/byte gốc. Throughput giải nén vẫn dùng kích thước gốc. Kích thước file/chunk ghi MiB/KiB, không nhầm với đơn vị thập phân của throughput.

Mọi lượt giải nén được runner đối chiếu SHA-256. Runner nén 5 lần rồi giải nén 5 lần từ file nén cuối; không tuyên bố đã round-trip riêng từng file của 5 lượt nén. Ngày 2 có kiểm tất định độc lập trên v0.2; ứng viên có đối chiếu seq/par trong bộ CLI ngày 3. Đầu vào được đọc để hash trước đo; không xóa cache hoặc fsync. Input bind mount, output tạm trong container; I/O tổng không đại diện SSD thuần.

Histogram production dùng local+reduction, có hàm atomic trong mã và unit test đối chiếu đúng nhưng chưa thấy CSV benchmark riêng của TV2 cho atomic/local. Vì CLI không chọn histogram, ma trận này không gắn nhãn atomic hoặc suy ra speedup atomic/local từ t_hist. CLI chỉ hỗ trợ boundary pad; pack/atomic OR không được đưa vào ma trận. Giới hạn này giữ nguyên trong khảo sát chính thức nếu chưa có bàn giao mới.

Để giải thích bão hòa, đối chiếu t_io_read/t_hist/t_tree/t_encode/t_decode/t_io_write với t_total; không tự quy toàn bộ cho RAM. Pha nối tiếp, chi phí OpenMP, số chunk và lõi hỗn hợp đều có thể ảnh hưởng; chưa đo bộ đếm cache hoặc băng thông vật lý. Không dùng số liệu pilot làm kết luận hiệu năng cuối.

## Cần bổ sung sau bàn giao

1. Nhận v1.0, review TV1 và log TV2 trên đúng SHA; kiểm lại tag/clone sạch, ghi acceptance có link minh chứng.
2. Chạy 12 file chính thức, mỗi file seq và par1/2/4/8/11, chunk1MiB, static, nén/giải nén, 5 lần: 720 lượt/144 nhóm. Có thể chia shard theo file, giữ log lỗi và chỉ chạy lại phần bị ảnh hưởng.
3. Khi T3-10 hoàn tất, chạy ma trận tham số trên đúng v1.0 (320 lượt/64 nhóm) và nhận đo histogram riêng từ TV2 nếu có.
4. Xuất biểu đồ chính thức speedup/efficiency/throughput/ratio, phân tích phiên bản cuối và đưa bảng/hình vào phần này. Review TV1/TV2 còn chờ; chưa tự nghiệm thu.
