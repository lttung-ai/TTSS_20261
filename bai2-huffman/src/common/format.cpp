#include "common/format.hpp"
#include <stdexcept>

namespace huf {

std::vector<uint8_t> serialize_header(const Header&) {
    // TODO(TV1): ghi các trường theo docs/02_format_spec.md §2, tính header_crc32.
    throw std::runtime_error("serialize_header: chưa cài đặt");
}

size_t parse_header(const uint8_t*, size_t, Header&) {
    // TODO(TV1): đọc và kiểm tra theo docs/02_format_spec.md §6 (magic, version, CRC, Kraft, offset...).
    throw std::runtime_error("parse_header: chưa cài đặt");
}

} // namespace huf
