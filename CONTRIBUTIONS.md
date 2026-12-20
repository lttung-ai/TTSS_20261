# CONTRIBUTIONS — Đóng góp của từng thành viên

> Điền dựa trên lịch sử Git và các issue/PR thật. Mỗi người tự viết phần của mình, người khác duyệt.
> Có thể kiểm tra nhanh bằng: `git shortlog -sne --all` và `git log --author="<tên>" --oneline`.

| Thành viên | Tài khoản GitHub | Số commit (cập nhật cuối kỳ) | Số PR đã review |
|---|---|---|---|
| TV1 — Lê Thanh Tùng | @lttung-ai | [điền] | [điền] |
| TV2 — [tên] | [@...] | [điền] | [điền] |
| TV3 — Trần Thanh Tùng | @TrTung208 | Cập nhật cuối kỳ từ Git | Chưa xác nhận review |

## Phân công theo phần
| Phần | TV1 | TV2 | TV3 |
|---|---|---|---|
| Bài 1 — tích vô hướng | [điền] | [điền] | Ngày 1: tái sinh mẫu, đối chiếu math.fsum, kiểm thử trên tag |
| Bài 2 — Huffman (chủ đề 11) | Lõi tuần tự, Git, báo cáo | Song song OpenMP | Kiểm thử, benchmark, README, AI_USAGE |

## TV1 — [tên]
- Bài 1 (tích vô hướng): [điền nội dung đã làm, kèm commit/PR/issue]
- Vai trò: trưởng nhóm; lõi thuật toán, bản tuần tự, kho Git, báo cáo
- Nội dung đã làm (kèm commit/PR/issue): [điền]
- Phần mã/tài liệu chịu trách nhiệm giải thích khi bảo vệ: [điền]

## TV2 — [tên]
- Bài 1 (tích vô hướng): [điền nội dung đã làm, kèm commit/PR/issue]
- Vai trò: song song hóa OpenMP (histogram, mã hóa, giải nén)
- Nội dung đã làm (kèm commit/PR/issue): [điền]
- Phần mã/tài liệu chịu trách nhiệm giải thích khi bảo vệ: [điền]

## TV3 — Trần Thanh Tùng
- Bài 1 (tích vô hướng): sinh lại dữ liệu mẫu, đối chiếu `math.fsum`; build và chạy bộ test trên `bai1-v1.0` trong môi trường Docker ngày 1.
- Vai trò: kiểm thử, benchmark, biểu đồ, README, AI_USAGE
- Nội dung ngày 1: công cụ `scripts/tv3/`, 12 tệp Huffman lớn có seed/manifest, bốn mẫu nhỏ, dữ liệu công khai có nguồn và SHA-256; kiểm thử Huffman seq trên `v0.2`; audit công cụ đo và khai báo AI. Minh chứng: [hồ sơ ngày 1](docs/tv3/day1/README.md).
- Truy vết: nhánh `codex/tv3-day1`, [PR nháp #73](https://github.com/lttung-ai/TTSS_20261/pull/73); commit code và commit minh chứng được ghi trong [trạng thái ngày 1](docs/tv3/day1/STATUS.md).
- Chưa thực hiện: benchmark, kiểm thử Huffman par, sanitizer, biểu đồ và phần kết quả báo cáo. Review/nhận bàn giao của thành viên khác còn chờ xác nhận.
- Tiếp nối ngày 2 ([PR nháp #74](https://github.com/lttung-ai/TTSS_20261/pull/74)): kiểm thử Huffman par/Q16/sanitizer, benchmark thử và benchmark bài 1 trên tag đóng băng; số liệu, kiểm thống kê và minh chứng ở [hồ sơ ngày 2](docs/tv3/day2/README.md). Dòng "chưa thực hiện" phía trên mô tả thời điểm chốt ngày 1; trạng thái mới đọc trong hồ sơ ngày 2. Phần benchmark chính thức Huffman và báo cáo cuối còn phụ thuộc bàn giao/ngày 3–4.
- Ngày 3 ([PR nháp #76](https://github.com/lttung-ai/TTSS_20261/pull/76)): cập nhật theo PR75/H09 mới, kiểm ứng viên và chạy thử khảo sát v0.2, chuẩn bị pipeline đo chính thức và bản thảo thực nghiệm hai bài. [Hồ sơ ngày 3](docs/tv3/day3/README.md) ghi rõ số liệu nào chính thức/thử nghiệm và các mục còn bị chặn; chưa tự nghiệm thu.
- Tiếp tục ngày3 (18/12): tái hiện hai lỗi seq Q13 mới của TV2, giữ log215PASS/2FAIL, bổ sung kiểm đúng trước đo, đối chiếu52 ô số T2-12 và cập nhật bản thảo. [Hồ sơ cập nhật](docs/tv3/day3/updates/2026-12-18/README.md). Chưa có v1.0 hoặc số liệu chính thức Huffman.
- Chuẩn bị ngày 4: bản thảo 6 slide, hướng dẫn tái lập từ checkout sạch, minh chứng benchmark nhỏ hai bài và kịch bản hỏi đáp. TV1/TV2 còn xác nhận phần khai báo và đóng góp của mình. [Hồ sơ ngày 4](docs/tv3/day4/README.md)
- Kiểm tái lập trên `bai1-v1.0` và Huffman `v1.0` từ clone sạch. Cập nhật slide kiểm thử theo tag phát hành và sửa luồng kiểm log, checkpoint theo góp ý của TV2. [PR #74](https://github.com/lttung-ai/TTSS_20261/pull/74) · [PR #76](https://github.com/lttung-ai/TTSS_20261/pull/76) · [PR #77](https://github.com/lttung-ai/TTSS_20261/pull/77)
- Ngày 20/12: xác minh H09 của TV2 và đo Huffman `v1.0` trên Mac/Docker. Tổng hợp 720 lượt benchmark, 320 lượt khảo sát, 20 lượt đo riêng histogram, 35 biểu đồ và cập nhật báo cáo cùng slide. [Minh chứng ngày 3](docs/tv3/day3/AUDIT.md) · [Slide để review](https://github.com/lttung-ai/TTSS_20261/pull/77)
- Phần chịu trách nhiệm giải thích khi bảo vệ: nguồn dữ liệu/seed, SHA-256, kiểm đúng và dung sai bài 1, timer theo pha, thống kê median/IQR/độ lệch chuẩn, quy trình chọn tag và giới hạn môi trường Docker. Việc đã hiểu toàn bộ mã cần được kiểm qua hỏi đáp chéo, chưa tự xác nhận.

## Phần làm chung
- Họp/tổng duyệt/hỏi đáp chéo (ngày, nội dung): [điền]
