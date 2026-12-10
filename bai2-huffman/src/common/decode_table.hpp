#pragma once
// Bảng tra giải mã dùng chung cho bản tuần tự và song song (T1-17, TV1).
#include "common/canonical.hpp"
#include <cstdint>
#include <vector>

namespace huf {

struct DecodeTable {
    int max_len = 0;
    // Chỉ số là tiền tố max_len bit. Byte cao chứa độ dài mã, byte thấp chứa ký hiệu.
    // Giá trị 0 đánh dấu một tiền tố không được gán mã.
    std::vector<uint16_t> entries;
};

DecodeTable build_decode_table(const CanonicalCode& cc);

} // namespace huf
