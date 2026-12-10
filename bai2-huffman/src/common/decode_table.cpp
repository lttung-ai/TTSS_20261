#include "common/decode_table.hpp"
#include "common/format.hpp"

#include <algorithm>
#include <stdexcept>

namespace huf {

DecodeTable build_decode_table(const CanonicalCode& cc) {
    DecodeTable table;
    const auto max_len = *std::max_element(cc.len.begin(), cc.len.end());
    if (max_len == 0) return table;
    if (max_len > kMaxCodeLen) throw std::runtime_error("bảng tra: mã Huffman quá dài");

    table.max_len = max_len;
    table.entries.resize(std::size_t{1} << max_len);
    unsigned symbols = 0;
    for (std::size_t symbol = 0; symbol < cc.len.size(); ++symbol) {
        const auto length = cc.len[symbol];
        if (length == 0) continue;
        ++symbols;
        if (cc.code[symbol] >= (uint32_t{1} << length)) {
            throw std::runtime_error("bảng tra: mã vượt độ dài đã khai báo");
        }

        const int suffix_bits = max_len - length;
        auto begin = table.entries.begin() + (cc.code[symbol] << suffix_bits);
        auto end = begin + (std::size_t{1} << suffix_bits);
        if (std::any_of(begin, end, [](uint16_t entry) { return entry != 0; })) {
            throw std::runtime_error("bảng tra: hai mã Huffman trùng tiền tố");
        }
        const auto entry = static_cast<uint16_t>((length << 8) | symbol);
        std::fill(begin, end, entry);
    }

    if (symbols == 1) {
        if (max_len != 1 || table.entries.front() == 0) {
            throw std::runtime_error("bảng tra: một ký hiệu phải dùng mã 0 dài 1 bit");
        }
    } else if (std::find(table.entries.begin(), table.entries.end(), 0) != table.entries.end()) {
        throw std::runtime_error("bảng tra: bộ mã Huffman không đầy đủ");
    }
    return table;
}

} // namespace huf
