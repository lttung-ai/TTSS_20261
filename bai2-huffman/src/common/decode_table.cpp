#include "common/decode_table.hpp"
#include <stdexcept>

namespace huf {

DecodeTable build_decode_table(const CanonicalCode&) {
    throw std::runtime_error("build_decode_table: chưa cài đặt");
}

} // namespace huf
