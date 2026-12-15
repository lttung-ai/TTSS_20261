# Rà soát công cụ đo — ngày 1

Phạm vi: đọc mã timer, hai script benchmark và hai script vẽ; kiểm thống kê bằng unit test và telemetry bằng lệnh Huffman tuần tự. Chưa chạy benchmark thử hay chính thức. CSV `timing_smoke.csv` chỉ kiểm hợp đồng bộ đo, không dùng suy ra speedup/efficiency.

## Các phần đã có

| Thành phần | Kết quả rà soát | Minh chứng |
|---|---|---|
| Đồng hồ | `steady_clock`, thời gian theo giây; tách I/O, histogram, dựng mã, encode/decode, total | `bai2-huffman/src/timer.hpp`, mã CLI của `v0.2` |
| Thống kê | Median, min–max, quartile kiểu inclusive, IQR, sample standard deviation | `tests/tv3/test_measurement_contract.py`, `evidence/measurement_contract.log` |
| Kiểm đúng | Bài 1 mặc định truyền `--verify`; Huffman so SHA-256 sau giải nén và dừng khi không khớp | Hai `scripts/run_bench.py` |
| Khóa phiên bản | `--require-tag` kiểm tag chính xác và cây Git sạch trước khi đo | Hai `scripts/run_bench.py` |
| Công thức | Bài 1 dùng median compute; Huffman dùng median total theo thao tác; ratio = nén/gốc; throughput dùng byte gốc | Hai `scripts/plot.py`, phần tổng hợp của runner |
| Telemetry tuần tự | Kiểm số dòng, mode/thread/op, byte thực tế, tính hữu hạn, thời gian không âm và tổng các pha | `evidence/bai2/timing_smoke.csv`, `evidence/verification.json` |

## Các điểm cần khóa trước ngày 2

1. **Ràng buộc ≥5 lần và ≥3 kích thước hiện chỉ là cảnh báo.** Dùng cấu hình đã chốt và kiểm số mẫu/cấu hình độc lập trước công bố. Không coi script thoát 0 là đủ nghiệm thu Q14. Nguồn: bài 1 dòng 113–117, bài 2 dòng 122–123.
2. **CSV thô chỉ được ghi cuối đợt.** Nếu lỗi giữa chừng, các lượt đã chạy trong bộ nhớ có thể mất. Ngày 2 chạy theo từng file/kích thước, giữ CSV/env riêng, hoặc bổ sung checkpoint có kiểm chứng trước phát hành. Nguồn: bài 1 dòng 140–168, bài 2 dòng 152–196.
3. **Huffman kiểm giải nén từ file nén của lượt compress cuối cùng.** Mỗi lượt giải nén được kiểm SHA-256, nhưng các file compress trước đã bị ghi đè. Khi kiểm thử tất định ngày 2 phải kiểm đầu ra từng lượt; không diễn giải cột `verified` trống ở compress là SHA-256 PASS.
4. **`median_compute` Huffman chỉ là encode hoặc decode.** Không phải tổng histogram + tree + encode. Dùng `median_total` cho speedup end-to-end và ghi đúng phạm vi pha.
5. **Giải mã seq và par có thể khác cách cài đặt.** Tại `v0.2`, seq dùng `CanonDecoder` đọc từng bit, par dùng bảng tra. TV1/TV2 cần chốt bản phát hành trước phép so sánh; ghi cả par 1 thread để tách ảnh hưởng cài đặt khỏi số luồng. Không gọi toàn bộ chênh lệch là lợi ích do song song hóa.
6. **Baseline biểu đồ phải duy nhất.** Script Huffman tra seq bằng `(file, op, chunk)` nhưng runner có thể tạo nhiều dòng seq theo schedule/boundary. Khảo sát mỗi schedule thành bộ riêng hoặc xử lý baseline trùng trước khi vẽ; không gộp mù các summary.
7. **Không suy ra phần cứng vật lý từ Docker.** Ghi 11 vCPU của VM, RAM cấp cho VM, kiến trúc aarch64 và compiler thực. Máy chính thức còn chờ nhóm xác nhận. Affinity của thread Python có thể bị OpenMP ghim sau import thư viện; runner khôi phục affinity ban đầu cho tiến trình con.
8. **Thông tin compiler tự thu thập chưa đủ.** Runner tìm `c++/g++/clang++` theo PATH, có thể khác compiler CMake dùng. Ngày 2 đối chiếu `CMAKE_CXX_COMPILER`, cờ Release và thư viện từ bản build thực. Đặc biệt không dùng bản sanitizer để đo.

## Phân biệt kiểm chứng và nghiệm thu

Các fixture số trong unit test chỉ tồn tại ở bộ nhớ hoặc thư mục tạm, không được đưa vào `results/`. Kết quả PASS của test thống kê không thay thế một benchmark thật với ≥5 lần. Chưa xác nhận sạch race/rò rỉ trong ngày 1; các kiểm này thuộc ngày 2 và trách nhiệm phối hợp TV2.

Người review TV1/TV2: **chưa xác nhận**. Các phát hiện được ghi để review, chưa tự đóng issue hay phát hành tag.
