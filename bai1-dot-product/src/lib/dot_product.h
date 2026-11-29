#pragma once
// Các biến thể tích vô hướng  s = sum_i a[i]*b[i]  (kiểu double).
// Tên hàm giữ khớp với mã đã có của nhóm (lib/dot_product.h) để đưa mã cũ vào dễ dàng.
// Đặc tả biến thể và dung sai sai số: docs/02_variants_accuracy.md.
#include <cstddef>
#include <vector>

namespace dot {

// [0] Tuần tự (bản gốc để tính speedup/efficiency). TODO(TV1): vòng lặp tuần tự thuần, không pragma.
double dot_product_seq(const double* a, const double* b, std::size_t n);

// Tiện ích khớp tên cũ: dotProduct_seq(vec1, vec2). Yêu cầu a.size() == b.size().
double dotProduct_seq(const std::vector<double>& a, const std::vector<double>& b);

// [1] OpenMP parallel for + reduction(+:sum). TODO(TV2).
double dot_product_omp_reduction(const double* a, const double* b, std::size_t n);

// [2] OpenMP parallel for simd + reduction. TODO(TV2).
double dot_product_omp_simd(const double* a, const double* b, std::size_t n);

// [3] Chia block cho các thread, mỗi block tính tổng riêng (simd), gộp cuối; tránh false sharing.
//     block = 0: để hàm tự chọn mặc định (ghi vào docs/02). TODO(TV2).
double dot_product_omp_block_simd(const double* a, const double* b, std::size_t n, std::size_t block = 0);

// [4] (tùy chọn) Biến thể chính xác hơn: cộng bù (Kahan/Neumaier) hoặc cộng theo cặp (pairwise),
//     dùng để phân tích sai số làm tròn khi song song. TODO(nhóm quyết định có làm không).
double dot_product_compensated(const double* a, const double* b, std::size_t n);

} // namespace dot
