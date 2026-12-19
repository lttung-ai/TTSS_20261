#pragma once
// Giải nén song song theo chunk dùng bit offset trong header (T2-06, TV2; dùng DecodeTable của T1-17).
#include "options.hpp"
#include "common/decode_table.hpp"
#include "common/format.hpp"
#include <cstdint>
#include <vector>

namespace huf {
// Giải mã mỗi chunk vào vùng đầu ra riêng theo thông tin trong header.
// Dữ liệu hỏng ném runtime_error và giữ nguyên out.
void decode_chunks(const uint8_t* payload, uint64_t payload_size, const Header& h, const DecodeTable& tab,
                   const Options& opt, std::vector<uint8_t>& out);
} // namespace huf
