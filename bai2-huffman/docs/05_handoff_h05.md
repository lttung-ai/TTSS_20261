# H05 — Bàn giao Huffman song song cho TV3

TV2 bàn giao tag `v0.2` cho TV3 chạy benchmark thử T3-09. Commit của tag là `e4bd8d3437bd1f9122898cbf8e0dcd03bbc6dcad`. TV3 phụ trách review T2-09 và xác nhận nhận bàn giao theo dòng H05 của sheet `Ban_giao`. [Bảng theo dõi của nhóm](../../Progress_Tracker_Huffman_Nhom_3TV_v3.xlsx) · [Issue T2-09](https://github.com/lttung-ai/TTSS_20261/issues/39) · [Issue T3-09](https://github.com/lttung-ai/TTSS_20261/issues/55)

## Điều kiện Q01–Q12

| Mục | Kết quả trên commit của tag |
|---|---|
| Q01–Q06 | Đạt round-trip theo SHA-256 ở cả hai chế độ, gồm file rỗng, file một byte, dữ liệu một ký hiệu, chunk cuối ngắn và đủ 256 giá trị byte. |
| Q07 | 24 lượt đối chiếu file nén khớp từng byte với bản tuần tự ở 1, 2, 4, 8 luồng với `static` và `dynamic`. |
| Q08 | CTest `Q08_histogram` đạt. Histogram atomic và histogram cục bộ khớp bản tuần tự. |
| Q09 | CTest `Q09_offsets` đạt. Ví dụ `pad` gồm 7 bit hữu ích với offset `0, 8, 16` và payload `80 60 00`. |
| Q10 | Ca chạy lặp trong bộ CLI đạt. Thêm 40 lượt nén cho kết quả giống từng byte ở cả hai lịch và bốn mức luồng. |
| Q11 | TSan + Archer đạt 4/4 bài CTest và 201/201 ca CLI. Không có báo cáo tranh chấp dữ liệu trong ca đã chạy. |
| Q12 | ASan + UBSan đạt 4/4 bài CTest và 201/201 ca CLI với kiểm tra rò rỉ bật. Không có chẩn đoán sanitizer trong ca đã chạy. |

Bản Release chạy lại trên bản clone sạch đạt 4/4 bài CTest và 201/201 ca CLI. Log sanitizer chỉ rõ commit đã kiểm. [Log Release và đối chiếu bổ sung](../logs/v0.2_release.log) · [Log TSan](../logs/tsan.log) · [Log ASan](../logs/asan.log)

## Chạy benchmark thử

Từ thư mục gốc của một bản clone sạch, tải tag và build Release trên máy của TV3. Ví dụ dưới đây dùng hai file sinh lại được và năm lượt mỗi cấu hình.

```bash
git fetch origin tag v0.2
git switch --detach v0.2
git rev-parse HEAD
git status --porcelain
cd bai2-huffman

cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j
python3 scripts/gen_data.py --type text --size 1MB --out data/generated/text_1MB.bin
python3 scripts/gen_data.py --type random --size 16MB --out data/generated/random_16MB.bin
python3 -X utf8 scripts/run_bench.py --bin build/huffman \
  --files data/generated/text_1MB.bin data/generated/random_16MB.bin \
  --modes seq,par --threads 1,2,4,8 --chunks 1048576 --schedules static \
  --boundaries pad --reps 5 --require-tag v0.2 \
  --out build/pilot/pilot.csv --summary build/pilot/pilot_summary.csv --env build/pilot/pilot_env.json
```

Trước khi đo, `git rev-parse HEAD` phải khớp SHA ở đầu tài liệu và `git status --porcelain` phải trả về rỗng. Sau khi đo, đối chiếu `git_tag_exact`, `git_commit` trong `pilot_env.json` và cột `verified` ở các dòng giải nén. Lấy `pilot.csv` làm đầu ra `results/pilot.csv` trên nhánh kết quả của TV3. Giữ file môi trường cùng bộ số liệu để TV2 đối chiếu khi tối ưu ở T2-16.

Lệnh benchmark đã được kiểm tra trên checkout sạch của tag với file 64 KiB. Script xuất 50 dòng thô, 10 dòng tổng hợp và xác minh khớp SHA-256 ở cả 25 lượt giải nén. Trên Windows, truyền đường dẫn `build/huffman.exe` cho `--bin`. Tùy chọn `-X utf8` giúp in thông báo tiếng Việt qua các console dùng bảng mã cũ.
