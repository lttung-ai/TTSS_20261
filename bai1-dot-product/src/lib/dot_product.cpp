#include "lib/dot_product.h"
#include <algorithm>
#include <stdexcept>

namespace dot {

double dot_product_seq(const double* a, const double* b, std::size_t n) {
    double result = 0.0;
    for (std::size_t i = 0; i < n; ++i) {
        result += a[i] * b[i];
    }
    return result;
}

double dotProduct_seq(const std::vector<double>& a, const std::vector<double>& b) {
    if (a.size() != b.size()) throw std::invalid_argument("dotProduct_seq: hai vector khác kích thước");
    return dot_product_seq(a.data(), b.data(), a.size());
}

double dot_product_omp_reduction(const double* a, const double* b, std::size_t n) {
    double result = 0.0;
    #pragma omp parallel for schedule(static) reduction(+:result)
    for (std::size_t i = 0; i < n; ++i) {
        result += a[i] * b[i];
    }
    return result;
}

double dot_product_omp_simd(const double* a, const double* b, std::size_t n) {
    double result = 0.0;
    #pragma omp parallel for simd schedule(static) reduction(+:result)
    for (std::size_t i = 0; i < n; ++i) {
        result += a[i] * b[i];
    }
    return result;
}

double dot_product_omp_block_simd(const double* a, const double* b, std::size_t n, std::size_t block) {
    constexpr std::size_t default_block = 2048;
    if (block == 0) block = default_block;
    const std::size_t num_blocks = n / block + (n % block != 0);

    double result = 0.0;
    #pragma omp parallel for schedule(static) reduction(+:result)
    for (std::size_t block_index = 0; block_index < num_blocks; ++block_index) {
        const std::size_t start = block_index * block;
        const std::size_t end = start + std::min(block, n - start);
        double local_sum = 0.0;
        #pragma omp simd reduction(+:local_sum)
        for (std::size_t i = start; i < end; ++i) {
            local_sum += a[i] * b[i];
        }
        result += local_sum;
    }
    return result;
}

double dot_product_compensated(const double*, const double*, std::size_t) {
    throw std::runtime_error("dot_product_compensated: chưa cài đặt");
}

} // namespace dot
