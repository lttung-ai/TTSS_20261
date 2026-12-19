#pragma once
// Mã hóa song song: ghi vào buffer theo bit offset (T2-05, TV2).
#include "options.hpp"
#include "common/canonical.hpp"
#include <cstdint>
#include <vector>

namespace huf {
// Mã hóa MSB trước theo offset bit do T2-04 tính ở chế độ pad.
// Mỗi chunk ghi vào vùng byte riêng, đệm 0 ở cuối. Kết quả thay thế payload khi thành công.
void encode_chunks(const uint8_t* data, uint64_t n, const Options& opt, const CanonicalCode& cc,
                   const std::vector<uint64_t>& offsets, std::vector<uint8_t>& payload);
} // namespace huf
