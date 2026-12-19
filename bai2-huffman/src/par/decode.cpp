#include "par/decode.hpp"
#include "par/schedule.hpp"

#include <algorithm>
#include <limits>
#include <omp.h>
#include <stdexcept>

namespace huf {
namespace {

// Trả số bit hữu ích. Chunk luôn có dữ liệu gốc, nên 0 biểu thị lỗi.
uint64_t decode_chunk(const uint8_t* payload, uint64_t begin, uint64_t end, bool packed,
                      const DecodeTable& table, uint8_t* output, uint64_t count) {
    const unsigned width = table.max_len;
    const uint32_t mask = (1u << width) - 1;
    uint64_t next = begin;
    uint32_t buffer = 0;
    unsigned buffered = 0;
    if (begin % 8 != 0) {
        // Chunk pack có thể bắt đầu và kết thúc giữa cùng một byte.
        const unsigned leading = 8 - begin % 8;
        buffered = static_cast<unsigned>(std::min<uint64_t>(leading, end - begin));
        buffer = (payload[begin / 8] >> (leading - buffered)) & ((1u << buffered) - 1);
        next += buffered;
    }

    for (uint64_t i = 0; i < count; ++i) {
        // Giữ lại bit chưa dùng và chỉ nạp thêm tới ranh giới chunk.
        while (buffered < width && next < end) {
            const unsigned take = static_cast<unsigned>(std::min<uint64_t>(8, end - next));
            buffer = (buffer << take) | (payload[next / 8] >> (8 - take));
            buffered += take;
            next += take;
        }
        // Bit 0 bổ sung chỉ dùng để tra bảng, không được tính là bit của mã.
        const uint32_t index = buffered >= width ? (buffer >> (buffered - width)) & mask
                                                 : (buffer << (width - buffered)) & mask;
        const uint16_t entry = table.entries[index];
        const unsigned length = entry >> 8;
        if (length == 0 || length > std::min(buffered, width)) return 0;
        output[i] = static_cast<uint8_t>(entry);
        buffered -= length;
    }

    const uint64_t bit = next - buffered;
    const uint64_t tail = end - bit;
    if (packed) {
        if (tail != 0) return 0;
    } else if (tail >= 8 || (tail != 0 && (payload[bit / 8] & ((1u << tail) - 1)) != 0)) {
        return 0;
    }
    return bit - begin;
}

} // namespace

void decode_chunks(const uint8_t* payload, uint64_t payload_size, const Header& h, const DecodeTable& tab,
                   const Options& opt, std::vector<uint8_t>& out) {
    ScopedChunkSchedule chunk_schedule(opt.schedule);
    if (h.version != kVersion || h.flags > 1) {
        throw std::runtime_error("decode_chunks: phiên bản hoặc cờ định dạng không hợp lệ");
    }
    if (h.original_size == 0) {
        if (h.num_chunks != 0 || !h.chunk_bit_offset.empty() || h.payload_bits != 0 || payload_size != 0 ||
            h.max_code_len != 0 || std::any_of(h.code_len.begin(), h.code_len.end(),
                                              [](uint8_t length) { return length != 0; })) {
            throw std::runtime_error("decode_chunks: header hoặc payload của file rỗng không hợp lệ");
        }
        out.clear();
        return;
    }

    const bool packed = h.flags == 1;
    const uint64_t useful_bytes = h.payload_bits / 8 + (h.payload_bits % 8 != 0);
    if (payload == nullptr || h.payload_bits < h.original_size || payload_size < useful_bytes ||
        (packed && payload_size != useful_bytes) ||
        payload_size > std::numeric_limits<std::size_t>::max() ||
        (!packed && payload_size > std::numeric_limits<uint64_t>::max() / 8)) {
        throw std::runtime_error("decode_chunks: kích thước payload không hợp lệ");
    }
    if (tab.max_len < 1 || tab.max_len > kMaxCodeLen || tab.max_len != h.max_code_len ||
        tab.entries.size() != (std::size_t{1} << tab.max_len)) {
        throw std::runtime_error("decode_chunks: bảng tra Huffman không hợp lệ");
    }

    const uint64_t chunk_size = h.chunk_size;
    if (chunk_size == 0) throw std::runtime_error("decode_chunks: kích thước chunk bằng 0");
    const uint64_t num_chunks = h.original_size / chunk_size + (h.original_size % chunk_size != 0);
    const auto& offsets = h.chunk_bit_offset;
    if (h.num_chunks != num_chunks || offsets.size() != num_chunks || offsets.front() != 0) {
        throw std::runtime_error("decode_chunks: số chunk hoặc offset đầu không hợp lệ");
    }

    // Offset pad tính cả bit đệm, còn payload_bits chỉ đếm bit hữu ích.
    const uint64_t end_bit = packed ? h.payload_bits : payload_size * 8;
    for (std::size_t i = 0; i < offsets.size(); ++i) {
        const uint64_t offset = offsets[i];
        if (offset >= end_bit || (!packed && offset % 8 != 0) || (i != 0 && offset <= offsets[i - 1])) {
            throw std::runtime_error("decode_chunks: offset chunk không hợp lệ");
        }
    }

    std::vector<uint8_t> decoded;
    if (h.original_size > decoded.max_size()) {
        throw std::runtime_error("decode_chunks: đầu ra vượt giới hạn vùng nhớ");
    }
    decoded.resize(static_cast<std::size_t>(h.original_size));
    uint64_t useful_bits = 0;
    bool valid = true;
    const int threads = opt.threads > 0 ? opt.threads : omp_get_max_threads();
    #pragma omp parallel for if(num_chunks > 1) num_threads(threads) schedule(runtime) reduction(+:useful_bits) reduction(&&:valid)
    for (uint64_t i = 0; i < num_chunks; ++i) {
        const uint64_t start = i * chunk_size;
        const uint64_t count = std::min(chunk_size, h.original_size - start);
        const uint64_t end = i == num_chunks - 1 ? end_bit : offsets[i + 1];
        const uint64_t used = decode_chunk(payload, offsets[i], end, packed, tab, decoded.data() + start, count);
        useful_bits += used;
        valid = valid && used != 0;
    }
    if (!valid) throw std::runtime_error("decode_chunks: mã Huffman hoặc bit đệm không hợp lệ trong chunk");
    if (useful_bits != h.payload_bits) {
        throw std::runtime_error("decode_chunks: tổng bit hữu ích không khớp header");
    }
    out.swap(decoded);
}
} // namespace huf
