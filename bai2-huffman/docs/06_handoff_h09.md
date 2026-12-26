# H09 — Bàn giao Huffman v1.0

TV1 đã chốt tag `v1.0` tại `9c67da455f6444b19fccb49beb664cb3b803e25d` sau khi gộp PR #104. TV2 đã chạy lại Release, TSan + Archer và ASan + UBSan trên mã lấy từ đúng tag. TV3 đã nhận H09, xác minh ba log và công bố benchmark chính thức trên cùng SHA. Nhật ký của ứng viên ngày 17/12/2026 được giữ ở các mục lịch sử để đối chiếu. [Tag v1.0](https://github.com/lttung-ai/TTSS_20261/tree/v1.0) · [PR chốt tag #104](https://github.com/lttung-ai/TTSS_20261/pull/104) · [Xác nhận của TV3 ở PR #76](https://github.com/lttung-ai/TTSS_20261/pull/76)

## Thành phần của ứng viên

- Nền tích hợp là `main` tại `6b4ea4d4c372ab184b36609ff0ac225c238e629b`, đã chứa bảng tra canonical của TV1. Đường giải nén song song dựng bảng tra từ mã chuẩn tắc và giữ giới hạn bit riêng của mỗi chunk. Đường giải nén tuần tự của `main` dùng `CanonDecoder`. TV1 cần xác nhận hai đường giải mã dùng cho bản phát hành, để TV3 diễn giải speedup theo đúng cấu hình baseline. [PR #72](https://github.com/lttung-ai/TTSS_20261/pull/72) · [Bộ điều phối song song](../src/par/par_codec.cpp) · [Mã tuần tự](../src/seq/seq_codec.cpp)
- Phần song song tích hợp từ `v0.2` và tối ưu bộ đệm bit của T2-16 tại `fe6d808e7f46e97a808bec204ee8e8a20bba3244`. [Bản v0.2](https://github.com/lttung-ai/TTSS_20261/tree/v0.2/bai2-huffman) · [Báo cáo T2-16](https://github.com/lttung-ai/TTSS_20261/blob/beada83c5afb68f4bce0fc3b71b5f68dc3fab63c/bai2-huffman/docs/07_t2_16_decode_optimization.md)
- CTest chạy cả bài kiểm format, mã chuẩn tắc và bảng tra của TV1, cùng bốn bài kiểm song song. Q13 kiểm năm kiểu file hỏng ở ba chế độ `seq`, `par static` và `par dynamic`. Mỗi lượt phải trả mã lỗi CLI `1` và giữ nguyên tệp đầu ra đã có. [Ánh xạ Q01–Q18](../tests/README.md)

## Kiểm tra trên SHA ứng viên

| Phạm vi | Kết quả |
|---|---|
| Release trên Windows, MinGW GCC 14.2, OpenMP 4.5, `-Werror` | 7/7 CTest. Bộ CLI với `--big` đạt 213/213 và lượt `--seq-only` đạt 37/37. Q13 đạt 15/15 lượt, kiểm cả mã thoát lẫn nội dung đầu ra. |
| TSan + Archer và ASan + UBSan trên Debian 12, Clang 16, LLVM OpenMP | Mỗi bản đạt 7/7 CTest và 211/211 ca CLI, gồm 15/15 lượt Q13. Đã xác nhận Archer được nạp và ASan bật phát hiện rò rỉ. Cả hai lượt có 0 chẩn đoán runtime. [Log TSan](../logs/t2_10_candidate_tsan.log) · [Log ASan](../logs/t2_10_candidate_asan.log) |
| Q16, 600 MiB | Round-trip đạt ở `seq` và `par`. Lượt đối chiếu `par dynamic`, 8 luồng, chunk 1 MiB có 600 chunk và offset cuối 5.024.776.192 bit, vượt `2^32`. SHA-256 file gốc, file nén và file giải nén khớp minh chứng `v0.2` của TV3. [Minh chứng của TV3](https://github.com/lttung-ai/TTSS_20261/blob/4d8f68fbc1e9f4b5b6a81a5e31c1d3f009d53cfb/docs/tv3/day2/evidence/verification.json) |
| Q14–Q15, chạy thử công cụ | Ba kích thước, năm lần mỗi cấu hình, 90 dòng thô và 18 nhóm thống kê đối chiếu được. Cả 45 lượt giải nén khớp SHA-256. `env.json` ghi đúng SHA ứng viên và checkout sạch. `--require-tag v1.0` từ chối ứng viên trước khi ghi CSV/JSON. |

[Log Release, Q16 và kiểm đường chạy benchmark](../logs/t2_10_candidate_release.log) · [Kiểm tra trước đây trên v0.2](https://github.com/lttung-ai/TTSS_20261/blob/9f2cfc50c947f05cdad22a3c5c102c8d3f438d64/bai2-huffman/docs/06_handoff_h09.md)

## Kiểm tra của TV1 trên main (19/12/2026)

Các PR #83–#99 và #75, #81, #102, #103 đã vào `main`. Trong lúc đó, một lần revert T2-07 (#100) làm `main` mất mã `compress_par`; #102 revert lại và khôi phục mã. Sau đó `scripts/run_tests.sh` phát hiện hai ca Q13 mà bộ giải nén tuần tự chấp nhận sai (bit đệm cuối chunk khác 0, file rỗng còn payload); #103 đã sửa.

| Phạm vi | Kết quả |
|---|---|
| Release, Linux, GCC 13.3, OpenMP, 2 core, `main` tại `143513f` | 4/4 CTest (Q08, Q09, T2_05, T2_06); `run_tests.sh --big` đạt 219/219, gồm Q01–Q18, 15/15 lượt Q13 và Q16 (600 MiB, `seq` và `par`). |
| ASan + UBSan (GCC), cùng SHA | 4/4 CTest; `run_tests.sh` 217/217; 0 lỗi bộ nhớ. |
| Fuzz file nén hỏng (2.700 lượt: lật bit, cắt cụt, nối đuôi, chunk 64/1000/4096), ASan + UBSan | Không có lỗi bộ nhớ hay lỗi runtime. Một số lật bit trong payload vẫn giải ra dữ liệu khác vì định dạng chỉ có CRC cho header, không có CRC cho payload. |
| Bài 1, cùng `main` | `run_tests.sh` 1241/1241; 64/64 ca mẫu so với `math.fsum`. |
| TSan + Archer | **Chưa chạy trên SHA này.** GCC/libgomp báo race giả vì không theo dõi barrier của vùng song song, nên bước này cần Clang + libomp như log của TV2. |

Mã nguồn `src/` của `main` giống nhánh T2-16 của TV2, ngoại trừ bảng tra của TV1 (T1-17) và bản sửa #103. Các giá trị trong bảng "Kiểm tra trên SHA ứng viên" bên trên là của SHA `5ffc4fc`, không phải SHA phát hành.

## Kiểm chứng của TV2 trên tag v1.0 (20/12/2026)

TV2 đối chiếu commit của tag trên GitHub với bản checkout sạch. Các bản dựng lấy cùng một gói mã từ `git archive v1.0 bai2-huffman`. Máy ảo Debian đối chiếu SHA-256 của gói trước khi giải nén và build.

| Lượt chạy | Môi trường | Kết quả |
|---|---|---|
| Release | Windows, MinGW GCC 14.2, OpenMP 4.5, `-Werror` | 4/4 CTest, 219/219 CLI với `--big`, 21/21 lượt Q13, cả hai lượt Q16 600 MiB. [Log Release](../logs/t2_10_v1_0_release.log) |
| TSan + Archer | Debian 12, Clang 16, LLVM OpenMP, `-Werror` | 4/4 CTest, 217/217 CLI, 21/21 lượt Q13. Log xác nhận Archer nhận ứng dụng OpenMP, CTest và CLI trả mã 0, không ghi nhận chẩn đoán runtime. [Log TSan](../logs/t2_10_v1_0_tsan.log) |
| ASan + UBSan | Debian 12, Clang 16, LLVM OpenMP, `-Werror` | 4/4 CTest, 217/217 CLI, 21/21 lượt Q13. Có bật kiểm rò rỉ; CTest và CLI trả mã 0, không ghi nhận chẩn đoán runtime. [Log ASan](../logs/t2_10_v1_0_asan.log) |

Bảy dạng file sai định dạng của Q13 đều trả mã CLI `1` và giữ nguyên đầu ra cũ ở `seq`, `par static` và `par dynamic`. Hai ca hồi quy bit đệm khác 0 và file rỗng còn payload đều đạt. Q16 Release kiểm round-trip SHA-256 trên file 600 MiB ở cả `seq` và `par`. [Bản sửa Q13](https://github.com/lttung-ai/TTSS_20261/pull/103)

## Chốt SHA và bàn giao

1. Tag `v1.0` trỏ tới `9c67da455f6444b19fccb49beb664cb3b803e25d`. TV1 xác nhận bảng tra `DecodeTable` cho đường song song và baseline `CanonDecoder` cho đường tuần tự trong H09 đã gộp vào tag. [PR #104](https://github.com/lttung-ai/TTSS_20261/pull/104)
2. TV2 bàn giao ba log trên cùng SHA. [Hồ sơ máy đọc được cho T3-10](../../docs/tv3/day3/evidence/release_acceptance.json) ghi SHA phát hành, PR duyệt và SHA-256 của từng log để công cụ ngày 3 xác minh. Git giữ UTF-8 với cuối dòng LF cho ba log để mã băm khớp cả sau khi checkout trên Windows.
3. TV3 đã nhận H09 từ PR #105 và xác minh nội dung cùng SHA-256 của ba log. Bộ benchmark T3-10 đã đo trên checkout sạch với `--require-tag v1.0`. Hồ sơ ghi trạng thái `PASS` cho 12 tệp và PR #76 công bố 720 lượt đo. [Hồ sơ TV3 xác minh](https://github.com/lttung-ai/TTSS_20261/blob/adbc790f9800f7b029dc30256c244125af00e428/docs/tv3/day3/evidence/release_acceptance.json) · [Minh chứng T3-10](https://github.com/lttung-ai/TTSS_20261/blob/adbc790f9800f7b029dc30256c244125af00e428/docs/tv3/day3/evidence/official.json) · [PR #76](https://github.com/lttung-ai/TTSS_20261/pull/76)

PR #105 ghi kết quả kiểm thử và bàn giao của TV2 để TV1 duyệt trước khi đóng T2-10. [PR #105](https://github.com/lttung-ai/TTSS_20261/pull/105) · [Issue #40](https://github.com/lttung-ai/TTSS_20261/issues/40)

## Chạy lại kiểm thử

Từ thư mục `bai2-huffman` của checkout sạch tại SHA cần kiểm, build Release và chạy cả CTest lẫn CLI. `--big` sinh file ngẫu nhiên 600 MiB và cần chỗ trống cho dữ liệu gốc, file nén, file giải nén.

```bash
git rev-parse HEAD
git status --porcelain
export OMP_DYNAMIC=FALSE OMP_THREAD_LIMIT=16 OPENBLAS_NUM_THREADS=1
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS=-Werror
cmake --build build --parallel 4
ctest --test-dir build --output-on-failure
bash scripts/run_tests.sh build --big
```

Với sanitizer, dùng các build riêng `-DSANITIZE=thread` và `-DSANITIZE=address` cùng Clang/LLVM OpenMP. Lưu đầu ra CTest, log CLI thô và kiểm tra tệp chẩn đoán runtime. TSan xác nhận Archer đã nạp. Lượt CLI sanitizer chạy ma trận thường, còn Q16 chạy trong Release. [Cấu hình CMake](../CMakeLists.txt) · [Cách chạy cũ tại T2-08](https://github.com/lttung-ai/TTSS_20261/blob/9d9f8ae170eabe9710d7310065d1b74bfa168d6b/bai2-huffman/tests/README.md)
