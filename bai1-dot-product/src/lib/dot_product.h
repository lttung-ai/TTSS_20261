#pragma once
// Các biến thể tích vô hướng  s = sum_i a[i]*b[i]  (kiểu double).
// Tên hàm giữ khớp với mã đã có của nhóm (lib/dot_product.h) để đưa mã cũ vào dễ dàng.
// Đặc tả biến thể và dung sai sai số: docs/02_variants_accuracy.md.
#include <cstddef>
#include <vector>

namespace dot {

// [0] Vòng lặp tuần tự thuần, dùng làm mốc tính speedup và efficiency.
double dot_product_seq(const double* a, const double* b, std::size_t n);

// Tiện ích khớp tên cũ: dotProduct_seq(vec1, vec2). Yêu cầu a.size() == b.size().
double dotProduct_seq(const std::vector<double>& a, const std::vector<double>& b);

// [1] OpenMP parallel for + reduction(+:sum).
double dot_product_omp_reduction(const double* a, const double* b, std::size_t n);

// [2] OpenMP parallel for simd + reduction.
double dot_product_omp_simd(const double* a, const double* b, std::size_t n);

// [3] Chia block cho các thread, mỗi block tính tổng riêng (SIMD) rồi gộp.
//     block = 0: dùng 2048 phần tử mỗi block như mã cũ.
//     Lịch chia block lấy từ thiết lập runtime của OpenMP (OMP_SCHEDULE).
double dot_product_omp_block_simd(const double* a, const double* b, std::size_t n, std::size_t block = 0);

// [4] (tùy chọn) Biến thể chính xác hơn: cộng bù (Kahan/Neumaier) hoặc cộng theo cặp (pairwise),
//     dùng để phân tích sai số làm tròn khi song song. TODO(nhóm quyết định có làm không).
double dot_product_compensated(const double* a, const double* b, std::size_t n);

} // namespace dot
