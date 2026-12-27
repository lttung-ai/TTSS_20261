# Kiểm lại tag Huffman v1.0 trên máy TV3

Ngày 19/12/2026, TV1 gắn `v1.0` tại `9c67da455f6444b19fccb49beb664cb3b803e25d`. Tag gồm bản sửa hai lỗi Q13 và H09 xác nhận baseline tuần tự dùng `CanonDecoder`. TV1 yêu cầu TV2 chạy lại sanitizer trên đúng tag và báo TV3 sau khi cập nhật H09. [Tag](https://github.com/lttung-ai/TTSS_20261/tree/v1.0/bai2-huffman) · [H09](https://github.com/lttung-ai/TTSS_20261/blob/v1.0/bai2-huffman/docs/06_handoff_h09.md) · [Yêu cầu bàn giao](https://github.com/lttung-ai/TTSS_20261/pull/104#issuecomment-7866147724)

TV3 clone sạch và build riêng trên Mac M3 Pro/Docker Debian 12 aarch64. Release dùng GCC. Hai build sanitizer dùng Clang 16 và libomp. Archer xác nhận nạp công cụ OpenMP trong CTest. Các lần chạy đều kết thúc với mã 0. TSan đặt `ignore_noninstrumented_modules=1`, theo cấu hình đã dùng ngày 2.

| Lượt kiểm trên `9c67da4` | Kết quả | Minh chứng |
|---|---|---|
| Release, CTest và CLI `--big` | 4/4 CTest, 219/219 CLI, gồm round-trip 600 MiB ở seq và par | [CTest](evidence/release/ctest.log), [CLI](evidence/release/cli.log) |
| Hai lỗi Q13 xác nhận độc lập | 6/6 ca file hỏng trả mã 1 và giữ nguyên đầu ra, 6/6 ca đối chứng hợp lệ giải nén đúng | [Biện chứng Q13](evidence/release/q13.json) |
| ASan + UBSan | 4/4 CTest, 217/217 CLI, bật kiểm rò rỉ | [CTest](evidence/asan/ctest.log), [CLI](evidence/asan/cli.log) |
| TSan + Archer | 4/4 CTest, 217/217 CLI | [CTest](evidence/tsan/ctest.log), [CLI](evidence/tsan/cli.log) |
| Bộ dữ liệu benchmark | 12/12 tệp đúng kích thước và SHA-256 theo manifest ngày 1 | [Manifest kiểm tra](evidence/verification.json) |

Đây là kiểm tra trước phép đo do TV3 thực hiện. Benchmark, khảo sát tham số và biểu đồ chính thức đang chờ TV2 xác nhận H09 và bàn giao log trên tag. Khi đó chạy lại kiểm đúng trước benchmark, đo 720 lượt chính thức, 320 lượt khảo sát, rồi cập nhật báo cáo và slide. [Quy trình tiếp tục](../../README.md#tiếp-tục-khi-có-bản-đóng-băng)
