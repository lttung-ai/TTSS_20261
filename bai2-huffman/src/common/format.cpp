#include "common/format.hpp"

#include <algorithm>
#include <cstring>
#include <stdexcept>
#include <string>

namespace huf {

// ---------------- CRC-32 (bảng 256 phần tử, tính một lần) ----------------
static const uint32_t* crc_table() {
    static uint32_t table[256];
    static bool ready = false;
    if (!ready) {
        for (uint32_t i = 0; i < 256; ++i) {
            uint32_t c = i;
            for (int k = 0; k < 8; ++k) c = (c & 1) ? (0xEDB88320u ^ (c >> 1)) : (c >> 1);
            table[i] = c;
        }
        ready = true;
    }
    return table;
}

uint32_t crc32(const uint8_t* data, size_t n) {
    const uint32_t* t = crc_table();
    uint32_t c = 0xFFFFFFFFu;
    for (size_t i = 0; i < n; ++i) c = t[(c ^ data[i]) & 0xFF] ^ (c >> 8);
    return c ^ 0xFFFFFFFFu;
}

// ---------------- đọc/ghi số little-endian ----------------
static void put_u16(uint8_t* p, uint16_t v) { for (int i = 0; i < 2; ++i) p[i] = static_cast<uint8_t>(v >> (8 * i)); }
static void put_u32(uint8_t* p, uint32_t v) { for (int i = 0; i < 4; ++i) p[i] = static_cast<uint8_t>(v >> (8 * i)); }
static void put_u64(uint8_t* p, uint64_t v) { for (int i = 0; i < 8; ++i) p[i] = static_cast<uint8_t>(v >> (8 * i)); }
static uint16_t get_u16(const uint8_t* p) { return static_cast<uint16_t>(p[0] | (p[1] << 8)); }
static uint32_t get_u32(const uint8_t* p) { uint32_t v = 0; for (int i = 3; i >= 0; --i) v = (v << 8) | p[i]; return v; }
static uint64_t get_u64(const uint8_t* p) { uint64_t v = 0; for (int i = 7; i >= 0; --i) v = (v << 8) | p[i]; return v; }

// Bố cục (docs/02_format_spec.md mục 2):
//  0 magic[4] | 4 version | 5 flags | 6 reserved(2) | 8 original_size(8) | 16 chunk_size(4) | 20 num_chunks(8)
//  28 payload_bits(8) | 36 max_code_len | 37 code_len[256] | 293 chunk_bit_offset[num_chunks] (8 byte mỗi phần tử) | crc32(4)

std::vector<uint8_t> serialize_header(const Header& h) {
    if (h.chunk_bit_offset.size() != h.num_chunks)
        throw std::runtime_error("serialize_header: số offset không khớp num_chunks");
    const size_t size = kHeaderFixedBytes + 8 * static_cast<size_t>(h.num_chunks) + 4;
    std::vector<uint8_t> b(size, 0);
    std::memcpy(b.data(), kMagic, 4);
    b[4] = h.version;
    b[5] = h.flags;
    put_u16(&b[6], 0);
    put_u64(&b[8], h.original_size);
    put_u32(&b[16], h.chunk_size);
    put_u64(&b[20], h.num_chunks);
    put_u64(&b[28], h.payload_bits);
    b[36] = h.max_code_len;
    for (int i = 0; i < 256; ++i) b[37 + i] = h.code_len[i];
    for (uint64_t i = 0; i < h.num_chunks; ++i) put_u64(&b[kHeaderFixedBytes + 8 * i], h.chunk_bit_offset[i]);
    put_u32(&b[size - 4], crc32(b.data(), size - 4));
    return b;
}

size_t parse_header(const uint8_t* buf, size_t n, Header& h) {
    auto fail = [](const std::string& m) { throw std::runtime_error("file nén không hợp lệ: " + m); };

    if (n < kHeaderFixedBytes + 4) fail("quá ngắn so với phần header");
    if (std::memcmp(buf, kMagic, 4) != 0) fail("sai magic (không phải file HUFP)");
    if (buf[4] != kVersion) fail("phiên bản không được hỗ trợ");
    if (get_u16(buf + 6) != 0) fail("trường reserved khác 0");
    const uint8_t flags = buf[5];
    if (flags & ~1u) fail("flags chứa bit không hợp lệ");
    if (flags & 1u) fail("chế độ pack chưa được hỗ trợ (chỉ có pad)");

    const uint64_t original_size = get_u64(buf + 8);
    const uint32_t chunk_size = get_u32(buf + 16);
    const uint64_t num_chunks = get_u64(buf + 20);
    const uint64_t payload_bits = get_u64(buf + 28);
    const uint8_t max_code_len = buf[36];

    // số chunk phải khớp với số byte còn lại trước khi cấp phát
    if (num_chunks > (n - (kHeaderFixedBytes + 4)) / 8) fail("num_chunks lớn hơn kích thước file");
    const size_t hdr_size = kHeaderFixedBytes + 8 * static_cast<size_t>(num_chunks) + 4;

    // CRC
    if (get_u32(buf + hdr_size - 4) != crc32(buf, hdr_size - 4)) fail("CRC header sai (header bị hỏng)");

    // độ dài mã + Kraft
    if (max_code_len > kMaxCodeLen) fail("max_code_len vượt giới hạn 15");
    uint64_t kraft = 0; int symbols = 0; int real_max = 0; int only_len = 0;
    std::array<uint8_t, 256> len{};
    for (int i = 0; i < 256; ++i) {
        len[i] = buf[37 + i];
        if (len[i] == 0) continue;
        if (len[i] > max_code_len) fail("có độ dài mã lớn hơn max_code_len");
        kraft += 1ull << (kMaxCodeLen - len[i]);
        ++symbols; real_max = std::max<int>(real_max, len[i]); only_len = len[i];
    }
    if (kraft > (1ull << kMaxCodeLen)) fail("độ dài mã vi phạm bất đẳng thức Kraft");
    if (symbols >= 2 && kraft != (1ull << kMaxCodeLen)) fail("bộ mã không đầy (Kraft khác 1)");
    if (symbols == 1 && only_len != 1) fail("chỉ một ký hiệu nhưng độ dài mã khác 1");
    if (symbols == 0 && original_size != 0) fail("không có mã nào nhưng dữ liệu gốc khác rỗng");
    if (real_max != max_code_len) fail("max_code_len không khớp độ dài mã thực tế");

    // số chunk
    if (original_size == 0) {
        if (num_chunks != 0) fail("file rỗng nhưng num_chunks khác 0");
    } else {
        if (chunk_size == 0) fail("chunk_size bằng 0");
        const uint64_t expect = (original_size + chunk_size - 1) / chunk_size;   // original_size < 2^64 - chunk: đủ cho dữ liệu thực tế
        if (num_chunks != expect) fail("num_chunks không khớp original_size / chunk_size");
    }

    // offset: bắt đầu từ 0, không giảm, bội của 8 (chế độ pad), nằm trong payload
    const uint64_t payload_size = n - hdr_size;
    if (payload_bits > payload_size * 8) fail("payload_bits lớn hơn dữ liệu thực có");
    std::vector<uint64_t> offs(static_cast<size_t>(num_chunks));
    uint64_t prev = 0;
    for (uint64_t i = 0; i < num_chunks; ++i) {
        const uint64_t o = get_u64(buf + kHeaderFixedBytes + 8 * i);
        if (i == 0 && o != 0) fail("offset chunk đầu khác 0");
        if (o < prev) fail("offset chunk giảm dần");
        if (o % 8 != 0) fail("offset chunk không là bội của 8 (chế độ pad)");
        if (o / 8 > payload_size) fail("offset chunk vượt quá payload");
        offs[static_cast<size_t>(i)] = prev = o;
    }

    h.version = buf[4]; h.flags = flags; h.original_size = original_size; h.chunk_size = chunk_size;
    h.num_chunks = num_chunks; h.payload_bits = payload_bits; h.max_code_len = max_code_len;
    h.code_len = len; h.chunk_bit_offset = std::move(offs);
    return hdr_size;
}

} // namespace huf
