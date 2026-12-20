# Đối chiếu đóng góp và nhật ký AI

## Tự rà soát của TV3 ngày 20/12/2026

Phạm vi rà soát là PR #76 tại `055f80f` và PR #77 tại `dd10833`. TV3 kiểm lại ba log bàn giao trên đúng `v1.0` và 28 checkpoint cùng môi trường. Đối chiếu CSV công bố với 720 lượt benchmark, 320 lượt khảo sát và 520 lượt giải nén khớp SHA-256. Bộ unit test đạt 29/29. Mã băm của 27 hiện vật Bài 1, 42 hiện vật Huffman và 18 hiện vật tổng duyệt đều khớp. Kiểm tệp PowerPoint, 6 phần ghi chú, các số liệu chính trên slide và 8 lựa chọn chunk theo dữ liệu, thao tác và schedule. [Hồ sơ kiểm lại](evidence/rehearsal/)

Phát hiện hai điểm trong tài liệu bàn giao. README gốc vẫn ghi Huffman chờ `v1.0`. Hướng dẫn ma trận đầy đủ chưa nói rõ lệnh `day2 bai1` ghi trực tiếp vào thư mục chứa số liệu đã công bố. Đã cập nhật trạng thái và tách cách kiểm từ CSV sẵn có khỏi cách đo lại trong một clone riêng. [README gốc](../../../README.md) · [Hướng dẫn ngày 4](README.md)

