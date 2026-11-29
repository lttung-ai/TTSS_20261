#include "par/par_codec.hpp"
#include <stdexcept>

namespace huf {
void compress_par(const std::vector<uint8_t>&, const Options&, std::vector<uint8_t>&, PhaseTimes&) {
    throw std::runtime_error("compress_par: chưa cài đặt");
}
void decompress_par(const std::vector<uint8_t>&, const Options&, std::vector<uint8_t>&, PhaseTimes&) {
    throw std::runtime_error("decompress_par: chưa cài đặt");
}
} // namespace huf
