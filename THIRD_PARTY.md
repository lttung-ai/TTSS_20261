# THIRD_PARTY — Thư viện, công cụ, dữ liệu và mã nguồn bên ngoài

> Ghi **nguồn, phiên bản, giấy phép, mục đích** của mọi thứ không do nhóm viết. Nếu AI gợi ý một thuật toán hoặc đoạn mã
> có nguồn tham khảo, kiểm tra nguồn và điều kiện sử dụng rồi ghi vào đây. Phiên bản phải điền theo máy thật của nhóm.

| Thành phần | Dùng để | Phiên bản | Giấy phép | Nguồn |
|---|---|---|---|---|
| Trình biên dịch C++ + runtime OpenMP (g++/libgomp hoặc clang/libomp) | build, song song OpenMP | [điền] | [điền theo compiler thực tế] | [điền] |
| CMake | build | [điền] | BSD-3-Clause | https://cmake.org |
| NumPy | scripts/gen_data.py | [điền] | BSD-3-Clause | https://numpy.org |
| pandas | scripts/plot.py | [điền] | BSD-3-Clause | https://pandas.pydata.org |
| Matplotlib | scripts/plot.py | [điền] | Matplotlib License | https://matplotlib.org |
| GitHub CLI (`gh`) | scripts/setup_github.py (tùy chọn) | [điền] | MIT | https://cli.github.com |
| [Bộ dữ liệu công khai, nếu dùng] | dữ liệu benchmark | [điền] | [điền] | [URL] |
| [Mã/thuật toán tham khảo, nếu có] | [điền] | [điền] | [điền] | [URL] |

Ghi chú: nhóm tự kiểm tra lại giấy phép trên trang chính thức trước khi nộp.

## Hồ sơ TV3 ngày 1 — môi trường kiểm chứng cục bộ

Các giá trị dưới đây thuộc Docker/Linux đã chạy ngày 1, chưa được nhóm xác nhận làm máy benchmark chính thức. Bảng khung phía trên vẫn dành cho cấu hình nghiệm thu cuối.

| Thành phần | Phiên bản / quyền sử dụng | Nguồn |
|---|---|---|
| Debian container | Debian 12 slim; base digest được khóa trong Dockerfile. Các gói giữ giấy phép riêng; danh mục gói trong môi trường thực | https://www.debian.org/legal/licenses/ |
| GCC / libgomp | GCC 12.2.0; `libgomp1` 12.2.0-14+deb12u1; GCC GPLv3, runtime kèm GCC Runtime Library Exception | https://gcc.gnu.org/onlinedocs/libgomp/Copying.html |
| CMake | 3.25.1; BSD-3-Clause | https://cmake.org/licensing/ |
| NumPy | 1.24.2; BSD-3-Clause | https://numpy.org/doc/1.24/license.html |
| pandas | 1.5.3; BSD-3-Clause | https://pandas.pydata.org/pandas-docs/version/1.5.3/getting_started/overview.html#license |
| Matplotlib | 3.6.3; Matplotlib License | https://matplotlib.org/3.6.3/users/project/license.html |
| Alice's Adventures in Wonderland | Lewis Carroll; Project Gutenberg eBook 11; catalog ghi Public domain in the USA. Giữ nguyên header/footer và điều khoản của bản tải | https://www.gutenberg.org/ebooks/11 |

Book không được commit vào kho. URL tải trực tiếp, URL sau redirect, thời điểm tải, kích thước và SHA-256 ở [manifest nguồn](docs/tv3/day1/evidence/public_source.json). Không nhân bản sách thành dữ liệu giả để gọi là bộ dữ liệu thực lớn.

Clang 16/LLVM OpenMP được cài trong image để chuẩn bị công cụ cho bước sau; chưa dùng để tuyên bố đã chạy sanitizer trong ngày 1. Giấy phép LLVM Apache-2.0 WITH LLVM-exception: https://llvm.org/LICENSE.txt.