Theo quy ước của nhóm, khi merge cần ít nhất một người khác review. [Quy ước nhánh và PR](../../../CONTRIBUTING.md#2-nhánh-và-pull-request)

## Review PR #76 và #77

Kiểm trên GitHub ngày 20/12/2026. PR #76 ở `055f80f` còn `CHANGES_REQUESTED` của TV2 trên `19ec261`. Ba luồng góp ý vẫn mở; các sửa đổi đã có trong commit `e9b2a4c` trên nhánh ngày 3. PR #77 ở `f1f2f41` chưa có lượt review chính thức. Bình luận của TV1 yêu cầu sửa góp ý cũ, đồng bộ `main`, đưa các PR sang Ready for review và đo đúng tag sau H09. Các bước kỹ thuật đã kiểm lại; hai PR đang chờ đánh giá của người review. [Review của TV2](https://github.com/lttung-ai/TTSS_20261/pull/76#pullrequestreview-6396343975) · [Bình luận của TV1](https://github.com/lttung-ai/TTSS_20261/pull/77#issuecomment-7866147842)

| Ý kiến trên PR #76 | Thay đổi đã có | Minh chứng kiểm lại |
|---|---|---|
| Đọc SHA và kết quả trong log, kể cả nếu mã băm của log sai nội dung vẫn khớp | `verify_release_log()` kiểm SHA, tổng kết CLI, lỗi runtime và, với TSan, dấu hiệu Archer | `test_valid_digest_does_not_hide_wrong_sha_or_failure` và đối chiếu đủ ba log phát hành. [Luồng góp ý](https://github.com/lttung-ai/TTSS_20261/pull/76#discussion_r4966112603) |
| Ràng buộc checkpoint với OpenMP, affinity và binary | `measurement_runtime()` là một phần của identity; kiểm runtime lúc dùng lại checkpoint và khi ghép CSV | `test_checkpoint_refuses_openmp_change` và đối chiếu runtime cả 28 đợt đã công bố. [Luồng góp ý](https://github.com/lttung-ai/TTSS_20261/pull/76#discussion_r4966112638) |
| Từ chối khảo sát nếu thiếu hoặc sai 12 checkpoint benchmark chính | `params()` gọi `verified_matrix()` trước khi đo và kiểm danh sách, cấu hình, SHA nguồn, mã băm, môi trường và thống kê từng đợt | `test_params_stops_on_empty_official_matrix`; kiểm thử lại ma trận thật đủ 720 mẫu với đúng `v1.0`. [Luồng góp ý](https://github.com/lttung-ai/TTSS_20261/pull/76#discussion_r4966112652) |

29/29 unit test đạt. Kiểm từ bản sao sạch cũng xác nhận mã băm của 42 hiện vật báo cáo Huffman và 27 hiện vật Bài 1, cùng các số liệu chính trên slide. [Log unit test](evidence/rehearsal/review-tests.log) · [Log kiểm lại hồ sơ](evidence/rehearsal/handoff-checks.log) · [Commit sửa góp ý](https://github.com/lttung-ai/TTSS_20261/commit/e9b2a4c7885b943dbd44fd45ea2721fa84d04ad4)

## Hồ sơ từng thành viên

| Thành viên | Hồ sơ để đối chiếu | Việc cần xác nhận |
|---|---|---|
| TV1 | [CONTRIBUTIONS trên main](https://github.com/lttung-ai/TTSS_20261/blob/main/CONTRIBUTIONS.md), [PR #72](https://github.com/lttung-ai/TTSS_20261/pull/72) | TV1 đối chiếu phần thuật toán, phiên bản và đóng góp rồi ký xác nhận phần của mình. |
| TV2 | [T2-14, nhật ký AI của TV2](https://github.com/lttung-ai/TTSS_20261/blob/456d7fe/AI_USAGE.md), [ứng viên #75](https://github.com/lttung-ai/TTSS_20261/pull/75) | TV2 kiểm danh sách commit, log và nội dung bàn giao `v1.0`. Các nguồn này thuộc nhánh riêng của TV2. |
| TV3 | [Khai báo AI](../../../AI_USAGE.md), [đóng góp](../../../CONTRIBUTIONS.md), [PR #73](https://github.com/lttung-ai/TTSS_20261/pull/73), [#74](https://github.com/lttung-ai/TTSS_20261/pull/74), [#76](https://github.com/lttung-ai/TTSS_20261/pull/76) | Đối chiếu vai trò tác giả, ngày thực hiện, nội dung công cụ hỗ trợ và bằng chứng từ mỗi phiên. |

## Rà nhật ký cuối tuần T3-17 đến T3-20

Các issue ghi ngày tương đối của kế hoạch. Bảng dùng **29/11/2026 làm ngày 1 để đối chiếu**, theo ngày của commit khởi tạo kho. Phân biệt ngày ghi trong mục khai báo và ngày tác giả commit. [Commit khởi tạo](https://github.com/lttung-ai/TTSS_20261/commit/f4adf95) · [Nhật ký AI](../../../AI_USAGE.md)

| Hạng mục | Dấu vết đã đối chiếu | Điểm cần xác nhận |
|---|---|---|
| [T3-17](https://github.com/lttung-ai/TTSS_20261/issues/63), 29/11–05/12 | TV2 có các mục T2-01 đến T2-04 trong commit 04–05/12 và mục P1-01. Ba mục mở đầu mang ngày 28–29/11 nhưng chưa ghi người dùng. | Xác nhận người dùng, phần sử dụng và minh chứng của ba mục mở đầu. Chưa tìm thấy khai báo định danh riêng của TV3 trong khoảng này. |
| [T3-18](https://github.com/lttung-ai/TTSS_20261/issues/64), 06–12/12 | TV2 có các mục P1-04, P1-05, P1-07, P1-10 và T2-05 đến T2-09, T2-11. Các mục Huffman còn thiếu trong bản tổng hợp đã được khôi phục từ commit gốc. | Chưa có đủ khai báo có tác giả xác định của cả ba thành viên. |
| [T3-19](https://github.com/lttung-ai/TTSS_20261/issues/65), 13–19/12 | Có nhật ký TV2 về review T1-17, T2-13, T2-14, T2-15 và H09. TV3 ghi phiên từ 15/12, commit đầu có thay đổi nhật ký ngày 16/12. | Bình luận ngày 19/12 của TV1 có ghi Claude Code. TV1 cần xác nhận phạm vi sử dụng và khai báo phần của mình. [Bình luận](https://github.com/lttung-ai/TTSS_20261/pull/77#issuecomment-7866147842) |
| [T3-20](https://github.com/lttung-ai/TTSS_20261/issues/66), 20–26/12 | Từ 20/12 đã có các mục TV3 về benchmark, slide, tổng duyệt, tự rà soát và rà lịch sử. | Tính đến 20/12, kỳ kiểm tra còn đang diễn ra. TV1/TV2 cần xác nhận các phiên của mình cuối kỳ. |

Đã khôi phục 12 mục do TV2 tự commit, giữ nguyên nội dung và gắn link từng commit nguồn. Việc tổng hợp giúp truy vết phần đã ghi. Kết luận đầy đủ từng tuần cần xác nhận của các thành viên. TV1/TV2 còn các trường cần xác nhận trong `CONTRIBUTIONS.md`. [Mục đã khôi phục](../../../AI_USAGE.md#nhật-ký-tv2-khôi-phục-từ-lịch-sử-git) · [Đóng góp](../../../CONTRIBUTIONS.md) · [T3-15](https://github.com/lttung-ai/TTSS_20261/issues/61)

TV3 đã giữ các mục nhật ký từ `main` khi đồng bộ chuỗi PR. `main` tại `9c67da4` ghi lại hai lượt review của TV2. PR #74 yêu cầu kiểm log sanitizer và mã thoát. PR #76 yêu cầu kiểm nội dung log bàn giao, môi trường checkpoint và đủ ma trận trước khảo sát. Các sửa đổi tương ứng nằm trong hai PR. [Review #74](https://github.com/lttung-ai/TTSS_20261/pull/74#pullrequestreview-6376873386) · [Review #76](https://github.com/lttung-ai/TTSS_20261/pull/76#pullrequestreview-6396343975)
