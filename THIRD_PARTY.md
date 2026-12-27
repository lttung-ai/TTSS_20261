# THIRD_PARTY — Thư viện, công cụ, dữ liệu và mã nguồn bên ngoài

> Ghi **nguồn, phiên bản, giấy phép, mục đích** của mọi thứ không do nhóm viết. Nếu AI gợi ý một thuật toán hoặc đoạn mã
> có nguồn tham khảo, kiểm tra nguồn và điều kiện sử dụng rồi ghi vào đây. Phiên bản phải điền theo máy thật của nhóm.

| Thành phần | Dùng để | Phiên bản | Giấy phép | Nguồn |
|---|---|---|---|---|
| Trình biên dịch C++ + runtime OpenMP (g++/libgomp hoặc clang/libomp) | build, song song OpenMP | GCC 12.2.0/libgomp (Debian 12, Docker trên Mac M3 Pro, máy cố định); g++ 13.3.0 và libgomp (Ubuntu 24.04, máy ảo đo bổ sung của TV1); GCC 14.2 (MinGW, Windows) và Clang 16.0.6 / 19.1.7 với LLVM OpenMP ở máy kiểm thử của TV2 | GPL-3.0-or-later kèm GCC Runtime Library Exception (g++/libgomp); Apache-2.0 với LLVM Exception (Clang/LLVM OpenMP) | https://gcc.gnu.org · https://llvm.org |
| CMake | build | 3.25.1 (Debian 12, máy cố định và máy sanitizer); 3.28.3 (máy ảo của TV1) | BSD-3-Clause | https://cmake.org |
| NumPy | scripts/gen_data.py | 1.24.2 (máy cố định); 2.5.3 (máy ảo của TV1) | BSD-3-Clause | https://numpy.org |
| pandas | scripts/plot.py | 1.5.3 (máy cố định); 3.0.5 (máy ảo của TV1) | BSD-3-Clause | https://pandas.pydata.org |
| Matplotlib | scripts/plot.py | 3.6.3 (máy cố định); 3.11.2 (máy ảo của TV1) | Matplotlib License | https://matplotlib.org |
| GitHub CLI (`gh`) | scripts/setup_github.py (tùy chọn) | 2.89.0 | MIT | https://cli.github.com |
| Alice's Adventures in Wonderland | Dữ liệu công khai để kiểm round-trip Huffman | Lewis Carroll, Project Gutenberg eBook 11, UTF-8; [manifest nguồn](docs/tv3/day1/evidence/public_source.json) | Public domain tại Hoa Kỳ theo catalog Project Gutenberg, giữ header/footer và điều khoản trong bản tải | https://www.gutenberg.org/ebooks/11 |
| splitmix64 (hàm băm 64-bit) | bộ sinh vector tất định của bài 1 (`random_generator.cpp`) | hằng số và các phép dịch theo bản tham khảo của S. Vigna | Public domain (CC0); nhóm viết lại hàm, không chép nguyên tệp | https://prng.di.unimi.it/splitmix64.c |
| Giới hạn độ dài mã bằng cách thu nhỏ tần suất `f ← 1 + f/2` | `build_code_lengths` (bài 2) | chỉ dùng ý tưởng của bzip2, không chép mã | bzip2 license (kiểu BSD) | https://sourceware.org/bzip2/ |
| Mã Huffman chuẩn tắc, CRC-32 (đa thức IEEE 0xEDB88320) | định dạng file nén (bài 2) | thuật toán chuẩn, nhóm tự cài đặt | không áp dụng (thuật toán công khai) | D. A. Huffman, 1952; chuẩn IEEE 802.3 |

Ghi chú: phiên bản ghi theo các máy đã dùng để đo và kiểm thử; nhóm tự kiểm tra lại giấy phép trên trang chính thức trước khi nộp. Ba thành viên dùng máy khác nhau nên phiên bản công cụ có thể khác nhau giữa các máy (xem `docs/04_environment.md` và `docs/03_environment.md`).

Ma trận benchmark Huffman sử dụng dữ liệu tổng hợp có seed từ `scripts/gen_data.py`. Bản sách công khai dùng trong bộ kiểm đúng và được tải khi tái lập, không lưu trong Git.
