# Trạng thái cuối ngày 1 — TV3

Cập nhật: 2026-12-16T00:25:56+07:00. **Kiểm chứng tự động ngày 1 đã đạt; nghiệm thu của TV1/TV2 còn chờ.** Chỉ thực hiện ngày 1 theo điều chỉnh của người dùng.

## Kết quả thực tế

| Hạng mục | Kết quả | Minh chứng |
|---|---|---|
| Dữ liệu lớn Huffman | 12 tệp, tổng 4,756,340,736 byte (4.43 GiB); 4 loại x 10 MiB/100 MiB/1 GiB | [Manifest](evidence/data_manifest.json) |
| Mẫu nhỏ Huffman | 4 tệp 256 KiB; cùng seed sinh lại khớp SHA-256 | [Manifest](evidence/data_manifest.json) |
| Mẫu bài 1 | Sinh lại khớp tệp đã có, đáp án math.fsum khớp | [Manifest](evidence/data_manifest.json) |
| Bài 1 | 1.241 kiểm thử đơn vị và 64/64 cấu hình CLI PASS | [Log đầy đủ](evidence/bai1/tests_raw.log) |
| Huffman tuần tự | 37 PASS, 0 FAIL; Q16 bỏ qua có chủ đích | [Log](evidence/bai2/tests_raw.log) |
| Header/CRC | 14 phép kiểm PASS | [Log](evidence/bai2/test_format.log) |
| Canonical | 9 nhóm kiểm PASS, gồm 50 phân phối ngẫu nhiên | [Log](evidence/bai2/test_canonical.log) |
| Round-trip mẫu + sách | 5/5 khớp SHA-256; 10 dòng telemetry hợp lệ | [Kiểm chứng](evidence/verification.json) |
| Công thức/CSV | 4 unit test PASS, có kiểm tình huống telemetry sai | [Log](evidence/measurement_contract.log) |

Thời gian trong `timing_smoke.csv` là dữ liệu kiểm bộ đo từng lệnh, không phải benchmark ≥5 lần/cấu hình và không dùng để kết luận hiệu năng. Bản nguồn đã kiểm sạch trước/sau, SHA/tag và binary hash được lưu riêng.

## Môi trường và bàn giao

- Host: Apple M3 Pro, 11 lõi/11 luồng, RAM 18 GiB theo sysctl; [số đo host](evidence/host_machine.json).
- Kiểm chứng chạy trong Docker Linux aarch64, 11 vCPU, RAM VM theo [machine.json](evidence/machine.json); không đồng nhất RAM VM với RAM host.
- GCC 12.2.0, CMake 3.25.1, Release `-O3`, libgomp; seed 1; không dùng bản sanitizer để đo.
- Máy chính thức: **chưa được nhóm xác nhận**. Đề nghị TV1/TV2 bàn giao Huffman `v1.0` cuối ngày 2: **chưa có xác nhận**.
- [TASKS.csv](TASKS.csv) phân biệt đã có khung, kiểm chứng một phần, chờ review và BLOCKED; không tự đánh dấu nghiệm thu DONE.
- [Rà soát bộ đo](MEASUREMENT_AUDIT.md) ghi các điểm cần xử lý trước benchmark. Chưa phát hiện lỗi thuật toán tái hiện được trong phạm vi test ngày 1.

## Truy vết công việc

- Tác giả commit: Trần Thanh Tùng, GitHub `TrTung208`; dùng `199340318+TrTung208@users.noreply.github.com` để giữ chế độ bảo vệ email.
- Commit công cụ/dữ liệu: [096e6726830e](https://github.com/lttung-ai/TTSS_20261/commit/096e6726830e55b6574d06cc5d70575738d6743e).
- Đã push và tạo [PR nháp #73](https://github.com/lttung-ai/TTSS_20261/pull/73) vào `main` ngày 16/12/2026; trạng thái công bố chi tiết ở [PUBLISH.md](PUBLISH.md).
- Nhánh: `codex/tv3-day1`; commit hồ sơ/log xem lịch sử nhánh. Review của người khác: **CHUA_REVIEW**.
- AI_USAGE đã ghi phiên lập kế hoạch và thực hiện ngày 1; phần khai báo cũ của người khác được giữ nguyên để họ tự xác nhận.

## Công việc giữ lại

Huffman par, Q16, sanitizer, benchmark thử/chính thức, khảo sát tham số, biểu đồ, báo cáo kết quả và slide chưa chạy/làm. [Bàn giao ngày 2](HANDOFF.md).
