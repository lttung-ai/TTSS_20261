#pragma once
// Định dạng file nén — xem docs/02_format_spec.md (nguồn chân lý).
#include <array>
#include <cstdint>
#include <cstddef>
#include <iosfwd>
#include <vector>

namespace huf {

constexpr char     kMagic[4]  = {'H', 'U', 'F', 'P'};
constexpr uint8_t  kVersion   = 1;
constexpr int      kMaxCodeLen = 15;

struct Header {
    uint8_t  version = kVersion;
    uint8_t  flags = 0;                 // bit0: 0 = pad, 1 = pack
    uint64_t original_size = 0;
    uint32_t chunk_size = 0;
    uint64_t num_chunks = 0;
    uint64_t payload_bits = 0;
    uint8_t  max_code_len = 0;
    std::array<uint8_t, 256> code_len{};      // 0 = ký hiệu không xuất hiện
    std::vector<uint64_t> chunk_bit_offset;   // kích thước = num_chunks
};

// Header theo docs/02_format_spec.md (little-endian, có CRC-32). parse_header ném std::runtime_error
// với thông điệp rõ ràng khi file hỏng (Q13).
// CRC-32 (đa thức IEEE 0xEDB88320). Kiểm: crc32("123456789") = 0xCBF43926.
uint32_t crc32(const uint8_t* data, size_t n);

// Số byte cố định đứng trước mảng offset (magic ... code_len[256]).
constexpr size_t kHeaderFixedBytes = 293;

std::vector<uint8_t> serialize_header(const Header& h);
// Đọc header từ buf[0..n); trả về số byte header đã dùng. Ném std::runtime_error nếu không hợp lệ.
size_t parse_header(const uint8_t* buf, size_t n, Header& out);

} // namespace huf
