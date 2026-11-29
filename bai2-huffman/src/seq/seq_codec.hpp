#pragma once
#include "options.hpp"
#include "timer.hpp"
#include <cstdint>
#include <vector>

namespace huf {

// TODO(TV1, T1-05..T1-07): bản tuần tự; ghi thời gian từng pha vào `t`.
void compress_seq(const std::vector<uint8_t>& in, const Options& opt, std::vector<uint8_t>& out, PhaseTimes& t);
// Ném std::runtime_error khi dữ liệu nén hỏng (Q13).
void decompress_seq(const std::vector<uint8_t>& in, const Options& opt, std::vector<uint8_t>& out, PhaseTimes& t);

} // namespace huf
