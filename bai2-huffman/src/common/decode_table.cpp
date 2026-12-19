#include "common/decode_table.hpp"
#include "common/format.hpp"   // kMaxCodeLen

#include <stdexcept>
#include <string>

namespace huf {

DecodeTable build_decode_table(const CanonicalCode& cc) {
    DecodeTable tab;
    int max_len = 0;
    for (int s = 0; s < 256; ++s) {
        if (cc.len[s] > kMaxCodeLen)
            throw std::runtime_error("build_decode_table: do dai ma " + std::to_string(cc.len[s]) + " > " + std::to_string(kMaxCodeLen));
        if (cc.len[s] > max_len) max_len = cc.len[s];
    }
    tab.max_len = max_len;
    if (max_len == 0) return tab;                       // file rỗng: không có ký hiệu nào

    tab.entries.assign(static_cast<size_t>(1) << max_len, 0);
    for (int s = 0; s < 256; ++s) {
        const int L = cc.len[s];
        if (L == 0) continue;
        const uint32_t c = cc.code[s];
        if (c >> L) throw std::runtime_error("build_decode_table: ma cua ky hieu " + std::to_string(s) + " dai hon do dai khai bao");
        const size_t first = static_cast<size_t>(c) << (max_len - L);   // mọi cửa sổ bắt đầu bằng mã này
        const size_t count = static_cast<size_t>(1) << (max_len - L);
        const uint16_t e = static_cast<uint16_t>((L << 8) | s);
        for (size_t i = first; i < first + count; ++i) {
            if (tab.entries[i] != 0) throw std::runtime_error("build_decode_table: hai ma chong nhau (vi pham Kraft)");
            tab.entries[i] = e;
        }
    }
    return tab;
}

} // namespace huf
