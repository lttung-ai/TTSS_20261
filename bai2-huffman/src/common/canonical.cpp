#include "common/canonical.hpp"
#include <stdexcept>

namespace huf {

Freq count_frequencies_seq(const uint8_t* data, uint64_t n) {
    Freq counts{};
    for (uint64_t i = 0; i < n; ++i) {
        ++counts[data[i]];
    }
    return counts;
}

CodeLens build_code_lengths(const Freq&, int) {
    throw std::runtime_error("build_code_lengths: chưa cài đặt");
}

CanonicalCode assign_canonical(const CodeLens&) {
    throw std::runtime_error("assign_canonical: chưa cài đặt");
}

} // namespace huf
