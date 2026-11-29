# Bài 1 — Thiết kế song song theo PCAM (tích vô hướng)

> Chủ sở hữu: TV1 (review: TV2). **Bản NHÁP do AI đề xuất** (ghi trong AI_USAGE.md); nhóm phải đọc, phản biện, sửa cho đúng với mã thật.

| Bước | Nội dung |
|---|---|
| **Partition** (chia) | Mỗi phép nhân-cộng `a[i]*b[i]` là một tác vụ nhỏ nhất, độc lập nhau về dữ liệu; chỉ phép **gộp tổng** là phụ thuộc. |
| **Communication** (trao đổi) | Không cần trao đổi khi tính các tích. Cần một phép **reduction** (cộng) các tổng riêng; chi phí tăng chậm theo số thread (O(log p) hoặc O(p) tuần tự). |
| **Agglomeration** (gộp) | Gộp thành khối liên tiếp (block) để: tận dụng cache/prefetch, cho phép SIMD, giảm chi phí lập lịch. Kích thước block: đủ lớn để bù chi phí điều phối, đủ nhỏ để cân bằng tải (khảo sát). |
| **Mapping** (gán) | `schedule(static)` chia khối đều cho thread (khối lượng đều nhau); chọn số thread ≤ số lõi; có thể ghim luồng (`OMP_PROC_BIND`). |

## Các biến thể tương ứng
1. `omp_reduction`: `#pragma omp parallel for reduction(+:sum)`.
2. `omp_simd`: thêm `simd` để vector hóa vòng lặp trong mỗi thread.
3. `block_simd`: chia block thủ công; mỗi block có tổng riêng (biến cục bộ, không ghi vào mảng chia sẻ sát nhau → tránh false sharing), gộp cuối cùng.
4. (tùy chọn) bản cộng bù Kahan/Neumaier hoặc pairwise để so sánh sai số.

## Điểm cần nhóm tự phân tích
- [ ] Vì sao speedup bão hòa? Tính băng thông hiệu dụng (16n byte / t_compute) so với băng thông lý thuyết của máy.
- [ ] Ảnh hưởng kích thước n: dữ liệu vừa cache (n nhỏ) và vượt cache (n lớn).
- [ ] Chi phí khởi tạo vùng song song với n nhỏ (khi nào song song chậm hơn tuần tự).
- [ ] First-touch / NUMA nếu máy có nhiều socket (ai khởi tạo vector thì trang nhớ nằm ở đâu).
- [ ] Hyper-threading (SMT): có lợi hay không cho bài toán bị giới hạn bộ nhớ.
- [ ] Thứ tự cộng thay đổi theo số thread → kết quả khác nhau ở các bit cuối (xem 02_variants_accuracy).
