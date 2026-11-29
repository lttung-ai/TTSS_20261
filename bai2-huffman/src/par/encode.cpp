#include "par/encode.hpp"
#include <stdexcept>

namespace huf {
void encode_chunks(const uint8_t*, uint64_t, const Options&, const CanonicalCode&,
                   const std::vector<uint64_t>&, std::vector<uint8_t>&) {
    throw std::runtime_error("encode_chunks: chưa cài đặt");
}
} // namespace huf
