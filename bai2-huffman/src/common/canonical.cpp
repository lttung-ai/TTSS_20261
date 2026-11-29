#include "common/canonical.hpp"
#include <stdexcept>

namespace huf {

Freq count_frequencies_seq(const uint8_t*, uint64_t) {
    throw std::runtime_error("count_frequencies_seq: chưa cài đặt");
}

CodeLens build_code_lengths(const Freq&, int) {
    throw std::runtime_error("build_code_lengths: chưa cài đặt");
}

CanonicalCode assign_canonical(const CodeLens&) {
    throw std::runtime_error("assign_canonical: chưa cài đặt");
}

} // namespace huf
