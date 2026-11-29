#include "par/histogram.hpp"
#include <stdexcept>

namespace huf {
Freq histogram_atomic(const uint8_t*, uint64_t, int) { throw std::runtime_error("histogram_atomic: chưa cài đặt"); }
Freq histogram_local(const uint8_t*, uint64_t, int)  { throw std::runtime_error("histogram_local: chưa cài đặt"); }
} // namespace huf
