#pragma once
#include "options.hpp"
#include "timer.hpp"
#include <cstdint>
#include <vector>

namespace huf {
// TODO(TV2): ghép các pha song song: histogram -> dựng mã (tuần tự) -> kích thước chunk -> prefix sum -> mã hóa.
void compress_par(const std::vector<uint8_t>& in, const Options& opt, std::vector<uint8_t>& out, PhaseTimes& t);
void decompress_par(const std::vector<uint8_t>& in, const Options& opt, std::vector<uint8_t>& out, PhaseTimes& t);
} // namespace huf
