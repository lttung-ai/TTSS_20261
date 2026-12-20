# Máy thực nghiệm cố định — ngày 2

TV3 chọn máy này trong hội thoại ngày 16/12/2026 để chạy cả hai bài. Đây là máy Mac hiện tại cùng VM Docker, không phải máy i7/WSL dự kiến trong tài liệu thiết kế cũ. Minh chứng: [host ngày 1](../day1/evidence/host_machine.json), [VM ngày 2](evidence/machine.json) và env của từng đợt benchmark.

| Mục | Giá trị đã quan sát |
|---|---|
| Host | Mac15,6, Apple M3 Pro, 11 lõi vật lý/11 luồng logic, RAM 18 GiB |
| Cache host, sysctl báo | L1I 131.072 byte, L1D 65.536 byte, L2 4.194.304 byte, cache line 128 byte; không coi đây là tổng cache của mọi cụm lõi |
| VM Docker | Linux 7.0.14-linuxkit aarch64, Debian 12; 11 vCPU khả dụng, MemTotal 8.124.320 KiB (khoảng 7,75 GiB) |
| Governor/xung/chế độ nguồn | Không cố định bằng lệnh; chưa đo xung/nhiệt độ/governor của host. macOS/VM và lõi hỗn hợp là giới hạn khi so scaling |
| GPU | Không dùng |
| Compiler đo hiệu năng | `/usr/bin/c++` (GCC Debian 12.2.0-14+deb12u1), libgomp |
| Cờ thực tế | `-O3 -Wall -Wextra -Wpedantic -fopenmp -std=c++17`, lấy từ `CMakeFiles/*/flags.make`; không `-march=native`/`-ffast-math`/sanitizer |
| CMake | 3.25.1, Unix Makefiles |
| Sanitizer | Clang 16.0.6, LLVM OpenMP; ASan+UBSan bật leak detection; TSan dùng Archer và giới hạn `ignore_noninstrumented_modules=1` |
| Python/phụ thuộc | Python 3.11.2, NumPy 1.24.2, pandas 1.5.3, Matplotlib 3.6.3 theo image ngày 1 |
| Ghim luồng | `OMP_DYNAMIC=FALSE`, `OMP_PROC_BIND=close`, `OMP_PLACES=cores`; `OMP_THREAD_LIMIT` không đặt khi benchmark |
| Số thread đo | 1, 2, 4, 8, 11; seq luôn 1. 11 vCPU không tương đương 11 lõi có hiệu năng bằng nhau |
| Bộ nhớ/đĩa | Bài 1 hai vector double ở n=10⁸ dùng khoảng 1,6 GB; dữ liệu lớn ở thư mục build được bỏ qua bởi Git |
| I/O Huffman | Đầu vào bind mount `/work`, output nén/giải nén tạm `/tmp` trong container; không fsync/xóa cache. Trước pilot đã đọc file để kiểm SHA-256, làm nóng cache đầu vào |
| Warmup | Bài 1 một lượt không đo trước mỗi tiến trình; Huffman runner đo 5 lần trên cùng file, không có cờ warmup riêng |
| Tag | Bài 1 `bai1-v1.0` = `6cf2ac06bf2a8df48480d7023b6f5d71342d6d43`; Huffman pilot `v0.2` = `e4bd8d3437bd1f9122898cbf8e0dcd03bbc6dcad` |

Không chạy đồng thời test/sanitizer và benchmark trong quy trình TV3; ứng dụng nền của host không được tự động đóng. Loại RAM, số kênh và băng thông lý thuyết chưa được đo nên không điền suy đoán. Thời gian compute bài 1 được ghi trước bước `--verify`; chi phí đáp án tham chiếu không nằm trong số đo compute. `CMakeCache.txt` có thể còn giá trị mặc định `-O3 -DNDEBUG`, vì vậy lưu thêm cờ hiệu lực từ flags.make.
