#pragma once
// Giải nén song song theo chunk dùng bit offset trong header (T2-06, TV2; dùng DecodeTable của T1-17).
#include "options.hpp"
#include "common/decode_table.hpp"
#include "common/format.hpp"
#include <cstdint>
#include <vector>

namespace huf {
// TODO(TV2): mỗi chunk giải mã độc lập vào vùng đầu ra riêng; không đọc vượt payload; mã sai -> ném runtime_error.
void decode_chunks(const uint8_t* payload, uint64_t payload_size, const Header& h, const DecodeTable& tab,
                   const Options& opt, std::vector<uint8_t>& out);
} // namespace huf
