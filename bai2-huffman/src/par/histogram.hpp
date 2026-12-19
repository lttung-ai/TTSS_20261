#pragma once
// Histogram song song (T2-02/T2-03, TV2): hai phương án để so sánh.
#include "common/canonical.hpp"
#include <cstdint>

namespace huf {
// threads = 0 dùng số luồng mặc định của OpenMP. n = 0 cho phép data = nullptr.
// Phương án A — cập nhật atomic vào mảng 256 dùng chung.
Freq histogram_atomic(const uint8_t* data, uint64_t n, int threads);
// Phương án B — mỗi luồng đếm riêng, sau đó cộng các mảng đếm.
Freq histogram_local(const uint8_t* data, uint64_t n, int threads);
} // namespace huf
