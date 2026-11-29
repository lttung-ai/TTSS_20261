#include "lib/dot_product.h"
#include <stdexcept>

namespace dot {

// Mỗi hàm dưới đây là khung: nhóm cài đặt (hoặc đưa mã đã có từ lib/dot_product.cpp vào) rồi xóa dòng throw.
// Chú ý khi đưa mã cũ vào: bỏ phụ thuộc windows.h; kiểu kích thước dùng size_t thay vì int (n lớn > 2^31).

double dot_product_seq(const double*, const double*, std::size_t) {
    throw std::runtime_error("dot_product_seq: chưa cài đặt");
}

double dotProduct_seq(const std::vector<double>& a, const std::vector<double>& b) {
    if (a.size() != b.size()) throw std::invalid_argument("dotProduct_seq: hai vector khác kích thước");
    return dot_product_seq(a.data(), b.data(), a.size());
}

double dot_product_omp_reduction(const double*, const double*, std::size_t) {
    throw std::runtime_error("dot_product_omp_reduction: chưa cài đặt");
}

double dot_product_omp_simd(const double*, const double*, std::size_t) {
    throw std::runtime_error("dot_product_omp_simd: chưa cài đặt");
}

double dot_product_omp_block_simd(const double*, const double*, std::size_t, std::size_t) {
    throw std::runtime_error("dot_product_omp_block_simd: chưa cài đặt");
}

double dot_product_compensated(const double*, const double*, std::size_t) {
    throw std::runtime_error("dot_product_compensated: chưa cài đặt");
}

} // namespace dot
