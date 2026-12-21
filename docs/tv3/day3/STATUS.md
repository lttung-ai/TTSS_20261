# TV3 — tiến độ ngày 3

Ngày 20/12/2026, TV3 nhận H09 ở PR #105 và xác minh ba log Release, ASan + UBSan và TSan + Archer trên tag `v1.0` (`9c67da4`). Chạy benchmark và khảo sát trên Mac M3 Pro/Docker đã chốt. [Bàn giao H09](HANDOFF.md) · [Chỉ mục log](evidence/release_acceptance.json) · [Môi trường](../../../bai2-huffman/docs/04_environment.md)

| Việc | Kết quả kiểm chứng | Minh chứng |
|---|---|---|
| T3-10 — benchmark chính thức | 12 tệp, 144 cấu hình, 720 lượt đo, 360/360 lượt giải nén khớp SHA-256 | [Manifest](evidence/official.json) · [Kết quả](../../../bai2-huffman/results/day3/official_report/) |
| T3-11 — khảo sát tham số | 16 đợt, 64 cấu hình, 320 lượt đo, 160/160 lượt giải nén khớp SHA-256 | [Manifest](evidence/params.json) · [CSV](../../../bai2-huffman/results/day3/official_report/params.csv) |
| T3-11 — histogram | TV3 đo riêng hai hàm của TV2, 20 lượt khớp 256 bộ đếm với mốc tuần tự | [CSV](../../../bai2-huffman/results/day3/histogram/raw.csv) · [Thống kê](../../../bai2-huffman/results/day3/histogram/summary.json) |
| T3-13 — phần thực nghiệm Huffman | 35 biểu đồ, nhận xét speedup, efficiency, I/O, scaling và tham số | [Báo cáo](../../../bai2-huffman/deliverables/report/04_results.md) |
| Bài 1 — phần thực nghiệm | 240 mẫu chính thức và 60 mẫu kiểm độ ổn định từ ngày 2, 10 hình | [Báo cáo](../../../bai1-dot-product/deliverables/report/04_results.md) |

Số liệu, báo cáo và biểu đồ đã sẵn sàng để TV1/TV2 review. Số liệu pilot vẫn truy vết được theo từng phiên bản. [Tái hiện Q13 trên ứng viên](updates/2026-12-18/README.md) · [Kiểm lại tag](updates/2026-12-19/README.md) · [PR #76](https://github.com/lttung-ai/TTSS_20261/pull/76)
