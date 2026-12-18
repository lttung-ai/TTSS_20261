# Đồ án nhóm — Lập trình tính toán song song (2026-1)

Kho này gồm **hai phần**, mỗi phần tự đủ (mã tuần tự và song song, test, script chạy thí nghiệm, dữ liệu mẫu,
kết quả, tài liệu, báo cáo, slide) và có `README.md` riêng:

| Phần | Thư mục | Nội dung | Công nghệ |
|---|---|---|---|
| **Bài 1** (A1, bài chung) | [`bai1-dot-product/`](bai1-dot-product/) | Tích vô hướng của 2 vector | C++17 + OpenMP |
| **Bài 2** (A2, đề riêng) | [`bai2-huffman/`](bai2-huffman/) | Chủ đề 11: nén dữ liệu bằng mã Huffman | C++17 + OpenMP |

> Trạng thái: **khung ban đầu**. Hàm lõi còn là `TODO` (bài 1: nhóm đưa mã đã có vào; bài 2: nhóm tự cài đặt).
> Mọi số liệu, biểu đồ, log trong `results/` phải do nhóm **tự chạy thật** bằng script trong kho.

## Nhóm
| Vai trò | Thành viên | MSSV | Phụ trách chính |
|---|---|---|---|
| TV1 (trưởng nhóm) | Lê Thanh Tùng | 20227162 | Lõi thuật toán, bản tuần tự, kho Git, báo cáo |
| TV2 | Dương Thế Tùng | 20227034 | Song song hóa OpenMP |
| TV3 | Trần Thanh Tùng | 20227165 | Kiểm thử, benchmark, biểu đồ, README, AI_USAGE |

Chi tiết: [CONTRIBUTIONS.md](CONTRIBUTIONS.md) · Khai báo dùng AI: [AI_USAGE.md](AI_USAGE.md) ·
Nguồn/giấy phép ngoài: [THIRD_PARTY.md](THIRD_PARTY.md) · Quy ước làm việc: [CONTRIBUTING.md](CONTRIBUTING.md)

## TV3 — hồ sơ ngày 1

[Hướng dẫn, dữ liệu và minh chứng ngày 1](docs/tv3/day1/README.md) có lệnh Docker tái lập riêng.
Các kiểm chứng dùng đúng tag `bai1-v1.0` và `v0.2`, không dùng phần thân hàm khung trên `main`.
Phạm vi ngày 1 gồm chuẩn bị dữ liệu, kiểm thử bài 1 và Huffman **tuần tự**, rà soát bộ đo.
Benchmark, Huffman song song, sanitizer và Q16 để lại ngày 2; Huffman chính thức chờ `v1.0`.

[Hồ sơ ngày 2](docs/tv3/day2/README.md) tiếp nối kiểm thử song song/Q16/sanitizer,
benchmark thử Huffman và benchmark bài 1 trên tag đóng băng. Chạy bằng
`bash scripts/tv3/docker.sh day2 all`; kết quả và điều kiện nhận `v1.0` được ghi riêng theo ngày.

[Hồ sơ ngày 3](docs/tv3/day3/README.md) cập nhật theo GitHub/ứng viên mới,
kiểm thử và chạy thử khảo sát tham số; kèm bản thảo thực nghiệm hai bài.
Benchmark chính thức Huffman và hình cuối còn chờ tag/review/bàn giao `v1.0`.

[Hồ sơ chuẩn bị ngày 4](docs/tv3/day4/README.md) có lệnh tái lập cả hai bài từ checkout sạch, bản thảo slide và tài liệu tổng duyệt.

## Bắt đầu nhanh
```bash
git clone <url> && cd <tên-kho>
pip install -r requirements.txt            

# Bài 1
cd bai1-dot-product
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j
python3 scripts/gen_vectors.py && scripts/run_tests.sh build

# Bài 2
cd ../bai2-huffman
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j
python3 scripts/gen_data.py --samples && scripts/run_tests.sh build
```
(Khung chưa cài đặt hàm lõi nên test sẽ báo FAIL cho đến khi nhóm hoàn thành — đó là hành vi mong đợi.)

## Cấu trúc kho
```
README.md  AI_USAGE.md  CONTRIBUTIONS.md  THIRD_PARTY.md  CONTRIBUTING.md  LICENSE  requirements.txt
.github/                    mẫu pull request và issue
scripts/setup_github.py     tạo label, milestone, issue từ scripts/issues.csv (chạy 1 lần, bởi TV1)
bai1-dot-product/           src/ tests/ scripts/ data/sample/ results/ docs/ deliverables/ README.md CMakeLists.txt
bai2-huffman/               src/ tests/ scripts/ data/sample/ results/ docs/ deliverables/ README.md CMakeLists.txt
docs/                       (dự phòng cho tài liệu dùng chung)
```

## Quy tắc quan trọng (theo đề)
- Mỗi thành viên commit bằng **tài khoản riêng**, commit có ý nghĩa và rải đều theo tuần; kho tạo trong 2 tuần đầu.
- Benchmark chính thức chỉ chạy trên **mã đã đóng băng** (tag `bai1-v1.0` cho bài 1, `v1.0` cho bài 2), một máy cố định, ≥ 3 kích thước dữ liệu (có một cỡ đủ lớn), ≥ 5 lần/cấu hình (median + min–max/IQR/độ lệch chuẩn).
- Mọi lần dùng AI ghi vào `AI_USAGE.md` ngay sau khi dùng; không dùng AI tạo số liệu/biểu đồ/log/trích dẫn giả.
- Thư viện, mã, dữ liệu bên ngoài ghi vào `THIRD_PARTY.md` (nguồn, phiên bản, giấy phép).

## Tạo issue/milestone/label trên GitHub
```bash
python3 scripts/setup_github.py --dry-run                    
python3 scripts/setup_github.py --start <YYYY-MM-DD>         
```
