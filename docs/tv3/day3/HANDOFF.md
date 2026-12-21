# Bàn giao thực nghiệm ngày 3

## Phiên bản và log nhận từ TV2

TV1 chốt tag `v1.0` tại `9c67da455f6444b19fccb49beb664cb3b803e25d` và xác nhận `CanonDecoder` cho giải nén tuần tự, `DecodeTable` cho đường song song. TV3 xác nhận nhận H09 ngày 20/12/2026 từ commit `ddd0f7e13a9b0ceb47da4e6c60ad481508ffa506` của PR #105. Ba log được lưu nguyên byte và kiểm cả mã băm, SHA bản đã kiểm, kết quả CLI và dấu hiệu Archer đã nạp. [Xác nhận của TV1](https://github.com/lttung-ai/TTSS_20261/pull/104) · [H09 của TV2](https://github.com/lttung-ai/TTSS_20261/blob/ddd0f7e13a9b0ceb47da4e6c60ad481508ffa506/bai2-huffman/docs/06_handoff_h09.md) · [Chỉ mục log](evidence/release_acceptance.json)

Ngày 21/12, TV3 đối chiếu đầu nhánh mới của PR #105 tại `3dbd5df`. Chỉ mục và ba blob log vẫn khớp từng byte với hồ sơ ngày 3. Release ghi 4/4 CTest và 219 ca CLI đạt. ASan + UBSan và TSan + Archer mỗi bản ghi 4/4 CTest và 217 ca CLI đạt. Hồ sơ bàn giao ghi nhận benchmark đã chạy trên cùng SHA phát hành. [H09 cập nhật của TV2](https://github.com/lttung-ai/TTSS_20261/blob/3dbd5dfdbbee4b1db9febbd02cccb28a642103d2/bai2-huffman/docs/06_handoff_h09.md)

TV3 chạy Release trên checkout sạch, kiểm lại các ca Q13 rồi đo với `--require-tag v1.0`. Từng đợt có `env.json` với `git_commit`, `git_tag_exact`, cờ checkout sạch, SHA binary, affinity và OpenMP. Khảo sát chỉ chạy sau khi kiểm đủ 12 checkpoint chính thức và cùng môi trường. [Môi trường](../../../bai2-huffman/docs/04_environment.md) · [Cách tái lập](README.md)

## Sản phẩm để review

- TV1 đối chiếu kết luận, công thức và nguồn số liệu trong hai phần thực nghiệm. [Bài 1](../../../bai1-dot-product/deliverables/report/04_results.md) · [Huffman](../../../bai2-huffman/deliverables/report/04_results.md)
- TV2 xem hồ sơ phiên bản, phạm vi khảo sát chunk/schedule và phép đo riêng của TV3 trên hai hàm histogram của TV2. CLI v1.0 dùng histogram cục bộ và boundary `pad`. [T3-11](https://github.com/lttung-ai/TTSS_20261/issues/57) · [Prototype histogram](https://github.com/lttung-ai/TTSS_20261/pull/84) · [Số đo pha](../../../bai2-huffman/results/day3/histogram/)
- Trạng thái nghiệm thu theo review GitHub. [PR #76](https://github.com/lttung-ai/TTSS_20261/pull/76) · [Bảng nhiệm vụ](TASKS.csv)

## Hồ sơ chạy trước phát hành

Hai lỗi Q13 của ứng viên ngày 18/12 đã được sửa trong PR #103 và kiểm lại trên tag. Pilot và khảo sát thử ghi riêng theo SHA, kèm đối chiếu pha giải mã của TV2. [Tái hiện lỗi và đối chiếu pilot](updates/2026-12-18/README.md) · [Kiểm thử trên tag](updates/2026-12-19/README.md)
