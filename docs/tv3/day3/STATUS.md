# TV3 — tiến độ ngày 3

**Cập nhật 19/12/2026.** TV1 đã gắn `v1.0` tại `9c67da4`. TV3 kiểm lại Release, Q13, Q16 và hai bản sanitizer trên đúng tag. Cả 12 đầu vào đã khớp SHA-256. Bước còn chờ là log và xác nhận bàn giao của TV2 theo H09. [Kết quả mới](updates/2026-12-19/README.md)

> **Cập nhật 18/12/2026 — lỗi đúng/sai Q13 đã tái hiện.** Bộ CLI mới trên nhánh hồi quy TV2 đạt 215 PASS, 2 FAIL. Hai ca seq chấp nhận bit đệm cuối khác 0 hoặc payload thừa cho dữ liệu rỗng và ghi đè đầu ra cũ; par static/dynamic từ chối đúng. Kết quả 211/211 bên dưới thuộc bộ test cũ ngày 17/12, không chứng minh hai ca mới đã đạt. Chưa đủ điều kiện đóng băng hoặc đo chính thức. [Hồ sơ cập nhật](updates/2026-12-18/README.md), [log/ca tái hiện](updates/2026-12-18/evidence/regression.json).

Cập nhật 2026-12-17T14:15:55+07:00, nguồn GitHub kiểm lúc 2026-12-17T14:14:22+07:00. Người dùng đã chốt Mac/Docker cho cả hai bài.

| Sản phẩm | Trạng thái | Minh chứng |
|---|---|---|
| Tiến độ GitHub mới | Đã đối chiếu PR75 ứng viên, PR73/74 draft và tag remote | [Snapshot](evidence/github_snapshot.json), [tag](evidence/release.json) |
| Kiểm ứng viên trên máy TV3 | CTest7/7, CLI211/211; guard từ chối v1.0 | [Manifest](evidence/candidate.json) |
| Pilot ứng viên mới | 60 lượt/12 nhóm, 14 hình; không chính thức | [CSV/hình](../../../bai2-huffman/results/day3/candidate_pilot/) |
| Chạy thử quy trình khảo sát v0.2 | 320 lượt/64 nhóm, 10 hình; không chính thức | [CSV/hình](../../../bai2-huffman/results/day3/params_rehearsal_v0_2/) |
| Bài 1: bản thảo thực nghiệm và hình cuối | Dùng đủ 240 mẫu/48 nhóm + 60 mẫu chẩn đoán ngày 2; còn chờ review | [Bản thảo](../../../bai1-dot-product/deliverables/report/04_results.md) |
| Huffman: bản thảo môi trường/phương pháp/kiểm thử/thử nghiệm | Đã viết, số liệu chính thức và phân tích cuối còn chờ | [Bản thảo](../../../bai2-huffman/deliverables/report/04_results.md) |
| T3-10 benchmark chính thức và T3-11 khảo sát v1.0 | **BLOCKED_NO_V1_0** | Chờ TV1/TV2 review/tag/log cuối |
| T3-13 hình và phân tích Huffman cuối | BLOCKED, chưa thay bằng số liệu thử | Phụ thuộc hai hàng trên |

Chưa hoàn thành toàn bộ ngày 3. Không tạo tag, merge PR hoặc tự xác nhận review. [Bàn giao và điều kiện tiếp tục](HANDOFF.md).
