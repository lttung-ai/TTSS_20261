#include "par/decode.hpp"
#include <stdexcept>

namespace huf {
void decode_chunks(const uint8_t*, uint64_t, const Header&, const DecodeTable&, const Options&, std::vector<uint8_t>&) {
    throw std::runtime_error("decode_chunks: chưa cài đặt");
}
} // namespace huf
