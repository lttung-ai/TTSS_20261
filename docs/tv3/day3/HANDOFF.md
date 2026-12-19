# Bàn giao và phần còn chờ — ngày 3

## Bổ sung 18/12: cần sửa lỗi trước khi phát hành

TV3 đã tái hiện hai FAIL seq trong bộ Q13 mở rộng của TV2: nonzero_tail_padding và empty_with_payload. Par từ chối đúng, seq trả0 và ghi đè đầu ra. [Log/tái hiện và phân tích T2-12 đã đối chiếu](updates/2026-12-18/README.md). Cần sửa và kiểm lại trên SHA cuối; chỉ tạo tag không gỡ được điều kiện kiểm đúng.

## Cập nhật so với ngày 2

[PR #75](https://github.com/lttung-ai/TTSS_20261/pull/75) là ứng viên mới, head `fee1c9efc78d61fcb93ee93c0076a427df9af509`, tested SHA TV2 `5ffc4fcadfbae572726493fce01d1e84f964bffe`. Phần src/CMake/tests/scripts giống nhau giữa hai SHA, head bổ sung hồ sơ. PR vẫn draft, chưa có review; v1.0 chưa được phát hành khi kiểm. [Snapshot](evidence/github_snapshot.json), [H09](evidence/upstream/H09_candidate.md).

TV2 đã dùng pilot ngày 2 của TV3 để chọn tối ưu pha giải mã T2-16. Số liệu trước/sau của TV2 trên Windows được giữ là bằng chứng riêng, không ghép vào CSV Mac. Pilot ứng viên ngày 3 dùng source SHA riêng và không được so nhân quả trực tiếp với ngày 2.

## Sản phẩm để review

- TV1: [bản thảo thực nghiệm bài 1](../../../bai1-dot-product/deliverables/report/04_results.md), công thức/đơn vị, lựa chọn cấu hình và giới hạn SIMD/E>1; dữ liệu chính thức ngày 2 được giữ nguyên.
- TV2: [bản thảo Huffman](../../../bai2-huffman/deliverables/report/04_results.md), log kiểm ứng viên, 60 lượt pilot và 320 lượt chạy thử khảo sát. Nhận xét chunk/schedule chỉ áp dụng v0.2; cần đo lại trên v1.0.
- Công cụ lưu checkpoint/kiểm ma trận và [ma trận chính thức dự kiến](evidence/measurement_plan.json).

Chưa gửi tin nhắn riêng hoặc tự ghi review PASS cho TV1/TV2. PR/tài liệu là sản phẩm để nhóm review.

## Điều kiện tiếp tục T3-10/T3-11/T3-13

1. TV1 review bản tích hợp, xác nhận baseline giải mã và SHA được phát hành.
2. TV2 kiểm Release/Q01–Q18, Q16, ASan+UBSan và TSan+Archer trên đúng SHA đó, phát hành tag v1.0, cập nhật H09 cùng link/mã băm log cuối.
3. TV3 xác minh Git ref và lập chỉ mục `release_acceptance.json` từ minh chứng thật. Các trường gồm `source_sha`, `reviewed_sha`, `pr_number`, `review`, `code_identical_to_reviewed`, `h09_url` và `logs`. Mỗi mục `release`, `asan`, `tsan` trong `logs` có `path`, `sha256`, `tested_sha` và `status`. `review` dùng JSON review được duyệt hoặc bản ghi `state: RELEASE_MERGED` gồm `commit_id` và `html_url` của PR H09. Trường hợp thứ hai kiểm trực tiếp PR do TV1 merge, SHA của tag và xác nhận baseline trong H09. Lập chỉ mục sau khi có log bàn giao cuối của TV2.
4. Chạy official đủ 720 mẫu/144 nhóm, kiểm SHA mọi lần giải nén, giữ lỗi và chỉ chạy lại đợt ảnh hưởng. Chạy params sau T3-10 trên đúng SHA, đủ 320 mẫu/64 nhóm; nhận số đo histogram atomic/local riêng của TV2 nếu có.
5. Xuất hình chính thức và thay phần chờ trong báo cáo bằng phân tích số liệu v1.0. Cần review thật; các bản thảo hiện tại chưa hoàn tất ngày 3.

Khi lưu log vào chỉ mục, giữ dòng SHA đầy đủ của bản đã kiểm (ví dụ `T208_TESTED_COMMIT=<SHA>`) và dòng tổng kết CLI. Runner đọc cả nội dung và mã băm. Kết quả TSan phải ghi Archer nhận diện OpenMP. Mỗi checkpoint chính thức lưu SHA binary, affinity và biến môi trường OpenMP trong `env.json`. Khảo sát kiểm lại đủ 12 checkpoint benchmark với cùng môi trường trước khi bắt đầu.

Bản final report/slide/README kiểm từ checkout sạch thuộc ngày 4. Không dùng lịch sử bốn ngày này để bù giả các commit/khai báo theo tuần.
