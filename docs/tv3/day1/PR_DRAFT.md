# TV3 ngày 1: dữ liệu tái lập, kiểm thử ban đầu và hồ sơ môi trường

Phần việc TV3 trước đây có script khung và dữ liệu mẫu bài 1, nhưng chưa có hồ sơ thực thi ngày 1 gắn đúng các bản bàn giao. Thay đổi này bổ sung lệnh Docker chỉ chạy ngày 1, khóa SHA của `bai1-v1.0` và `v0.2`, sinh dữ liệu có seed/manifest, chạy kiểm thử ban đầu và lưu minh chứng.

- Bốn loại dữ liệu x ba mức 10 MiB/100 MiB/1 GiB đã sinh thật; dữ liệu lớn giữ cục bộ, không commit. Bốn mẫu Huffman 256 KiB được commit. Sách Project Gutenberg có URL, thông tin quyền sử dụng và SHA-256.
- Bài 1: 1.241 unit test và 64/64 CLI PASS trên `bai1-v1.0`. Huffman seq: 37/37 PASS trên `v0.2`, thêm format/canonical và năm round-trip SHA-256 trên mẫu/sách. Bốn unit test hợp đồng đo PASS.
- Có môi trường host/VM, binary/source hashes, log gốc và SHA256SUMS. Các kết quả thời gian kiểm telemetry không được dùng như benchmark.
- Audit công cụ đo ghi các vấn đề về cảnh báo số mẫu, checkpoint CSV, phạm vi pha, baseline trùng và khác biệt bộ giải mã seq/par.

Chỉ thực hiện ngày 1 theo yêu cầu TV3. Huffman par, Q16, sanitizer, benchmark, biểu đồ và slide để phiên sau. Không sửa thuật toán của TV1/TV2, không tạo tag phát hành, không tự đánh dấu nghiệm thu hay đóng issue.

Đề nghị TV1/TV2 review [hồ sơ ngày 1](https://github.com/lttung-ai/TTSS_20261/blob/codex/tv3-day1/docs/tv3/day1/README.md), xác nhận máy chính thức và bàn giao Huffman `v1.0` cùng SHA/log cuối ngày 2. Hạn bàn giao này còn chờ nhóm xác nhận. Hồ sơ đã công bố tại [PR nháp #73](https://github.com/lttung-ai/TTSS_20261/pull/73).

Refs #8, #47, #48, #49, #50, #51, #52, #53.

Validation: `bash scripts/tv3/docker.sh all` (phạm vi ngày 1); unit checks `bash scripts/tv3/docker.sh audit`; đối chiếu SHA256SUMS của hồ sơ.
