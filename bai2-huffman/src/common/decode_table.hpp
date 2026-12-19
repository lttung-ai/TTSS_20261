#pragma once
// Bảng tra giải mã canonical Huffman, dùng chung cho bản tuần tự và song song (T1-17, TV1).
//
// Cách dùng khi giải mã (bit trong dòng nén ghi MSB trước, xem docs/02_format_spec.md §1):
//   1. lấy `max_len` bit tiếp theo của dòng nén làm số nguyên `window` (bit đầu tiên là bit cao nhất);
//      nếu gần cuối dòng bit thì bù bit 0 vào cho đủ (dùng peek_bits bên dưới).
//   2. e = tab.entries[window]; e == 0  -> mã không hợp lệ (file hỏng): ném runtime_error.
//   3. ký hiệu = e & 0xFF, độ dài mã = e >> 8; tiến con trỏ bit thêm `độ dài mã` bit.
//
// Bảng chỉ đọc sau khi dựng nên dùng chung cho mọi thread, không cần khóa.
#include "common/canonical.hpp"
#include <cstdint>
#include <vector>

namespace huf {

struct DecodeTable {
    int max_len = 0;                 // độ dài mã lớn nhất; entries.size() == 1 << max_len (rỗng nếu không có ký hiệu)
    std::vector<uint16_t> entries;   // entry = (độ dài mã << 8) | ký hiệu; 0 = mã không hợp lệ (độ dài thật luôn >= 1)
};

// Dựng bảng từ mã chuẩn tắc. Ném std::runtime_error nếu độ dài > kMaxCodeLen (15),
// mã không vừa độ dài, hoặc hai mã chồng nhau (bất đẳng thức Kraft bị vi phạm).
// Mọi len = 0 (file rỗng) cho bảng rỗng (max_len = 0).
DecodeTable build_decode_table(const CanonicalCode& cc);

// Đọc `n` bit (0 <= n <= 24) bắt đầu ở vị trí bit `bit_pos` (MSB trước) trong buf[0..nbytes).
// Bit nằm ngoài buffer được coi là 0. Không bao giờ đọc ngoài buf.
inline uint32_t peek_bits(const uint8_t* buf, uint64_t nbytes, uint64_t bit_pos, int n) {
    uint64_t byte = bit_pos >> 3;
    unsigned shift = static_cast<unsigned>(bit_pos & 7);
    uint32_t v = 0;
    for (int i = 0; i < 4; ++i) {                       // 32 bit liên tiếp, bù 0 ngoài biên
        v <<= 8;
        if (byte + i < nbytes) v |= buf[byte + i];
    }
    // v chứa 32 bit bắt đầu ở bit_pos & ~7; bỏ `shift` bit đầu rồi lấy n bit cao nhất
    return n == 0 ? 0u : static_cast<uint32_t>((static_cast<uint64_t>(v) << shift) & 0xFFFFFFFFull) >> (32 - n);
}

} // namespace huf
