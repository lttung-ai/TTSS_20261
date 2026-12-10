#pragma once
// Kích thước bit từng chunk và prefix sum bit offset (T2-04, TV2).
#include "common/canonical.hpp"
#include <cstdint>
#include <string_view>
#include <vector>

namespace huf {
// Tính số bit hữu ích của từng chunk bằng OpenMP. Dữ liệu rỗng cho kết quả rỗng.
std::vector<uint64_t> chunk_bit_sizes(const uint8_t* data, uint64_t n, uint32_t chunk, const CodeLens& len,
                                     int threads, std::string_view schedule = "static");
// Trả về offset bit đầu từng chunk. Khi pad=true, làm tròn kích thước của mỗi chunk lên bội của 8.
// total_bits là số bit cần lưu (gồm cả đệm); trường payload_bits của header dùng tổng sizes.
std::vector<uint64_t> exclusive_prefix_sum(const std::vector<uint64_t>& sizes, bool pad, uint64_t& total_bits);
} // namespace huf
