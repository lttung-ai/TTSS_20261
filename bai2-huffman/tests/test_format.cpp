// Test header + CRC32 (T1-04/T1-06). Biên dịch và chạy:
//   g++ -std=c++17 -O2 -Wall -Wextra -Isrc tests/test_format.cpp src/common/format.cpp -o /tmp/tf && /tmp/tf
#include "common/format.hpp"
#include <cstdio>
#include <cstring>
#include <exception>
#include <string>
using namespace huf;

static int fails = 0;
#define CHECK(cond, msg) do { if (!(cond)) { std::printf("FAIL  %s\n", msg); ++fails; } else std::printf("PASS  %s\n", msg); } while (0)

static Header sample() {
    Header h; h.original_size = 3000; h.chunk_size = 1024; h.num_chunks = 3; h.payload_bits = 12000;
    h.max_code_len = 1; h.code_len['a'] = 1; h.code_len['b'] = 1;           // 2 ký hiệu, mã đầy
    h.chunk_bit_offset = {0, 1024 * 8, 2048 * 8};
    return h;
}
static bool parse_fails(std::vector<uint8_t> b) {
    Header h; try { parse_header(b.data(), b.size(), h); } catch (const std::exception&) { return true; } return false;
}

int main() {
    const char* s = "123456789";
    CHECK(crc32(reinterpret_cast<const uint8_t*>(s), 9) == 0xCBF43926u, "crc32('123456789') = 0xCBF43926");

    Header h = sample();
    std::vector<uint8_t> b = serialize_header(h);
    CHECK(b.size() == kHeaderFixedBytes + 8 * 3 + 4, "kich thuoc header = 293 + 8*num_chunks + 4");
    CHECK(b[0] == 'H' && b[1] == 'U' && b[2] == 'F' && b[3] == 'P', "magic HUFP");
    CHECK(b[36] == 1 && b[37 + 'a'] == 1, "max_code_len o byte 36, code_len tu byte 37");

    std::vector<uint8_t> file = b;
    file.resize(b.size() + 2048 + 1024, 0);                                // payload giả đủ lớn: offset chunk cuối là 2048 byte
    Header g;
    size_t used = 0; bool ok = true;
    try { used = parse_header(file.data(), file.size(), g); } catch (const std::exception& e) { ok = false; std::printf("  loi: %s\n", e.what()); }
    CHECK(ok && used == b.size(), "parse_header doc lai dung kich thuoc header");
    CHECK(ok && g.original_size == 3000 && g.chunk_size == 1024 && g.num_chunks == 3 && g.payload_bits == 12000, "cac truong doc lai dung");
    CHECK(ok && g.chunk_bit_offset == h.chunk_bit_offset, "offset doc lai dung");

    auto mut = [&](size_t pos, uint8_t xor_) { auto c = file; c[pos] ^= xor_; return c; };
    CHECK(parse_fails(mut(0, 0xFF)), "sai magic bi tu choi");
    CHECK(parse_fails(mut(4, 0x01)), "sai version bi tu choi");
    CHECK(parse_fails(mut(40, 0x01)), "sua 1 byte header: CRC bi tu choi");
    CHECK(parse_fails(mut(b.size() - 1, 0x01)), "sua CRC bi tu choi");
    CHECK(parse_fails(std::vector<uint8_t>(file.begin(), file.begin() + 20)), "header bi cat ngan bi tu choi");
    CHECK(parse_fails(std::vector<uint8_t>()), "file rong bi tu choi");
    { auto c = file; c[20] = 0xFF; c[21] = 0xFF; c[22] = 0xFF; CHECK(parse_fails(c), "num_chunks qua lon bi tu choi (khong cap phat)"); }

    std::printf("== %s\n", fails ? "CO LOI" : "TAT CA PASS");
    return fails ? 1 : 0;
}
