#include "par/encode.hpp"
#include "par/offsets.hpp"

#include <cstddef>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <vector>

namespace {

using Bytes = std::vector<uint8_t>;

void expect(bool condition, const char* message) {
    if (!condition) throw std::runtime_error(message);
}

Bytes reference_pad(const Bytes& data, uint32_t chunk_size, const huf::CanonicalCode& codes) {
    Bytes result;
    unsigned position = 0;
    for (std::size_t i = 0; i < data.size(); ++i) {
        if (i % chunk_size == 0) position = 0;
        const uint8_t symbol = data[i];
        for (int bit = codes.len[symbol] - 1; bit >= 0; --bit) {
            if (position == 0) result.push_back(0);
            if ((codes.code[symbol] >> bit) & 1u) {
                result.back() |= static_cast<uint8_t>(1u << (7 - position));
            }
            position = (position + 1) % 8;
        }
    }
    return result;
}

void check(const Bytes& data, uint32_t chunk_size, const huf::CanonicalCode& codes, const Bytes& expected) {
    for (int threads : {0, 1, 2, 4, 8}) {
        huf::Options opt;
        opt.chunk = chunk_size;
        opt.threads = threads;
        const auto sizes = huf::chunk_bit_sizes(data.data(), data.size(), opt.chunk, codes.len, threads);
        uint64_t total_bits = 0;
        const auto offsets = huf::exclusive_prefix_sum(sizes, true, total_bits);
        Bytes actual{0xFF, 0xFF};
        huf::encode_chunks(data.data(), data.size(), opt, codes, offsets, actual);
        expect(actual == expected && actual.size() * 8 == total_bits, "incorrect bytes or payload size");
    }
}

void check_invalid(const Bytes& data, const huf::Options& opt, const huf::CanonicalCode& codes,
                   const std::vector<uint64_t>& offsets, const char* message) {
    Bytes payload{0x5A};
    try {
        huf::encode_chunks(data.data(), data.size(), opt, codes, offsets, payload);
    } catch (const std::invalid_argument&) {
        expect(payload == Bytes{0x5A}, "invalid input changed payload");
        return;
    }
    throw std::runtime_error(message);
}

} // namespace

int main() {
    try {
        huf::CanonicalCode codes;
        codes.len['A'] = 1;
        codes.len['B'] = codes.len['C'] = 2;
        codes.code['B'] = 2;
        codes.code['C'] = 3;
        check({}, 0, {}, {});
        check({'A'}, 1, codes, {0x00});
        check({'B', 'A', 'A', 'C', 'A'}, 2, codes, {0x80, 0x60, 0x00});
        check(Bytes(16, 'A'), 16, codes, {0x00, 0x00});

        huf::CanonicalCode wide;
        wide.len[255] = 15;
        wide.code[255] = 0x7FFF;
        check({255, 255}, 2, wide, {0xFF, 0xFF, 0xFF, 0xFC});

        Bytes mixed(32771);
        for (std::size_t i = 0; i < mixed.size(); ++i) {
            mixed[i] = static_cast<uint8_t>('A' + (i * (i + 1) / 2 + i / 7) % 3);
        }
        for (uint32_t chunk : {1u, 7u, 257u, 1024u, 40000u}) {
            check(mixed, chunk, codes, reference_pad(mixed, chunk, codes));
        }

        huf::Options opt;
        opt.chunk = 9;
        opt.threads = 4;
        Bytes data(10, 'B');
        check_invalid(data, opt, codes, {0}, "accepted a missing offset");
        check_invalid(data, opt, codes, {8, 32}, "accepted a nonzero first offset");
        check_invalid(data, opt, codes, {0, 0}, "accepted overlapping byte ranges");
        check_invalid(data, opt, codes, {0, 17}, "accepted an unaligned offset");
        check_invalid(data, opt, codes, {0, 16}, "accepted a chunk with too few bytes");
        check_invalid(data, opt, codes, {0, 32}, "accepted a chunk with extra bytes");
        check_invalid(data, opt, codes, {0, std::numeric_limits<uint64_t>::max() - 7},
                      "accepted an implausibly large offset");
        data.front() = 'X';
        check_invalid(data, opt, codes, {0, 24}, "accepted an absent symbol");
        data.front() = 'C';
        codes.code['C'] = 4;
        check_invalid(data, opt, codes, {0, 24}, "accepted a code wider than its length");
        opt.boundary = "or";
        check_invalid({'A'}, opt, codes, {0}, "accepted the optional pack mode");
    } catch (const std::exception& error) {
        std::cerr << "T2-05: " << error.what() << '\n';
        return 1;
    }
}
