#pragma once
// Bảng tra giải mã dùng chung cho bản tuần tự và song song (T1-17, TV1).
#include "common/canonical.hpp"
#include <cstdint>
#include <vector>

namespace huf {

struct DecodeTable {
    int max_len = 0;
    // TODO(TV1): thiết kế (ví dụ bảng 2^max_len phần tử: {ký hiệu, độ dài}) — chỉ đọc khi giải mã song song nên an toàn đa luồng.
    std::vector<uint16_t> entries;
};

// TODO(TV1): dựng bảng từ mã chuẩn tắc.
DecodeTable build_decode_table(const CanonicalCode& cc);

} // namespace huf
