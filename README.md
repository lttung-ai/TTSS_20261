# Đồ án nhóm — Lập trình tính toán song song (2026-1)

Kho này gồm **hai phần**, mỗi phần tự đủ (mã tuần tự và song song, test, script chạy thí nghiệm, dữ liệu mẫu,
kết quả, tài liệu, báo cáo, slide) và có `README.md` riêng:

| Phần | Thư mục | Nội dung | Công nghệ |
|---|---|---|---|
| **Bài 1** (A1, bài chung) | [`bai1-dot-product/`](bai1-dot-product/) | Tích vô hướng của 2 vector | C++17 + OpenMP |
| **Bài 2** (A2, đề riêng) | [`bai2-huffman/`](bai2-huffman/) | Chủ đề 11: nén dữ liệu bằng mã Huffman | C++17 + OpenMP |

> Hai mốc phát hành dùng để đo là `bai1-v1.0` cho tích vô hướng và `v1.0` cho Huffman.
> Mọi số liệu, biểu đồ, log trong `results/` phải do nhóm **tự chạy thật** bằng script trong kho.

## Nhóm
| Vai trò | Thành viên | MSSV | Phụ trách chính |
|---|---|---|---|
| TV1 (trưởng nhóm) | Lê Thanh Tùng | 20227162 | Lõi thuật toán, bản tuần tự, kho Git, báo cáo |
| TV2 | Dương Thế Tùng | 20227034 | Song song hóa OpenMP |
| TV3 | Trần Thanh Tùng | 20227165 | Kiểm thử, benchmark, biểu đồ, README, AI_USAGE |

Chi tiết: [CONTRIBUTIONS.md](CONTRIBUTIONS.md) · Khai báo dùng AI: [AI_USAGE.md](AI_USAGE.md) ·
Nguồn/giấy phép ngoài: [THIRD_PARTY.md](THIRD_PARTY.md) · Quy ước làm việc: [CONTRIBUTING.md](CONTRIBUTING.md)

## Kết quả và tái lập

- [Hướng dẫn tái lập](docs/tv3/day4/README.md) có lệnh Docker để build, test, sinh dữ liệu, benchmark và vẽ hình từ checkout sạch.
- [Tích vô hướng](bai1-dot-product/deliverables/report/04_results.md) và [Huffman](bai2-huffman/deliverables/report/04_results.md) có bảng kết quả chính thức, CSV, biểu đồ và giới hạn phép đo.
- Xem [dữ liệu và kiểm thử ban đầu](docs/tv3/day1/README.md), [pilot và sanitizer](docs/tv3/day2/README.md), [hồ sơ số liệu Huffman](docs/tv3/day3/AUDIT.md) và [tình trạng bàn giao](docs/tv3/day4/STATUS.md).

## Bắt đầu nhanh
```bash
git clone https://github.com/lttung-ai/TTSS_20261.git
cd TTSS_20261
python3 -m pip install -r requirements.txt

# Bài 1
cd bai1-dot-product
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j
python3 scripts/gen_vectors.py && bash scripts/run_tests.sh build

# Bài 2
cd ../bai2-huffman
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j
python3 scripts/gen_data.py --type random --size 256KB --seed 1 --out build/demo/random_256KiB.bin
bash scripts/run_tests.sh build
```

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
