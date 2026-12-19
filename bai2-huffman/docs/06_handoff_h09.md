# H09 — Chuẩn bị bàn giao Huffman v1.0

**Trạng thái ngày 14/12/2026:** TV2 đã kiểm tra trước phát hành trên tag `v0.2`, commit `e4bd8d3437bd1f9122898cbf8e0dcd03bbc6dcad`. H09 đang chờ TV1 review và xác nhận commit phát hành. Chưa có tag `v1.0` hoặc xác nhận bàn giao cho TV3. [T2-10](https://github.com/lttung-ai/TTSS_20261/issues/40) · [Bản đã kiểm tra](https://github.com/lttung-ai/TTSS_20261/tree/v0.2/bai2-huffman) · [Dòng H09 trong bảng theo dõi](../../Progress_Tracker_Huffman_Nhom_3TV_v3.xlsx)

## Kết quả kiểm tra trước phát hành

Build Release từ checkout sạch của `v0.2` trên Windows với MinGW GCC 14.2, OpenMP 4.5 và `-Werror`. CTest đạt **4/4**, `scripts/run_tests.sh --big` đạt **203/203**. Các lượt dưới đây kiểm tra theo [ánh xạ Q01–Q18](../tests/README.md). [Trích kết quả chạy T2-10](../logs/t2_10_preflight.log)

| Mục | Kết quả trên `v0.2` |
|---|---|
| Q01–Q06 | SHA-256 sau giải nén khớp dữ liệu gốc ở các ca file rỗng, một byte, một ký hiệu, file nhỏ hơn chunk, chunk cuối ngắn và đủ 256 giá trị byte. |
| Q07, Q10 | 24 lượt so file nén tuần tự và song song khớp từng byte với 1, 2, 4, 8 luồng ở hai lịch. Ca nén lặp năm lần cho cùng file. |
| Q08, Q09 | CTest histogram và offset đều đạt. Q09 kiểm offset vượt 32 bit và phát hiện tràn 64 bit. Hai bài kiểm mã hóa và giải mã theo chunk cũng đạt. |
| Q11, Q12 | Đối chiếu log T2-08 trên cùng SHA. TSan + Archer và ASan + UBSan bật kiểm rò rỉ đều đạt 4/4 CTest và 201/201 lượt CLI, không có tệp chẩn đoán sanitizer. Đây là log đã có của `v0.2`. [TSan](../logs/tsan.log) · [ASan](../logs/asan.log) |
| Q13 | Bộ CLI đạt cả năm ca file hỏng ở chế độ tuần tự. Lượt bổ sung dùng năm dạng lỗi gồm sai magic, sai CRC header, cắt header, cắt payload và file rỗng. Cả 15 lượt ở `seq`, `par static` và `par dynamic` đều trả mã 1 và giữ nguyên file đầu ra đặt sẵn. |
| Q14 | Chạy thử script với 64 KiB, 256 KiB và 1 MiB, mỗi cấu hình 5 lượt. Có 90 dòng thô, 18 dòng tổng hợp và 45/45 lượt giải nén khớp SHA-256. Tính lại trung vị, min, max, IQR và độ lệch chuẩn từ CSV thô đều khớp. Benchmark chính thức thuộc T3-10. |
| Q15 | Kiểm `env.json` ghi đúng SHA, tag `v0.2`, cây Git sạch, hệ điều hành, compiler, CMake và biến OpenMP. Script trên Windows thiếu hai trường tự động `cpu_model` và `mem_total_kb`. TV3 ghi thông tin thực tế của máy đo chính thức trong [môi trường thực nghiệm](04_environment.md). |
| Q16 | File 600 MiB giải nén khớp cả `seq` và `par`. Lượt bổ sung ở `par dynamic`, 4 luồng, chunk 1 MiB có 600 chunk. Header ghi 5.033.164.800 bit hữu ích, offset cuối 5.024.776.192 bit, đều vượt `2^32`. SHA-256 của dữ liệu giải nén khớp file gốc. |
| Q17 | Dữ liệu Fibonacci giải nén đúng và header giữ mã dài tối đa 15 bit. |
| Q18 | Đạt với các mức chunk 1 KiB, 64 KiB và 1 MiB. File 5.000 byte với chunk 1 KiB có 5 chunk và vẫn giải nén đúng khi yêu cầu 8 luồng. |

Script benchmark với `--require-tag v1.0` từ chối `v0.2` trước khi ghi CSV hoặc JSON. Lượt Q14–Q15 dùng `--require-tag v0.2` để kiểm quy trình. [Script benchmark](../scripts/run_bench.py) · [T3-10](https://github.com/lttung-ai/TTSS_20261/issues/56)

## Chốt phiên bản và bàn giao

1. **TV1 review** bản song song theo T1-10 và xác nhận SHA phát hành. PR bảng tra T1-17 đang mở. Kết quả review đã xác nhận khả năng ghép bộ giải nén theo chunk của TV2, còn đường tuần tự của PR vẫn dùng `CanonDecoder`. TV1 cần chốt nội dung đưa vào commit phát hành để TV2 kiểm lại đúng mã sẽ bàn giao. [T1-10](https://github.com/lttung-ai/TTSS_20261/issues/23) · [PR #72](https://github.com/lttung-ai/TTSS_20261/pull/72) · [Kiểm tra tương thích của TV2](../tests/README.md#t1-17--review-tương-thích-pr-72)
2. **TV2 kiểm lại trên đúng SHA phát hành.** Build Release, chạy CTest và CLI có `--big` từ checkout sạch. Chạy TSan + Archer và ASan + UBSan theo hướng dẫn, lưu log cuối với SHA. H09 yêu cầu Q01–Q13 và Q16–Q18 đạt trên mã đóng băng. Kiểm Q14–Q15 về đầu ra và môi trường đo cùng TV3. [Tái lập sanitizer](../tests/README.md#t2-08--tái-lập-kiểm-thử-với-sanitizer)
3. **TV2 gắn tag `v1.0` sau khi TV1 duyệt và các kiểm tra đạt.** Xác minh tag giải tham chiếu tới SHA đã kiểm, chạy lại bộ kiểm tra từ checkout sạch của tag và ghi cả SHA, tag cùng đường dẫn tới log TSan/ASan cuối vào H09. Với bản sửa đúng/sai về sau, dùng tag `v1.0.x` và báo TV3 các cấu hình cần chạy lại. [Quy ước phát hành](../../CONTRIBUTING.md#3-tag-và-đóng-băng-mã)
4. **TV3 xác nhận H09 trong 24 giờ sau khi nhận.** Ghi SHA của `v1.0` vào `docs/04_environment.md`, đối chiếu `git_commit` và `git_tag_exact` trong `results/env.json`, rồi chạy benchmark chính thức với `--require-tag v1.0`. [T3-10](https://github.com/lttung-ai/TTSS_20261/issues/56)

## Chạy lại Release và CLI

Từ thư mục `bai2-huffman` trong checkout sạch của SHA cần kiểm, dùng Bash, CMake, C++17/OpenMP và các phụ thuộc Python của kho. `--big` tạo dữ liệu ngẫu nhiên 600 MiB. Chọn ổ có dung lượng trống để giữ đồng thời file gốc, file nén và file giải nén.

```bash
git rev-parse HEAD
git status --porcelain
export OMP_DYNAMIC=FALSE OMP_THREAD_LIMIT=16
cmake -S . -B build/release -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS=-Werror
cmake --build build/release --parallel 4
ctest --test-dir build/release --output-on-failure
bash scripts/run_tests.sh build/release --big
```

Để kiểm thêm offset thật của Q16, nén file sinh bằng `gen_data.py --type random --size 600MB` với `--mode par --threads 4 --schedule dynamic --chunk 1048576`. Đọc `payload_bits` tại byte 28 và offset cuối tại `293 + 8 × (num_chunks - 1)` dưới dạng `uint64` little-endian. Kiểm cả hai vượt `2^32`, rồi so SHA-256 sau giải nén. [Bố cục HUFP](02_format_spec.md)
