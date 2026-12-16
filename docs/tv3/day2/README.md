# TV3 — ngày 2

Quy trình tiếp nối [ngày 1](../day1/README.md). Người dùng đã chọn Mac M3 Pro/Docker hiện tại làm máy benchmark cố định cho cả hai bài. Ngày 1 được giữ nguyên như hồ sơ lịch sử; trạng thái mới ở [STATUS.md](STATUS.md).

## Chạy lại

Từ gốc kho, dùng image đã chuẩn bị ở ngày 1:

```bash
bash scripts/tv3/docker.sh day2 all
```

Các bước chạy riêng, theo thứ tự:

```bash
bash scripts/tv3/docker.sh day2 inventory
bash scripts/tv3/docker.sh day2 verify
bash scripts/tv3/docker.sh day2 sanitizers
bash scripts/tv3/docker.sh day2 pilot
bash scripts/tv3/docker.sh day2 bai1
bash scripts/tv3/docker.sh day2 recheck
bash scripts/tv3/docker.sh day2 release
bash scripts/tv3/docker.sh day2 summary
```

Cần dữ liệu/mẫu đã sinh bằng `day1 prepare`, các tag nguồn không bị di chuyển và các ref bàn giao TV2. Lệnh ngày 2 giữ cùng khóa `build/tv3/measurement.lock` với ngày 1, chạy lần lượt các job; không chạy sanitizer/test cùng benchmark. Đặt dữ liệu/output tạm ngoài clone đo, giữ Git sạch. Để tái lập toàn bộ benchmark, chạy trên cùng máy, image và cấu hình OpenMP được lưu trong JSON môi trường; giá trị thời gian vẫn có độ dao động được báo cáo bằng IQR/min–max/std.

## Minh chứng

- [Môi trường cố định](ENVIRONMENT.md), gồm cờ compile thực và chính sách cache.
- [Kiểm thử và Q16](evidence/verification.json), [log Release](evidence/release/).
- [Sanitizer](evidence/sanitizers.json): kết quả tự chạy ARM64 và đối chiếu log TV2 x86_64 được ghi riêng.
- [Benchmark bài 1](../../../bai1-dot-product/results/day2/): raw, summary, env từng kích thước, biểu đồ từ dữ liệu thật.
- [Pilot Huffman](../../../bai2-huffman/results/day2/pilot/): riêng static/dynamic và từng file để tránh baseline trùng.
- [Đối chiếu thống kê](evidence/findings.json), [ma trận bài 1 đã ghép](evidence/bai1_combined_validation.json).
- [PR nháp và commit đã công bố](PUBLISH.md).
- [Tiến độ nhiệm vụ và người review](TASKS.csv); chưa tự xác nhận nghiệm thu.
- [Bản bàn giao](HANDOFF.md), trạng thái phát hành trong [huffman_release.json](evidence/huffman_release.json).

Mỗi cấu hình đo 5 lần tiến trình độc lập. Bài 1 đo `compute`, Huffman pilot đo `total` riêng nén/giải nén. Validator tính lại thống kê bằng nội suy inclusive và sample std độc lập, so ma trận/rep với cấu hình yêu cầu, từ chối dữ liệu không hữu hạn hoặc lượt giải nén chưa xác minh. Kiểm một cấu hình cụ thể bằng các giá trị thực trong STATUS/findings.

`summary` tạo manifest mã băm riêng cho evidence và mỗi thư mục kết quả. Dùng `sha256sum -c SHA256SUMS` bên trong từng thư mục để kiểm toàn vẹn. Các fixture unit test ở thư mục tạm không phải kết quả thực nghiệm và không được đưa vào results.

Stage `recheck` giữ riêng các lần đo bổ sung để kiểm độ ổn định của cấu hình nhanh nhất ở hai cỡ nhỏ nếu IQR/median ban đầu trên 20%. Mỗi cấu hình được chọn và baseline seq chạy 15 lần; ma trận chính 5 lần và biểu đồ gốc được giữ nguyên. Xem quy tắc, kết quả và giới hạn trong STATUS.

Huffman `v1.0` do TV1/TV2 phát hành. Stage `release` kiểm điều kiện bàn giao, không tự tạo tag hoặc bắt đầu số đo chính thức chỉ vì xuất hiện một tag chưa được đối chiếu log/SHA.
