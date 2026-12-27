# Ngày 1 — TV3 Trần Thanh Tùng

Tài liệu bàn giao ngày 1 cho tài khoản GitHub **TrTung208**. Phạm vi đã được người dùng thu hẹp: chỉ chuẩn bị, kiểm thử ban đầu và rà soát công cụ; ngày 2 thực hiện trong phiên sau.

## Chạy lại

Từ thư mục gốc kho, cần Git, Docker Desktop đang chạy và ít nhất 10 GiB đĩa trống:

```bash
bash scripts/tv3/docker.sh build
bash scripts/tv3/docker.sh all
```

Mỗi bước có thể chạy riêng:

```bash
bash scripts/tv3/docker.sh inventory
bash scripts/tv3/docker.sh prepare
bash scripts/tv3/docker.sh verify
bash scripts/tv3/docker.sh audit
bash scripts/tv3/docker.sh summary
```

`prepare` sinh bốn loại dữ liệu ở 10 MiB, 100 MiB và 1 GiB, lưu dưới `build/tv3/day1/data/`. Khi chạy lại, chỉ tái sử dụng file đã khớp cả SHA-256, kích thước và provenance trong manifest cũ. Tệp mẫu nhỏ của Huffman được lưu trong kho; dữ liệu lớn và bản sách công khai chỉ được giữ cục bộ. Manifest chứa seed, phiên bản NumPy và mã băm script sinh dữ liệu.

`verify` tạo hai bản clone độc lập trong `build/tv3/day1/checkouts/`, chọn đúng tag và kiểm SHA đã khóa. Bài 1 chạy bộ test đã có; Huffman dùng **`--seq-only`**, thêm unit test format/canonical và round-trip tuần tự trên bốn mẫu nhỏ cùng sách công khai. Các clone phải sạch trước và sau khi kiểm. Không sửa thuật toán của TV1/TV2.

Các bước giữ khóa `build/tv3/measurement.lock` để tránh chạy trùng công việc đo/kiểm. Không xóa khóa khi tiến trình còn chạy. Thư mục `build/` đã được Git bỏ qua.

`summary` đọc các minh chứng đã đạt, lập TASKS/STATUS và danh mục mã băm; không chạy thêm thí nghiệm. Kiểm tính toàn vẹn hồ sơ từ thư mục `docs/tv3/day1/evidence/` bằng `sha256sum -c SHA256SUMS` trên Linux. Tất cả đường dẫn trong danh mục tính từ thư mục evidence.

## Hồ sơ cần đọc

- [Kết quả và trạng thái cuối ngày](STATUS.md).
- [Manifest dữ liệu](evidence/data_manifest.json): 12 tệp lớn, mẫu nhỏ và đáp án độc lập bài 1.
- [Nguồn dữ liệu công khai](evidence/public_source.json): URL, thời điểm tải, quyền sử dụng và SHA-256.
- [Môi trường quan sát](evidence/machine.json): Docker/Linux, vCPU, RAM, compiler và OpenMP thực tế.
- [Kiểm chứng](evidence/verification.json): tag, SHA nguồn, mã băm binary, thư viện và đường dẫn log.
- [Biên bản rà soát công cụ](MEASUREMENT_AUDIT.md).
- [Bàn giao cho ngày 2](HANDOFF.md).
- [Trạng thái push/PR và bản PR đã soạn](PUBLISH.md): đã công bố thành [PR nháp #73](https://github.com/lttung-ai/TTSS_20261/pull/73), chờ review.

Đây là hồ sơ kiểm chứng ban đầu. Chưa có xác nhận chọn máy chính thức, review PASS của người khác hoặc kết quả benchmark. Không dùng các log ngày 1 để đánh dấu hoàn thành cả bộ Q01–Q18.
