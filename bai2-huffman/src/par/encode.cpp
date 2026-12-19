#include "par/encode.hpp"
#include "common/format.hpp"
#include "par/schedule.hpp"

#include <algorithm>
#include <cstddef>
#include <limits>
#include <omp.h>
#include <stdexcept>

namespace huf {
namespace {

uint64_t bytes_for_bits(uint64_t bits) {
    return bits / 8 + (bits % 8 != 0);
}

bool valid_code(const CanonicalCode& table, uint8_t symbol) {
    const auto length = table.len[symbol];
    return length > 0 && length <= kMaxCodeLen
        && table.code[symbol] < (uint32_t{1} << length);
}

bool write_padded_chunk(const uint8_t* input, uint64_t size, const CanonicalCode& table,
                        uint8_t* output, const uint8_t* output_end) {
    uint32_t buffer = 0;
    int pending = 0;
    for (uint64_t i = 0; i < size; ++i) {
        const auto symbol = input[i];
        if (!valid_code(table, symbol)) return false;

        // Chỉ các bit thấp chưa ghi còn hữu ích. Một mã luôn vừa trong 15 bit.
        const auto length = table.len[symbol];
        buffer = (buffer << length) | table.code[symbol];
        pending += length;
        while (pending >= 8) {
            if (output == output_end) return false;
            pending -= 8;
            *output++ = static_cast<uint8_t>(buffer >> pending);
        }
    }
    if (pending != 0) {
        if (output == output_end) return false;
        *output++ = static_cast<uint8_t>(buffer << (8 - pending));
    }
    return output == output_end;
}

} // namespace

void encode_chunks(const uint8_t* data, uint64_t n, const Options& opt, const CanonicalCode& cc,
                   const std::vector<uint64_t>& offsets, std::vector<uint8_t>& payload) {
    if (opt.boundary != "pad") {
        throw std::invalid_argument("encode_chunks: chỉ hỗ trợ --boundary pad");
    }
    ScopedChunkSchedule chunk_schedule(opt.schedule);
    if (n == 0) {
        if (!offsets.empty()) throw std::invalid_argument("encode_chunks: file rỗng không có offset");
        payload.clear();
        return;
    }
    if (data == nullptr || opt.chunk == 0) {
        throw std::invalid_argument("encode_chunks: dữ liệu hoặc kích thước chunk không hợp lệ");
    }
    if (n > std::numeric_limits<std::size_t>::max()) {
        throw std::length_error("encode_chunks: dữ liệu vượt giới hạn vùng nhớ");
    }

    const uint64_t chunk_size = opt.chunk;
    const uint64_t num_chunks = n / chunk_size + (n % chunk_size != 0);
    if (offsets.size() != num_chunks || offsets.front() != 0) {
        throw std::invalid_argument("encode_chunks: số lượng offset hoặc offset đầu không hợp lệ");
    }
    const uint64_t min_chunk_bytes = bytes_for_bits(chunk_size);
    const uint64_t max_chunk_bytes = bytes_for_bits(chunk_size * kMaxCodeLen);
    for (uint64_t i = 1; i < num_chunks; ++i) {
        const uint64_t offset = offsets[i];
        if (offset % 8 != 0 || offset <= offsets[i - 1]) {
            throw std::invalid_argument("encode_chunks: offset phải tăng dần và căn byte");
        }
        const uint64_t chunk_bytes = (offset - offsets[i - 1]) / 8;
        if (chunk_bytes < min_chunk_bytes || chunk_bytes > max_chunk_bytes) {
            throw std::invalid_argument("encode_chunks: khoảng cách offset không hợp lệ");
        }
    }

    // Các offset cho biết kích thước đã đệm của mọi chunk trừ chunk cuối.
    const uint64_t last_start = (num_chunks - 1) * chunk_size;
    uint64_t last_bits = 0;
    for (uint64_t i = last_start; i < n; ++i) {
        if (!valid_code(cc, data[i])) throw std::invalid_argument("encode_chunks: mã byte không hợp lệ");
        last_bits += cc.len[data[i]];
    }
    const uint64_t payload_size = offsets.back() / 8 + bytes_for_bits(last_bits);
    std::vector<uint8_t> encoded;
    if (payload_size > std::numeric_limits<uint64_t>::max() / 8 || payload_size > encoded.max_size()) {
        throw std::length_error("encode_chunks: payload vượt giới hạn kích thước");
    }
    encoded.resize(static_cast<std::size_t>(payload_size));

    const int thread_count = opt.threads > 0 ? opt.threads : omp_get_max_threads();
    bool valid = true;
    #pragma omp parallel for if(num_chunks > 1) num_threads(thread_count) schedule(runtime) reduction(&&:valid)
    for (uint64_t i = 0; i < num_chunks; ++i) {
        const uint64_t start = i * chunk_size;
        const uint64_t count = std::min(chunk_size, n - start);
        const uint64_t end_byte = i == num_chunks - 1 ? payload_size : offsets[i + 1] / 8;
        // Mỗi chunk sở hữu một khoảng byte riêng. Chỉ báo lỗi sau khi các luồng đã xong.
        valid = write_padded_chunk(data + start, count, cc, encoded.data() + offsets[i] / 8,
                                   encoded.data() + end_byte) && valid;
    }
    if (!valid) throw std::invalid_argument("encode_chunks: mã byte hoặc kích thước chunk không hợp lệ");
    payload.swap(encoded);
}
} // namespace huf
