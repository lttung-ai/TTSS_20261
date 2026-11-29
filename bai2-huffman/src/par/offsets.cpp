#include "par/offsets.hpp"
#include <stdexcept>

namespace huf {
std::vector<uint64_t> chunk_bit_sizes(const uint8_t*, uint64_t, uint32_t, const CodeLens&, int) {
    throw std::runtime_error("chunk_bit_sizes: chưa cài đặt");
}
std::vector<uint64_t> exclusive_prefix_sum(const std::vector<uint64_t>&, bool, uint64_t&) {
    throw std::runtime_error("exclusive_prefix_sum: chưa cài đặt");
}
} // namespace huf
