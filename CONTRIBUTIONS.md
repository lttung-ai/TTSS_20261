# CONTRIBUTIONS — Đóng góp của từng thành viên

> Điền dựa trên lịch sử Git và các issue/PR thật. Mỗi người tự viết phần của mình, người khác duyệt.
> Có thể kiểm tra nhanh bằng: `git shortlog -sne --all` và `git log --author="<tên>" --oneline`.

| Thành viên | Tài khoản GitHub | Số commit (cập nhật cuối kỳ) | Số PR đã review |
|---|---|---|---|
| TV1 — Lê Thanh Tùng (20227162) | @lttung-ai | 52 (`git shortlog -sne --all`, 20/12/2026) | Duyệt và merge 21 PR của TV2 (#75, #78, #81–#99); để lại nhận xét review trên PR #77, #79, #80 |
| TV2 — Dương Thế Tùng (20227034) | @TungDT256 | 32 (cùng cách đếm) | 2 review chính thức trên GitHub (PR #74 và #76 của TV3) |
| TV3 — Trần Thanh Tùng (20227165) | @TrTung208 | 14 (cùng cách đếm) | 0 ghi nhận trên GitHub tại thời điểm cập nhật |

> Số commit lấy từ tất cả nhánh, gộp hai danh tính của TV1 (`Thanh Tùng` 46 và `lttung-ai` 6). Số PR review chỉ tính các review/nhận xét thấy được qua GitHub.

## Phân công theo phần
| Phần | TV1 | TV2 | TV3 |
|---|---|---|---|
| Bài 1 — tích vô hướng | PCAM và đặc tả biến thể (`docs/`), `--seq-only` cho `run_tests`; số đo và phân tích cho báo cáo trên tag `bai1-v1.0` | Tích hợp mã (P1-01), rà soát biến thể (P1-04), khảo sát block/lịch (P1-05), ASan/TSan (P1-07), đóng băng `bai1-v1.0` (P1-10) | Dữ liệu tái lập, kiểm thử song song, benchmark bài 1 và hồ sơ môi trường (PR #73, #74, #76) |
| Bài 2 — Huffman (chủ đề 11) | Lõi tuần tự, mã chuẩn tắc, định dạng file nén, bảng tra giải mã, CLI, Git, báo cáo, slide | Song song OpenMP: histogram, mã hóa, giải nén, tham số hóa, sanitizer, tối ưu giải mã (T2-16), tích hợp ứng viên `v1.0` (T2-10) | Kiểm thử, dữ liệu, benchmark, biểu đồ, README, AI_USAGE |

## TV1 — Lê Thanh Tùng
- Bài 1 (tích vô hướng): viết PCAM và đặc tả các biến thể (`bai1-dot-product/docs/`, commit `07bbb4b`); thêm `--seq-only` cho `run_tests.sh`; chạy benchmark và phân tích số đo trên tag `bai1-v1.0` (20/12/2026) để đưa vào báo cáo và slide.
- Vai trò: trưởng nhóm; lõi thuật toán, bản tuần tự, kho Git, báo cáo
- Nội dung đã làm (kèm commit/PR/issue): chốt phạm vi và quyết định kỹ thuật (PR #67, T1-02); định dạng file nén và PCAM (PR #68, T1-03/T1-04); mã chuẩn tắc, header có CRC-32 và nén/giải nén tuần tự (PR #70, T1-05–T1-07); log kiểm thử bản tuần tự v0.1 (PR #71, T1-08); bảng tra giải mã canonical (PR #72, T1-17); sửa kiểm tra bit đệm và payload thừa khi giải nén tuần tự (PR #103, Q13); hồ sơ kiểm tra H09 trên `main` (PR #104); duyệt và merge các PR của TV2; gắn tag `v1.0`; benchmark Huffman trên `v1.0`, báo cáo LaTeX và slide.
- Phần mã/tài liệu chịu trách nhiệm giải thích khi bảo vệ: `src/seq/`, `src/common/` (canonical, format, decode_table), `docs/00_scope.md`, `docs/01_pcam.md`, `docs/02_format_spec.md`, báo cáo và slide.

## TV2 — Dương Thế Tùng
- Bài 1 (tích vô hướng): tích hợp mã tích vô hướng vào kho (PR #78, P1-01); rà soát các biến thể (PR #79, P1-04); khảo sát kích thước block và lịch OpenMP (PR #80, P1-05); lưu minh chứng ASan và TSan (PR #81, P1-07); bàn giao `bai1-v1.0` (PR #82, P1-10).
- Vai trò: song song hóa OpenMP (histogram, mã hóa, giải nén)
- Nội dung đã làm (kèm commit/PR/issue): ghi chú thiết kế OpenMP (PR #83, T2-01); prototype histogram atomic và cục bộ (PR #84, T2-02); kiểm histogram và tính offset bit (PR #85, T2-03/T2-04); mã hóa theo chunk (PR #86, T2-05); giải nén song song (PR #87, T2-06); tham số hóa CLI (PR #88, T2-07); log sanitizer (PR #89, T2-08); tag `v0.2` (PR #90, T2-09); tích hợp ứng viên `v1.0` và hồ sơ H09 (PR #75, #92, #93, T2-10); báo cáo, phân tích và slide phần song song (PR #94–#96, T2-11–T2-13); tối ưu bộ đệm bit giải mã, nhanh hơn 1,35–1,74 lần (PR #99, T2-16); review PR #74 và #76 của TV3.
- Phần mã/tài liệu chịu trách nhiệm giải thích khi bảo vệ: `src/par/` (histogram, offsets, encode, decode, schedule), `docs/03_parallel_notes.md`, `docs/07_t2_16_decode_optimization.md`.

## TV3 — Trần Thanh Tùng
- Bài 1 (tích vô hướng): dữ liệu mẫu tái lập, kiểm thử song song, benchmark bài 1 và hồ sơ môi trường (PR #73, #74, #76; chưa merge tại thời điểm cập nhật).
- Vai trò: kiểm thử, benchmark, biểu đồ, README, AI_USAGE
- Nội dung đã làm (kèm commit/PR/issue): chuẩn bị dữ liệu và công cụ kiểm chứng ngày 1 (PR #73); kiểm thử song song, điều phối benchmark và pilot Huffman ngày 2 (PR #74); benchmark và khảo sát Huffman `v1.0` ngày 3 (PR #76); slide có số liệu `v1.0` và hướng dẫn tái lập (PR #77); tái hiện lỗi Q13 (commit `4f4daf4`).
- Minh chứng ngày 1: mẫu tích vô hướng được sinh lại và đối chiếu với `math.fsum`. Bộ dữ liệu Huffman có manifest cho 12 tệp sinh và nguồn công khai. Xem [hồ sơ ngày 1](docs/tv3/day1/README.md).
- Minh chứng ngày 2 gồm kiểm thử Huffman song song, Q16, log sanitizer, pilot Huffman và benchmark tích vô hướng trên tag đóng băng. [Hồ sơ ngày 2](docs/tv3/day2/README.md)
- Ngày 3, TV3 kiểm log bàn giao theo đúng SHA phát hành, chạy ma trận chính và khảo sát Huffman trên `v1.0`, sau đó xuất bảng và biểu đồ. [Hồ sơ nghiệm thu thực nghiệm](docs/tv3/day3/AUDIT.md)
- Khi bảo vệ, TV3 giải thích các script sinh dữ liệu, kiểm thử, benchmark và vẽ biểu đồ, tiêu chí dung sai và kiểm đúng, cách tính thống kê, chọn tag và giới hạn của môi trường Docker.

## Phần làm chung
- Họp/tổng duyệt/hỏi đáp chéo (ngày, nội dung): tài liệu tổng duyệt T2-15 của TV2 ở `bai2-huffman/deliverables/T2-15_tong_duyet.md` (PR #98, #106); ngày họp thực tế: [nhóm tự điền]
