# Đối chiếu điều kiện hoàn thành ngày 3

**Bổ sung 18/12:** đã tái hiện hai lỗi seq Q13 trong bộ test mở rộng; ngoài điều kiện tag/review, cần sửa lỗi và kiểm lại SHA cuối. Đã đối chiếu52 ô số trong phân tích TV2 và bổ sung bản thảo. [Hồ sơ mới](updates/2026-12-18/README.md).

Bước `official_report` đã chạy trong Docker với bộ dữ liệu kiểm thử tạm đúng kích thước ma trận. Kiểm được trường hợp thiếu tag, thiếu đợt đo, sai mã băm môi trường và trường hợp xuất đủ 720 + 320 dòng cùng 35 hình. Mục hình và phân tích chính thức vẫn chờ số liệu thực trên `v1.0`. [Cách chạy](README.md)

Ngày 17/12/2026. Phạm vi giữ nguyên kế hoạch ngày 3; các số đo thử không thay các mục chính thức. **Chưa hoàn thành toàn bộ ngày 3.**

| Yêu cầu trong kế hoạch | Bằng chứng hiện tại | Đánh giá |
|---|---|---|
| Cập nhật theo GitHub mới nhất | Snapshot PR/tag/review ngày 17/12, PR75 head fee1c9e; H09 ứng viên lưu riêng | Đã đối chiếu, v1.0 còn thiếu |
| Hoàn tất benchmark chính thức Huffman đủ dữ liệu/cấu hình/5 lần | Ma trận dự kiến720 mẫu/144 nhóm, gate thực từ chối với BLOCKED_NO_V1_0; không có results/day3/official | Chưa hoàn thành, phụ thuộc TV1/TV2 |
| SHA khớp ở mọi lượt giải nén chính thức | Chưa có lượt chính thức; 30 lượt giải nén pilot ứng viên và160 lượt giải nén khảo sát thử đều verified=yes | Chỉ chứng minh số liệu thử, chưa chứng minh số liệu chính thức |
| Kiểm CSV thiếu/lỗi, giữ lỗi và chạy lại đợt ảnh hưởng | Validator độc lập tính lại thống kê, checkpoint142 tệp có mã băm, thử resume không chạy lại; không có lỗi thực nghiệm phải chạy lại | Đã kiểm trong phạm vi380 mẫu thử; ma trận chính thức còn chờ |
| Khảo sát random/skewed100MiB, chunk64/256/1024/4096KiB, static/dynamic, 11thread,5 lần trên v1.0 | Ma trận320 mẫu/64 nhóm đã chạy thử đúng tham số trên v0.2; chưa có v1.0 | Khảo sát chính thức chưa hoàn thành |
| Đối chiếu histogram atomic/local bằng phép đo riêng TV2 | Mã có hai hàm và unit test đúng; chưa có CSV benchmark riêng. CLI production local/pad, không giả cấu hình atomic/pack | Còn chờ minh chứng nếu đối chiếu định lượng |
| Hình cuối Bài1: speedup,efficiency,bandwidth,time theo n | 10 hình từ đủ240 mẫu chính thức ngày2, checksum giữ nguyên; bản thảo ngày3 dẫn lại | Đã có, chờ review con người |
| Hình cuối Huffman: speedup,efficiency,throughput,ratio | 14 hình ứng viên +10 hình khảo sát thử; không có hình v1.0 | Hình chính thức chưa hoàn thành |
| Bản thảo môi trường,dữ liệu,phương pháp,kiểm thử,bảng/hình,ảnh hưởng tham số và giới hạn | deliverables/report/04_results.md của hai bài; bảng tính từ CSV thật; Huffman ghi phần kết quả chính thức còn chờ | Bài1 đã có bản thảo; Huffman còn thiếu phần kết quả cuối |
| Bàn giao cho TV1 và review | Tài liệu HANDOFF/TASKS/PR nháp; không tự ghi review PASS hoặc gửi tin nhắn riêng | Có sản phẩm để review; nghiệm thu còn chờ |

Minh chứng trung tâm: [STATUS](STATUS.md), [snapshot](evidence/github_snapshot.json), [gate probe](evidence/official_gate_probe.json), [unit test23/23](evidence/validation_tests.log), [checkpoint](evidence/checkpoint_resume.json), [Huffman](../../../bai2-huffman/deliverables/report/04_results.md), [bài1](../../../bai1-dot-product/deliverables/report/04_results.md).

Trạng thái công việc dài hạn không được chuyển DONE/đóng issue khi thiếu tag, số liệu chính thức hoặc review. Mục tiêu ngày 3 được giữ mở cho đến khi nhận bàn giao và kiểm đủ các phần còn thiếu.
