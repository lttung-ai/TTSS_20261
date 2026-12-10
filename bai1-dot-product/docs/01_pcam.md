# Bài 1 — Thiết kế song song theo PCAM (tích vô hướng)

> Chủ sở hữu: TV1 (review: TV2) · Nhiệm vụ P1-02.
> Bản hoàn chỉnh, **soạn với sự hỗ trợ của AI** (ghi trong `AI_USAGE.md`). Người chịu trách nhiệm phải đọc, sửa cho đúng với mã thật
> và giải thích được từng ô (có bộ câu hỏi tự kiểm ở mục 5). Dựa trên các quyết định ở [00_scope.md](00_scope.md) và [02_variants_accuracy.md](02_variants_accuracy.md).

## 1. Bài toán

s = Σ aᵢ·bᵢ với i = 0 … n−1, kiểu `double`. Mỗi phần tử cần đọc 16 byte (aᵢ và bᵢ) và làm 2 phép tính dấu phẩy động (1 nhân, 1 cộng).
Cường độ tính toán = 2 phép tính / 16 byte = 0,125 phép tính mỗi byte, rất thấp, nên bài toán **bị giới hạn bởi băng thông bộ nhớ** chứ không phải bởi tốc độ tính của lõi.

## 2. PCAM

| Bước | Nội dung |
|---|---|
| **Partition** (chia) | Chia theo miền dữ liệu: mỗi phép nhân-cộng `aᵢ·bᵢ` là một tác vụ nhỏ nhất, độc lập với các tác vụ khác. Chỉ phép **gộp tổng** là có phụ thuộc. |
| **Communication** (trao đổi) | Không trao đổi khi tính các tích. Cần một phép **reduction** để cộng các tổng riêng; mỗi thread giữ một tổng cục bộ (một số thực), cuối cùng cộng T số. Chi phí không đáng kể (T nhỏ). |
| **Agglomeration** (gộp) | Gộp các phần tử liên tiếp thành khối (block) để: tận dụng cache và bộ nạp trước (prefetch) của phần cứng, cho phép vector hóa SIMD, giảm chi phí lập lịch. Khối đủ lớn để bù chi phí điều phối, đủ nhỏ để cân bằng tải: mặc định 4096 phần tử, khảo sát {1024, 4096, 16384, 65536}. |
| **Mapping** (gán) | `schedule(static)`: chia khối đều cho các thread (mỗi khối có cùng khối lượng). Số thread ≤ số luồng logic; có thể ghim luồng (`OMP_PROC_BIND`, `OMP_PLACES`). Vector tạo ra theo kiểu "first touch" bởi chính các thread sẽ dùng nó để dữ liệu nằm gần lõi tính (có ý nghĩa trên máy nhiều socket). |

## 3. Các biến thể và quan hệ với PCAM

| `--variant` | Cách cài đặt | Điểm cần chú ý |
|---|---|---|
| `seq` | Một vòng for, không pragma | Mốc để tính speedup; trình biên dịch có thể tự vector hóa ở `-O3` |
| `omp` | `parallel for reduction(+:sum)` | Reduction do OpenMP lo; thứ tự cộng phụ thuộc số thread |
| `simd` | `parallel for simd reduction(+:sum)` | Thêm vector hóa trong mỗi thread; đòi hỏi xử lý phần đuôi khi n không chia hết bề rộng SIMD |
| `block_simd` | Chia khối thủ công; mỗi khối có tổng riêng (`simd`), gộp ở cuối | Tổng riêng là biến cục bộ, không ghi vào mảng kề nhau, nên không có false sharing |
| `comp` (tùy chọn) | Cộng bù (Kahan/Neumaier) | Chính xác hơn nhưng nhiều phép tính hơn; dùng để phân tích sai số |

## 4. Giới hạn hiệu năng và phân tích cần làm khi có số đo

