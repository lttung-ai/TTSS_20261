#pragma once
// Kích thước bit từng chunk và prefix sum bit offset (T2-04, TV2).
#include "common/canonical.hpp"
#include <cstdint>
#include <vector>

namespace huf {
// TODO(TV2): số bit mã của từng chunk (song song). pad=true: làm tròn mỗi chunk lên bội của 8 bit khi tính offset.
std::vector<uint64_t> chunk_bit_sizes(const uint8_t* data, uint64_t n, uint32_t chunk, const CodeLens& len, int threads);
// TODO(TV2): offset đầu mỗi chunk (exclusive prefix sum); trả về tổng bit qua `total_bits`.
std::vector<uint64_t> exclusive_prefix_sum(const std::vector<uint64_t>& sizes, bool pad, uint64_t& total_bits);
} // namespace huf
