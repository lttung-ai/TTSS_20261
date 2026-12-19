# Cập nhật ngày 18/12 — tiếp tục công việc ngày 3

## Tình trạng mới nhất

PR #75 vẫn draft/chưa review, remote chưa có v1.0 khi kiểm. TV2 có thêm nhánh hồi quy Q13 `9e020efc9f48a40e9af2c60551382020ee519203`, báo cáo hiệu năng T2-12 `58fb2369b9d2c043dd6e4ddc670e0f4098179f30` và ghi chú song song T2-11 `d18eaf30a896ba3acfee9c0204fcf0d09a73ecf8`. [Snapshot trực tiếp](evidence/github.json), [nguồn và SHA lưu nguyên byte](evidence/upstream.json).

## Hai lỗi Q13 đã tái hiện trên máy TV3

Build Release riêng trên checkout sạch của nhánh hồi quy. Src/CMake giống hệt head ứng viên fee1c9e; thay đổi ở test/docs. CTest vẫn 7/7 PASS, nhưng bộ CLI mở rộng đạt **215 PASS / 2 FAIL**, exit1. Hai ca seq lỗi là:

| Ca | Cách tạo file hỏng | Yêu cầu | Quan sát seq |
|---|---|---|---|
| nonzero_tail_padding | Nén BAACA, chunk2byte; đặt bit thấp nhất của byte payload cuối từ0 thành1 | exit1, giữ file đầu ra có sẵn | exit0, ghi đè đầu ra bằng BAACA |
| empty_with_payload | Nén đầu vào rỗng rồi nối byte00 sau header | exit1, giữ file đầu ra có sẵn | exit0, ghi đè đầu ra thành file rỗng |

Cả hai ca được par/static4 và par/dynamic4 từ chối đúng. Tái hiện độc lập chạy thêm 6 control hợp lệ và 6 file hỏng theo 3 chế độ: cả6 control hợp lệ PASS, 4 ca hỏng par đạt hợp đồng, 2 ca hỏng seq không đạt. Như vậy lỗi không do fixture hợp lệ ban đầu bị hỏng hoặc toàn bộ decoder không chạy.

[Manifest từng ca và SHA](evidence/regression.json), [CLI thô đầy đủ](evidence/cli.log), [CTest](evidence/ctest.log), [thử cổng kiểm đúng](evidence/q13_gate_probe.json). Log lỗi được giữ nguyên; không chuyển FAIL thành PASS vì chương trình trả mã0.

**Kết quả 211/211 ngày17 vẫn là kết quả thật của bộ test cũ, chỉ chưa bao phủ hai lỗi mới.** Bản thảo/STATUS/TASKS đã bổ sung lưu ý này. Ứng viên cần người phụ trách seq sửa lỗi rồi chạy lại kiểm thử trên SHA cuối trước khi đóng băng. TV3 đã thêm hai ca độc lập vào bước kiểm trước benchmark; dù một tag xuất hiện sau này, lỗi đã biết vẫn phải được khắc phục.

## Đối chiếu phân tích T2-12

TV3 tính lại **52 ô số** từ CSV pilot ngày17: median seq/par1/par11, S, E, G=T_par1/T_par11, tỷ trọng I/O/t_tree, phần tuần tự f và mô hình Amdahl. Tất cả khớp trong nửa đơn vị thập phân cuối TV2 công bố. [Biên bản đối chiếu](evidence/analysis_audit.json), [CSV dẫn xuất](evidence/pilot_scaling_audit.csv), [tài liệu TV2 lưu theo commit](evidence/upstream/04a_t2_12_speedup.md).

Đã bổ sung bảng G(11), I/O và giới hạn mô hình vào [bản thảo Huffman](../../../../../bai2-huffman/deliverables/report/04_results.md). Dữ liệu vẫn là pilot ứng viên; không có benchmark mới hoặc số liệu v1.0. Không dùng mô hình Amdahl như phép đo phần cứng hoặc suy ra điểm bão hòa từ chỉ hai mốc par1/par11.

## Tái lập

Từ gốc kho đã fetch các ref trên, dùng image ngày1:

```bash
bash scripts/tv3/docker.sh build
# Chọn tên mới cho mỗi lần tái hiện, không ghi đè bằng chứng đã công bố.
docker run --rm --init -v "$PWD:/work" -w /work ttss-tv3:debian12 python3 scripts/tv3/day3_followup.py --attempt replay_01
```

Trên Mac nếu docker không có trong PATH, dùng `/Applications/Docker.app/Contents/Resources/bin/docker`. Script giữ cùng khóa measurement.lock. Lệnh tái hiện trả thành công khi đã xác nhận đúng các FAIL ứng viên được mô tả và kiểm bảng phân tích; CLI nguồn bên trong vẫn exit1, được ghi nguyên trạng. Nếu quan sát khác dự kiến, script dừng để xem xét, không tự sửa số liệu. Các fixture nhỏ nằm trong build bị Git bỏ qua; evidence có SHA256SUMS riêng.

## Công việc còn chờ

Sửa hai lỗi seq Q13; TV1 review baseline/SHA, TV2 kiểm lại và phát hành v1.0 cùng log/H09 cuối. Sau đó TV3 tiếp tục T3-10 đủ720 mẫu, T3-11 đủ320 mẫu trên v1.0, hình/phân tích chính thức T3-13. Mục tiêu ngày3 chưa hoàn thành; không tự merge/tag/nghiệm thu.
