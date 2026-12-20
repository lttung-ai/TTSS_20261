# Đối chiếu điều kiện hoàn thành ngày 3

| Yêu cầu | Kiểm chứng ngày 20/12/2026 |
|---|---|
| Phiên bản và bàn giao | `v1.0` tại `9c67da4` là SHA của PR #104 do TV1 merge. Ba log của TV2 ở PR #105 khớp SHA mã, mã băm và kết quả CLI. [H09](HANDOFF.md) |
| Ma trận chính | 12 tệp × 6 cấu hình luồng × 2 thao tác × 5 lượt = 720 dòng, 144 cấu hình. Từng đợt dùng checkout sạch, Release, `--require-tag v1.0`. [Manifest](evidence/official.json) |
| Khảo sát trên cùng máy và tag | Hai tệp 100 MiB × 4 chunk × 2 lịch × 2 chế độ × 2 thao tác × 5 lượt = 320 dòng, 64 cấu hình. Checkpoint xác minh đủ ma trận chính trước khảo sát. [Manifest](evidence/params.json) |
| Đúng dữ liệu và thống kê | 520/520 lượt giải nén khớp SHA-256. Trình kiểm đọc lại 28 đợt, kiểm mã băm ba tệp nguồn của từng đợt rồi tính lại thống kê và kiểm `env.json`. [CSV và checksum](../../../bai2-huffman/results/day3/official_report/) |
| Histogram atomic/cục bộ | TV3 đo riêng hai hàm prototype của TV2 sau khi khảo sát. 20 kết quả khớp đáp án tuần tự. Các tỷ số áp dụng cho pha histogram. [Hồ sơ số đo](../../../bai2-huffman/results/day3/histogram/) |
| Hình và báo cáo | Huffman có 25 hình chính và 10 hình khảo sát, đủ các độ đo theo kế hoạch. Bài 1 có 10 hình từ ma trận ngày 2. [Huffman](../../../bai2-huffman/deliverables/report/04_results.md) · [Bài 1](../../../bai1-dot-product/deliverables/report/04_results.md) |
| Kiểm công cụ | 29/29 unit test TV3 đạt. Checksum của CSV, bảng Markdown và 35 hình khớp. [Log unit test](evidence/final_validation_tests.log) · [SHA256SUMS](../../../bai2-huffman/results/day3/official_report/SHA256SUMS) |
| Đối chiếu T2-12 | TV3 tính lại từ 720 dòng CSV thô. Trung vị của 144 cấu hình, 120 dòng scaling, 30 giá trị tổng hợp và 24 ô trong bảng Amdahl khớp với bản phân tích của TV2 tại `74bf952` sau làm tròn. [PR #108](https://github.com/lttung-ai/TTSS_20261/pull/108) |
| Review và nghiệm thu | TV1/TV2 còn review kết quả. [PR #76](https://github.com/lttung-ai/TTSS_20261/pull/76) · [Bảng nhiệm vụ](TASKS.csv) |

TV3 giữ riêng số liệu chạy thử trước khi phát hành và log đã bàn giao. Những mục chuyển `REVIEW` đã có sản phẩm và minh chứng. Ô nghiệm thu ghi quyết định review của người phụ trách khi có.
