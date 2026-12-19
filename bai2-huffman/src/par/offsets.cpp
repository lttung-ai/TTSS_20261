#include "par/offsets.hpp"
#include "par/schedule.hpp"

#include <algorithm>
#include <cstddef>
#include <limits>
#include <omp.h>
#include <stdexcept>

namespace huf {

std::vector<uint64_t> chunk_bit_sizes(const uint8_t* data, uint64_t n, uint32_t chunk,
                                     const CodeLens& len, int threads, std::string_view schedule) {
    ScopedChunkSchedule chunk_schedule(schedule);
    if (n == 0) return {};
    if (chunk == 0 || data == nullptr) {
        throw std::invalid_argument("chunk_bit_sizes: dữ liệu hoặc kích thước chunk không hợp lệ");
    }
    if (n > std::numeric_limits<std::size_t>::max()) {
        throw std::length_error("chunk_bit_sizes: dữ liệu vượt giới hạn vùng nhớ");
    }

    const uint64_t num_chunks = n / chunk + (n % chunk != 0);
    std::vector<uint64_t> sizes(static_cast<std::size_t>(num_chunks));
    const int thread_count = threads > 0 ? threads : omp_get_max_threads();
    #pragma omp parallel for if(num_chunks > 1) num_threads(thread_count) schedule(runtime)
    for (uint64_t i = 0; i < num_chunks; ++i) {
        const uint64_t start = i * chunk;
        const uint64_t end = start + std::min<uint64_t>(chunk, n - start);
        uint64_t bits = 0;
        for (uint64_t pos = start; pos < end; ++pos) {
            bits += len[data[pos]];
        }
        sizes[i] = bits;
    }
    return sizes;
}

std::vector<uint64_t> exclusive_prefix_sum(const std::vector<uint64_t>& sizes, bool pad,
                                          uint64_t& total_bits) {
    std::vector<uint64_t> offsets(sizes.size());
    uint64_t offset = 0;
    const uint64_t max_bits = std::numeric_limits<uint64_t>::max();
    // Chỉ duyệt một lần qua mảng kích thước chunk, sau pha tính bit song song.
    for (std::size_t i = 0; i < sizes.size(); ++i) {
        const uint64_t bits = sizes[i];
        const uint64_t padding = pad ? (8 - bits % 8) % 8 : 0;
        if (padding > max_bits - bits || bits + padding > max_bits - offset) {
            throw std::overflow_error("exclusive_prefix_sum: tổng số bit vượt giới hạn 64 bit");
        }
        offsets[i] = offset;
        offset += bits + padding;
    }
    total_bits = offset;
    return offsets;
}

} // namespace huf
