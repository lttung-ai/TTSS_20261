# Bài 1 — Kiểm thử

Chạy: `scripts/run_tests.sh build` (sau khi build, xem `../README.md`). Log: `tests/logs/` (không commit; chép log đạt vào `results/` khi dùng làm minh chứng).

## Test đơn vị (`tests/test_dotprod.cpp`)
Mỗi biến thể × số thread {1, 2, 4, 8} chạy các nhóm kiểm sau:

| Mã | Nội dung | Tiêu chí |
|---|---|---|
| D01 | n = 0 (trả 0), n = 1 | Chính xác |
| D02 | n = 2…40 (nhỏ hơn bề rộng SIMD/số thread) | Trong dung sai |
| D03 | Số nguyên, n = 1 000 003 (không chia hết block/thread) | **Khớp chính xác** |
| D04 | Toàn 0; toàn 1 | Chính xác |
| D05 | Ngẫu nhiên [0, 100], n lẻ | Trong dung sai |
| D06 | Dấu xen kẽ (triệt tiêu); dải động 10⁻⁸…10⁸ | Trong dung sai |
| D07 | Con trỏ không căn hàng (lệch 1 và 3 phần tử) | Trong dung sai |
| D08 | Số thread (16) lớn hơn n (3) | Trong dung sai |
| D09 | Lặp 5 lần cùng cấu hình | Trong dung sai; `INFO` cho biết kết quả có giống từng bit không |
| D10 | n = 2²² | Trong dung sai |

Biến thể chưa cài đặt chỉ ghi 1 dòng `FAIL … CHƯA CÀI ĐẶT`. Thêm biến thể mới (ví dụ `comp`) bằng cách thêm vào `make_variants()`.

## Đối chiếu CLI với đáp án độc lập
`run_tests.sh` chạy `dotprod` trên `data/sample/*.txt` và so với `expected.json` (tổng chính xác bằng `math.fsum`), cho từng biến thể × thread.

## Race condition / bộ nhớ (do TV2/TV3 làm, lưu log làm minh chứng)
```bash
cmake -S . -B build-tsan -DCMAKE_BUILD_TYPE=RelWithDebInfo -DSANITIZE=thread  && cmake --build build-tsan -j && scripts/run_tests.sh build-tsan
cmake -S . -B build-asan -DCMAKE_BUILD_TYPE=RelWithDebInfo -DSANITIZE=address && cmake --build build-asan -j && scripts/run_tests.sh build-asan
```
Lưu ý: ThreadSanitizer với OpenMP có thể báo dương tính giả nếu runtime OpenMP không được instrument; kiểm tra thông báo trước khi kết luận (ghi lại cách xử lý).

## Chưa được bao phủ (nhóm tự bổ sung nếu cần)
- Kiểm tra rò rỉ bộ nhớ ở mức Valgrind; kiểm tra với `-ffast-math`.
- Dữ liệu chứa NaN/Inf (nếu nhóm quy định cách xử lý).
