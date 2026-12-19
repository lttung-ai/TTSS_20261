#include "par/histogram.hpp"
#include <cstddef>
#include <omp.h>
#include <vector>

namespace huf {

namespace {
// Căn hàng để các histogram riêng không dùng chung dòng cache 64 byte.
struct alignas(64) ThreadHistogram {
    Freq counts{};
};
} // namespace

Freq histogram_atomic(const uint8_t* data, uint64_t n, int threads) {
    Freq counts{};
    if (n == 0) return counts;

    const int thread_count = threads > 0 ? threads : omp_get_max_threads();
    #pragma omp parallel for num_threads(thread_count) schedule(static)
    for (uint64_t i = 0; i < n; ++i) {
        const uint8_t byte = data[i];
        #pragma omp atomic update
        ++counts[byte];
    }
    return counts;
}

Freq histogram_local(const uint8_t* data, uint64_t n, int threads) {
    Freq counts{};
    if (n == 0) return counts;

    const int thread_count = threads > 0 ? threads : omp_get_max_threads();
    std::vector<ThreadHistogram> partials(static_cast<std::size_t>(thread_count));

    #pragma omp parallel num_threads(thread_count)
    {
        Freq& local = partials[omp_get_thread_num()].counts;
        #pragma omp for schedule(static) nowait
        for (uint64_t i = 0; i < n; ++i) {
            ++local[data[i]];
        }
    }

    // Tất cả luồng đã đếm xong. Mảng của luồng không được tạo vẫn chứa toàn số 0.
    for (const ThreadHistogram& partial : partials) {
        for (std::size_t byte = 0; byte < counts.size(); ++byte) {
            counts[byte] += partial.counts[byte];
        }
    }
    return counts;
}

} // namespace huf
