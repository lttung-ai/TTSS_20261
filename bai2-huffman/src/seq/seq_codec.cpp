#include "seq/seq_codec.hpp"
#include <stdexcept>

namespace huf {

void compress_seq(const std::vector<uint8_t>&, const Options&, std::vector<uint8_t>&, PhaseTimes&) {
    throw std::runtime_error("compress_seq: chưa cài đặt");
}

void decompress_seq(const std::vector<uint8_t>&, const Options&, std::vector<uint8_t>&, PhaseTimes&) {
    throw std::runtime_error("decompress_seq: chưa cài đặt");
}

} // namespace huf
