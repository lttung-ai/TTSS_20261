#pragma once
#include "options.hpp"
#include "timer.hpp"
#include <cstdint>
#include <vector>

namespace huf {
// Đếm tần suất, dựng mã chuẩn tắc, tính offset và ghi từng chunk theo định dạng pad.
void compress_par(const std::vector<uint8_t>& in, const Options& opt, std::vector<uint8_t>& out, PhaseTimes& t);
void decompress_par(const std::vector<uint8_t>& in, const Options& opt, std::vector<uint8_t>& out, PhaseTimes& t);
} // namespace huf
