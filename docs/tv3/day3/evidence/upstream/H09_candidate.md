# H09 — Ứng viên Huffman v1.0

Ngày 17/12/2026, TV2 chuẩn bị ứng viên `5ffc4fcadfbae572726493fce01d1e84f964bffe` để TV1 review. H09 đang chờ xác nhận SHA phát hành. Tag `v1.0` và xác nhận nhận bàn giao của TV3 được ghi sau khi chốt phiên bản. [T2-10](https://github.com/lttung-ai/TTSS_20261/issues/40) · [Review T1-10](https://github.com/lttung-ai/TTSS_20261/issues/23) · [Dòng H09 trong bảng theo dõi](../../Progress_Tracker_Huffman_Nhom_3TV_v3.xlsx)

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

## Chốt SHA và bàn giao

1. TV1 review bản song song theo T1-10 và xác nhận lựa chọn bảng tra, baseline tuần tự và commit phát hành.
2. TV2 kiểm lại Q01–Q13 và Q16–Q18, gồm Release, TSan + Archer và ASan + UBSan trên đúng SHA phát hành. Dùng checkout sạch để xác minh tag `v1.0` và ghi SHA cùng log cuối vào H09. Với bản sửa đúng/sai sau đóng băng, tăng tag `v1.0.x` và báo TV3 các cấu hình cần chạy lại. [Quy ước tag](../../CONTRIBUTING.md#3-tag-và-đóng-băng-mã)
3. TV3 xác nhận H09 trong 24 giờ sau khi nhận, ghi SHA vào [môi trường thực nghiệm](04_environment.md) và đối chiếu trường `git_commit`, `git_tag_exact` trong `env.json` trước khi đo với `--require-tag v1.0`. Q14–Q15 của kết quả chính thức thuộc lượt đo trên máy đã thống nhất. [T3-10](https://github.com/lttung-ai/TTSS_20261/issues/56)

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
