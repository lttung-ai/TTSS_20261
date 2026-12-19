#include "par/decode.hpp"
#include "par/encode.hpp"
#include "par/offsets.hpp"

#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <utility>

namespace {

using Bytes = std::vector<uint8_t>;

huf::Header make_header(uint64_t size, uint32_t chunk, uint64_t bits, bool packed,
                        std::vector<uint64_t> offsets, const huf::CanonicalCode& codes,
                        const huf::DecodeTable& table) {
    huf::Header h;
    h.original_size = size;
    h.chunk_size = chunk;
    h.num_chunks = offsets.size();
    h.payload_bits = bits;
    h.flags = packed;
    h.max_code_len = static_cast<uint8_t>(table.max_len);
    h.code_len = codes.len;
    h.chunk_bit_offset = std::move(offsets);
    return h;
}

void check(const Bytes& payload, const huf::Header& h, const huf::DecodeTable& table, const Bytes& expected) {
    for (const char* schedule : {"static", "dynamic"}) {
        for (int threads : {0, 1, 2, 4, 8}) {
            huf::Options opt;
            opt.threads = threads;
            opt.schedule = schedule;
            Bytes output{0xFF};
            huf::decode_chunks(payload.data(), payload.size(), h, table, opt, output);
            if (output != expected) {
                throw std::runtime_error("decoded bytes differ with schedule=" + opt.schedule +
                                         " threads=" + std::to_string(threads));
            }
        }
    }
}

void check_invalid(const Bytes& payload, const huf::Header& h, const huf::DecodeTable& table,
                   const char* message) {
    const Bytes before{0x5A, 0xC3};
    for (const char* schedule : {"static", "dynamic"}) {
        huf::Options opt;
        opt.threads = 4;
        opt.schedule = schedule;
        Bytes output = before;
        try {
            huf::decode_chunks(payload.data(), payload.size(), h, table, opt, output);
        } catch (const std::runtime_error&) {
            if (output != before) throw std::runtime_error("invalid input changed output");
            continue;
        }
        throw std::runtime_error(std::string(message) + " with schedule=" + opt.schedule);
    }
}

void roundtrip_pad(const Bytes& input, uint32_t chunk, const huf::CanonicalCode& codes) {
    huf::Options opt;
    opt.chunk = chunk;
    opt.threads = 4;
    const auto sizes = huf::chunk_bit_sizes(input.data(), input.size(), chunk, codes.len, opt.threads);
    const uint64_t useful_bits = std::accumulate(sizes.begin(), sizes.end(), uint64_t{0});
    uint64_t stored_bits = 0;
    auto offsets = huf::exclusive_prefix_sum(sizes, true, stored_bits);
    Bytes payload;
    huf::encode_chunks(input.data(), input.size(), opt, codes, offsets, payload);
    const auto table = huf::build_decode_table(codes);
    const auto h = make_header(input.size(), chunk, useful_bits, false, std::move(offsets), codes, table);
    check(payload, h, table, input);
}

} // namespace

int main() {
    try {
        check({}, {}, {}, {});

        huf::CanonicalCode one;
        one.len[0] = 1;
        const auto single = huf::build_decode_table(one);
        huf::Header invalid_empty;
        invalid_empty.code_len = one.len;
        check_invalid({}, invalid_empty, single, "accepted a code for an empty file");
        const auto one_header = make_header(1, 1, 1, false, {0}, one, single);
        check({0}, one_header, single, {0});
        check_invalid({0x80}, one_header, single, "accepted an unassigned Huffman prefix");
        roundtrip_pad(Bytes(117, 0), 13, one);

        huf::CanonicalCode codes;
        codes.len['A'] = 1;
        codes.len['B'] = codes.len['C'] = 2;
        codes.code['B'] = 2;
        codes.code['C'] = 3;
        const auto table = huf::build_decode_table(codes);
        const Bytes expected{'B', 'A', 'A', 'C', 'A'};
        const Bytes padded{0x80, 0x60, 0x00};
        const auto pad = make_header(5, 2, 7, false, {0, 8, 16}, codes, table);
        const auto pack = make_header(5, 2, 7, true, {0, 3, 6}, codes, table);
        check(padded, pad, table, expected);
        check({0x8C}, pack, table, expected);
        check_invalid({0x8C, 0}, pack, table, "accepted a trailing byte after the packed payload");
        roundtrip_pad(expected, 2, codes);
        Bytes mixed(4099);
        for (std::size_t i = 0; i < mixed.size(); ++i) mixed[i] = 'A' + (i / 7 + i) % 3;
        roundtrip_pad(mixed, 21, codes);

        huf::CanonicalCode wide;
        for (unsigned i = 0; i < 15; ++i) {
            wide.len[i] = static_cast<uint8_t>(i + 1);
            wide.code[i] = (1u << (i + 1)) - 2;
        }
        wide.len[255] = 15;
        wide.code[255] = 0x7FFF;
        const auto wide_table = huf::build_decode_table(wide);
        // Mã 0 dài một bit kết thúc mỗi chunk, trong khi bảng tra có độ rộng 15 bit.
        const auto wide_pad = make_header(4, 2, 24, false, {0, 8}, wide, wide_table);
        check({0xFC, 0xFF, 0xFE}, wide_pad, wide_table, {6, 0, 255, 0});
        check_invalid({0xFF, 0xFF, 0xFE}, wide_pad, wide_table,
                      "completed a padded chunk's code with bits from the next chunk");

        auto wide_pack = make_header(3, 1, 23, true, {0, 7, 22}, wide, wide_table);
        check({0xFD, 0xFF, 0xFC}, wide_pack, wide_table, {6, 255, 0});
        wide_pack.chunk_bit_offset[2] = 21;
        check_invalid({0xFD, 0xFF, 0xFC}, wide_pack, wide_table, "read a code across the next chunk");

        check_invalid({0x80, 0x60}, pad, table, "accepted a truncated payload");
        check_invalid({0x81, 0x60, 0x00}, pad, table, "accepted nonzero pad bits");
        auto bad = pad;
        bad.chunk_bit_offset[1] = 7;
        check_invalid(padded, bad, table, "accepted an unaligned pad offset");
        bad.chunk_bit_offset[1] = (uint64_t{1} << 32) + 8;
        check_invalid(padded, bad, table, "truncated a 64-bit offset");
        bad = pad;
        ++bad.payload_bits;
        check_invalid(padded, bad, table, "accepted the wrong useful bit count");
        bad = pack;
        ++bad.payload_bits;
        check_invalid({0x8C}, bad, table, "accepted extra bits inside the final packed chunk");
        bad = pad;
        bad.num_chunks = 1;
        check_invalid(padded, bad, table, "accepted the wrong chunk count");
    } catch (const std::exception& error) {
        std::cerr << "T2-06: " << error.what() << '\n';
        return 1;
    }
}