- **Băng thông hiệu dụng** = 16·n byte / t_compute. Khi đường băng thông theo số thread **phẳng đi**, hệ thống đã bão hòa bộ nhớ: thêm thread không tăng tốc dù phần tuần tự rất nhỏ. So với băng thông lý thuyết của bộ nhớ trên máy (tra thông số máy hoặc đo bằng chương trình kiểu STREAM); **không điền số đoán**.
- **Ảnh hưởng kích thước n.** n = 10⁶ (hai vector 16 MB) có thể nằm trong cache L3 (kiểm tra kích thước bằng `lscpu`), nên tốc độ cao hơn; 10⁷ (160 MB) và 10⁸ (1,6 GB) vượt xa cache nên bị chặn bởi RAM.
- **Chi phí khởi tạo vùng song song.** Với n rất nhỏ, mở vùng song song và đồng bộ tốn hơn phép tính nên bản song song có thể chậm hơn `seq`.
- **Máy đo.** Intel Core i7-13650HX có 14 lõi vật lý, 20 luồng logic và kiến trúc lai (xem `docs/03_environment.md`). Speedup có thể không tăng đều khi vượt số lõi hiệu năng; SMT thường ít có lợi với bài toán bị giới hạn bộ nhớ. WSL2 chạy trên máy ảo nên dao động có thể lớn hơn máy Linux thật. Ghi rõ cách ghim luồng.
- **Sai số làm tròn.** Phép cộng dấu phẩy động không có tính kết hợp: thay đổi thứ tự cộng (do số thread hay khối khác nhau) làm kết quả khác ở các bit cuối. Dung sai kiểm đúng ở `02_variants_accuracy.md`; số nguyên phải khớp chính xác.
- **Tái lập dữ liệu.** Vector sinh tất định theo (seed, stream, chỉ số) nên cùng dữ liệu với mọi số thread; speedup so sánh công bằng.

## 5. Câu hỏi tự kiểm (để hỏi đáp chéo)

1. **Vì sao tích vô hướng ít tăng tốc hơn bài toán nhiều phép tính?** Mỗi byte đọc chỉ ứng với rất ít phép tính (0,125 phép tính mỗi byte), nên giới hạn là băng thông bộ nhớ, không phải số lõi.
2. **Reduction là gì và vì sao cần?** Mỗi thread cộng ra một tổng riêng; cuối cùng cộng các tổng riêng. Nếu mọi thread cùng cộng vào một biến chung sẽ có race condition.
3. **Vì sao kết quả có thể khác nhau giữa các số thread?** Thứ tự cộng thay đổi và phép cộng dấu phẩy động không có tính kết hợp.
4. **False sharing là gì và `block_simd` tránh thế nào?** Nhiều thread ghi vào các biến nằm trong cùng một dòng cache làm dòng cache bị chuyển qua lại; tổng riêng của mỗi khối là biến cục bộ nên tránh được.
5. **Vì sao dữ liệu sinh tất định không phụ thuộc số thread?** Giá trị phần tử i chỉ phụ thuộc seed, stream và i (hàm băm), không phụ thuộc thread nào sinh ra nó.
6. **Khi nào bản song song chậm hơn tuần tự?** Khi n quá nhỏ so với chi phí mở vùng song song.
7. **Vì sao chọn block 4096 làm mặc định?** Vừa cache, đủ lớn để bù chi phí lập lịch; chốt bằng khảo sát block size ở P1-05, không phải bằng phỏng đoán.
8. **Hyper-threading có giúp không?** Thường ít, vì bộ nhớ đã là điểm nghẽn; kiểm bằng cách so speedup ở số thread bằng số lõi vật lý và bằng số luồng logic.

## 6. Nguồn

- I. Foster, *Designing and Building Parallel Programs*, Addison-Wesley, 1995 — phương pháp PCAM (chương 2).
- Tài liệu OpenMP (reduction, simd, schedule) của OpenMP Architecture Review Board; ghi phiên bản đã đọc trong `THIRD_PARTY.md` nếu dùng ví dụ mã.
