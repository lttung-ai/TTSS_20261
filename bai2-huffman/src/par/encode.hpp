#pragma once
// Mã hóa song song: ghi vào buffer theo bit offset (T2-05, TV2).
#include "options.hpp"
#include "common/canonical.hpp"
#include <cstdint>
#include <vector>

namespace huf {
// TODO(TV2): mỗi chunk ghi vào vùng bit riêng theo offset; xử lý byte biên (pad hoặc atomic OR) theo opt.boundary.
void encode_chunks(const uint8_t* data, uint64_t n, const Options& opt, const CanonicalCode& cc,
                   const std::vector<uint64_t>& offsets, std::vector<uint8_t>& payload);
} // namespace huf
