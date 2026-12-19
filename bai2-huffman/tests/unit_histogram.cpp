#include "common/canonical.hpp"
#include "par/histogram.hpp"

#include <cstdint>
#include <iostream>
#include <vector>

namespace {

bool check(const char* name, const std::vector<uint8_t>& data, const huf::Freq& expected) {
    const auto sequential = huf::count_frequencies_seq(data.data(), data.size());
    if (sequential != expected) {
        std::cerr << name << ": incorrect sequential histogram\n";
        return false;
    }
    for (int threads : {1, 2, 4, 8}) {
        const auto atomic = huf::histogram_atomic(data.data(), data.size(), threads);
        const auto local = huf::histogram_local(data.data(), data.size(), threads);
        if (atomic != sequential || local != sequential) {
            std::cerr << name << ": histogram mismatch with " << threads << " threads\n";
            return false;
        }
    }
    return true;
}

} // namespace

int main() {
    const uint64_t repeats = 1024;
    huf::Freq uniform_expected{};
    uniform_expected.fill(repeats);
    std::vector<uint8_t> uniform(repeats * uniform_expected.size());
    for (std::size_t i = 0; i < uniform.size(); ++i) {
        uniform[i] = static_cast<uint8_t>(i % uniform_expected.size());
    }

    std::vector<uint8_t> skewed(262147, 7);
    skewed.front() = 0;
    skewed.back() = 255;
    huf::Freq skewed_expected{};
    skewed_expected[0] = 1;
    skewed_expected[7] = skewed.size() - 2;
    skewed_expected[255] = 1;

    huf::Freq tiny_expected{};
    tiny_expected[0] = 1;
    tiny_expected[255] = 2;

    huf::Freq one_expected{};
    one_expected[255] = 1;
    return check("empty", {}, {})
        && check("one byte", {255}, one_expected)
        && check("tiny", {255, 0, 255}, tiny_expected)
        && check("uniform", uniform, uniform_expected)
        && check("skewed", skewed, skewed_expected) ? 0 : 1;
}
