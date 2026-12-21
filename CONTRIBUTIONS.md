# CONTRIBUTIONS — Đóng góp của từng thành viên

> Điền dựa trên lịch sử Git và các issue/PR thật. Mỗi người tự viết phần của mình, người khác duyệt.
> Có thể kiểm tra nhanh bằng: `git shortlog -sne --all` và `git log --author="<tên>" --oneline`.

| Thành viên | Tài khoản GitHub | Commit đã công bố, không tính merge | Review ghi nhận trên GitHub |
|---|---|---|---|
| TV1 — Lê Thanh Tùng (20227162) | @lttung-ai | 16 | Duyệt và merge 21 PR của TV2 (#75, #78, #81–#99), có nhận xét trên PR #77, #79, #80 |
| TV2 — Dương Thế Tùng (20227034) | @TungDT256 | 34 | Hai lượt review chính thức đã nộp trên PR #74 và #76 |
| TV3 — Trần Thanh Tùng (20227165) | @TrTung208 | 25 | Chưa thấy lượt review chính thức qua truy vấn `reviewed-by:TrTung208` |

> Mốc đối chiếu 20/12/2026 tại `main` `ec8870a` và nhánh ngày 4 `536f663`. Đếm commit duy nhất từ các nhánh `origin` đã tải bằng `git shortlog -sne --no-merges --remotes=origin`, gộp hai tên tác giả của TV1 dùng cùng email. Hai commit có tác giả Git là Claude được ghi riêng trong PR #107. TV1 và TV2 xác nhận phần của mình khi chốt hồ sơ.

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
- Nội dung ngày 1: công cụ `scripts/tv3/`, 12 tệp Huffman lớn có seed/manifest, bốn mẫu nhỏ, dữ liệu công khai có nguồn và SHA-256; kiểm thử Huffman seq trên `v0.2`; audit công cụ đo và khai báo AI. Minh chứng: [hồ sơ ngày 1](docs/tv3/day1/README.md).
- Truy vết: nhánh `codex/tv3-day1`, [PR #73](https://github.com/lttung-ai/TTSS_20261/pull/73). Commit công cụ và minh chứng có trong [trạng thái ngày 1](docs/tv3/day1/STATUS.md).
- Ngày 2: kiểm thử Huffman par, Q16, sanitizer, benchmark thử và benchmark Bài 1 trên tag đóng băng. [PR #74](https://github.com/lttung-ai/TTSS_20261/pull/74) · [Hồ sơ ngày 2](docs/tv3/day2/README.md)
- Ngày 3: kiểm ứng viên và chạy thử khảo sát `v0.2`, chuẩn bị quy trình đo và thực nghiệm hai bài. Ngày 18/12, tái hiện hai lỗi seq Q13 của ứng viên, giữ log 215 PASS/2 FAIL, bổ sung bước kiểm đúng và đối chiếu 52 ô số T2-12. [PR #76](https://github.com/lttung-ai/TTSS_20261/pull/76) · [Hồ sơ ngày 18/12](docs/tv3/day3/updates/2026-12-18/README.md)
- Chuẩn bị ngày 4: bản thảo 6 slide, hướng dẫn tái lập từ checkout sạch, minh chứng benchmark nhỏ hai bài và kịch bản hỏi đáp. TV1/TV2 còn xác nhận phần khai báo và đóng góp của mình. [Hồ sơ ngày 4](docs/tv3/day4/README.md)
- Kiểm tái lập trên `bai1-v1.0` và Huffman `v1.0` từ clone sạch. Cập nhật slide kiểm thử theo tag phát hành và sửa luồng kiểm log, checkpoint theo góp ý của TV2. [PR #74](https://github.com/lttung-ai/TTSS_20261/pull/74) · [PR #76](https://github.com/lttung-ai/TTSS_20261/pull/76) · [PR #77](https://github.com/lttung-ai/TTSS_20261/pull/77)
- Ngày 20/12: xác minh H09 của TV2 và đo Huffman `v1.0` trên Mac/Docker. Tổng hợp 720 lượt benchmark, 320 lượt khảo sát, 20 lượt đo riêng histogram, 35 biểu đồ và cập nhật báo cáo cùng slide. [Minh chứng ngày 3](docs/tv3/day3/AUDIT.md) · [Slide để review](https://github.com/lttung-ai/TTSS_20261/pull/77)
- Tổng duyệt TV3: chuẩn bị lời dẫn 6 phút, hỏi đáp chéo, chạy thử block cuối, `BAACA` và kiểm offset Q16 trên đúng hai tag. [Kịch bản và log](docs/tv3/day4/REHEARSAL.md)
- Phần chịu trách nhiệm giải thích khi bảo vệ: nguồn dữ liệu/seed, SHA-256, kiểm đúng và dung sai bài 1, timer theo pha, thống kê median/IQR/độ lệch chuẩn, quy trình chọn tag và giới hạn môi trường Docker. Việc đã hiểu toàn bộ mã cần được kiểm qua hỏi đáp chéo, chưa tự xác nhận.

## Phần làm chung
- Tổng duyệt và hỏi đáp chéo dùng [kịch bản hai lượt của TV3](docs/tv3/day4/REHEARSAL.md) và tài liệu T2-15 của TV2 (PR #98, #106). Nhóm sẽ ghi ngày, người dự và kết quả từng lượt vào biên bản sau buổi tập.
