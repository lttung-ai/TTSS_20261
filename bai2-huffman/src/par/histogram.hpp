#pragma once
// Histogram song song (T2-02/T2-03, TV2): hai phương án để so sánh.
#include "common/canonical.hpp"
#include <cstdint>

namespace huf {
// TODO(TV2): phương án A — cập nhật atomic vào mảng 256 dùng chung.
Freq histogram_atomic(const uint8_t* data, uint64_t n, int threads);
// TODO(TV2): phương án B — histogram cục bộ từng thread rồi reduction (chú ý false sharing).
Freq histogram_local(const uint8_t* data, uint64_t n, int threads);
} // namespace huf
