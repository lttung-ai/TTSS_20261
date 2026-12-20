# Tiến độ phần chuẩn bị ngày 4

Ngày 20/12/2026, TV3 đã cập nhật phần Huffman trong bộ slide theo 720 lượt benchmark và 320 lượt khảo sát trên `v1.0`. Lượt tái lập quy mô nhỏ từ checkout sạch của ngày 19/12 vẫn là minh chứng cho lệnh build, test, benchmark và vẽ hình trên hai tag. [Kết quả chính thức](../day3/AUDIT.md)

| Việc | Sản phẩm và minh chứng | Người review | Trạng thái |
|---|---|---|---|
| T3-14: README và slide thực nghiệm | [Lệnh từ checkout sạch](README.md) · [PowerPoint 6 slide](../../../bai2-huffman/deliverables/slides/04_experiments_TV3_draft.pptx) · [Đối chiếu với CSV](evidence/rehearsal/handoff-checks.log) | TV2 | TV3 đã tự rà soát và sửa hướng dẫn tái lập trên PR #77 |
| T3-15: đóng góp và AI_USAGE | [Bản đối chiếu](REVIEW.md) · [AI_USAGE](../../../AI_USAGE.md) · [CONTRIBUTIONS](../../../CONTRIBUTIONS.md) | TV1 | Phần TV3 đã cập nhật, khôi phục 12 mục cũ của TV2. TV1/TV2 còn xác nhận phần của mình |
| T3-17 đến T3-20: kiểm nhật ký theo tuần | [Bảng rà theo ngày và lịch sử Git](REVIEW.md#rà-nhật-ký-cuối-tuần-t3-17-đến-t3-20) | TV1 | Đã đối chiếu chứng cứ; cần xác nhận của từng thành viên để nghiệm thu |
| T3-16: tái lập | [Manifest chạy mới từ clone sạch](evidence/rehearsal/manifest.json) · [Log Bài 1](evidence/rehearsal/bai1/test.log) · [Log Huffman](evidence/rehearsal/bai2/test.log) | TV1 | Build, test, benchmark nhỏ và vẽ hình đã đạt trên hai tag phát hành |
| Tổng duyệt | [Kịch bản 6 phút và hỏi đáp](REHEARSAL.md) · [Log thử demo](evidence/rehearsal/rehearsal-demo.log) | TV1 điều phối | Đã thử kỹ thuật; hai lượt của nhóm còn chờ |
| Kết quả Huffman ngày 3 | [Đối chiếu góp ý](REVIEW.md#review-pr-76-và-77) · [Minh chứng kết quả](../day3/AUDIT.md) | TV1 / TV2 | Các bản sửa đã kiểm lại. PR #76 chưa có review lại trên SHA mới |

TV1 duyệt số liệu và phương pháp. TV2 kiểm phạm vi phiên bản và khảo sát tham số.

## Bàn giao sau khi đồng bộ

Chuỗi #73 → #74 → #76 → #77 đã nhận `main` tại `ec8870a`. Lượt [tái lập sau đồng bộ](evidence/synced-2026-12-20/manifest.json) đạt trên cả hai tag. [Tracker](../../../Progress_Tracker_Huffman_Nhom_3TV_v3.xlsx) ghi sản phẩm, minh chứng và người cần xác nhận.

| Mốc | Minh chứng | Xác nhận còn lại |
|---|---|---|
| H02, H04 | [Dữ liệu và test](../day1/README.md), [bộ đo và env](../day2/STATUS.md) | TV1/TV2 kiểm đầu ra trên máy nhận. |
| H06, H07 | [CSV và hình chính thức](../day3/AUDIT.md), [báo cáo và slide](README.md#bàn-giao-báo-cáo) | TV1/TV2 thống nhất số liệu dùng trong báo cáo cuối. |
| H09 | [TV3 đã xác minh tag và log](../day3/HANDOFF.md) | TV1 duyệt [PR #105](https://github.com/lttung-ai/TTSS_20261/pull/105) của TV2. |
| T2-12 và T3-13 | [Phân tích chính thức của TV2](https://github.com/lttung-ai/TTSS_20261/pull/108) và [kết quả TV3 tính lại](../day3/AUDIT.md) | TV1 duyệt phần phương pháp, số liệu và nhận xét đưa vào báo cáo. |
| Z02–Z05 | [Tái lập từ clone sạch](README.md#chạy-nhanh-từ-checkout-sạch), [kiểm số liệu](../day3/AUDIT.md) | TV1/TV2 duyệt các ô được giao trong tracker. |
| Z07 | [Đóng góp](../../../CONTRIBUTIONS.md) và [nhật ký AI](../../../AI_USAGE.md) | Mỗi thành viên xác nhận phần khai báo của mình. TV1 chốt hồ sơ. |
| Hai lượt tổng duyệt | [Kịch bản, biên bản và đối chiếu lịch sử Git](REHEARSAL.md) | TV1 tổ chức. Nhóm ghi kết quả thực tế và xác nhận checklist gói nộp. |
