#pragma once
// Dựng mã Huffman chuẩn tắc (T1-05, TV1). Quy tắc phá hòa và giới hạn độ dài: docs/02_format_spec.md §3–4.
#include <array>
#include <cstdint>

namespace huf {

using Freq = std::array<uint64_t, 256>;
using CodeLens = std::array<uint8_t, 256>;

struct CanonicalCode {
    CodeLens len{};                        // độ dài mã từng ký hiệu (0 = không dùng)
    std::array<uint32_t, 256> code{};      // mã (căn phải, `len` bit thấp)
};

// TODO(TV1): đếm tần suất tuần tự (bản tham chiếu để so với histogram song song).
Freq count_frequencies_seq(const uint8_t* data, uint64_t n);

// TODO(TV1): dựng độ dài mã từ tần suất, giới hạn <= max_len, tất định (quy tắc phá hòa trong spec).
CodeLens build_code_lengths(const Freq& freq, int max_len);

// TODO(TV1): gán mã chuẩn tắc từ độ dài mã.
CanonicalCode assign_canonical(const CodeLens& len);

} // namespace huf
