// Test bảng tra giải mã (T1-17): mã hóa từng ký hiệu bằng mã chuẩn tắc, giải lại bằng DecodeTable, phải khớp.
// Biên dịch và chạy (trong bai2-huffman/):
//   g++ -std=c++17 -O2 -Wall -Wextra -Isrc tests/test_decode_table.cpp src/common/decode_table.cpp src/common/canonical.cpp -o /tmp/td && /tmp/td
#include "common/canonical.hpp"
#include "common/decode_table.hpp"
#include "common/format.hpp"

#include <cstdio>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

using namespace huf;

static int g_pass = 0, g_fail = 0;
#define CHECK(cond, name) do { if (cond) { ++g_pass; std::printf("PASS  %s\n", name); } \
                               else { ++g_fail; std::printf("FAIL  %s\n", name); } } while (0)

// Ghi dòng bit MSB trước.
struct BitWriter {
    std::vector<uint8_t> buf; uint64_t bits = 0;
    void put(uint32_t code, int len) {
        for (int i = len - 1; i >= 0; --i) {
            if ((bits & 7) == 0) buf.push_back(0);
            if ((code >> i) & 1) buf.back() |= static_cast<uint8_t>(0x80u >> (bits & 7));
            ++bits;
        }
    }
};

// Mã hóa data rồi giải bằng bảng; trả true nếu khớp từng byte.
static bool roundtrip(const std::vector<uint8_t>& data, const CanonicalCode& cc) {
    DecodeTable tab = build_decode_table(cc);
    BitWriter w;
    for (uint8_t b : data) w.put(cc.code[b], cc.len[b]);
    uint64_t pos = 0;
    for (uint8_t b : data) {
        uint16_t e = tab.entries[peek_bits(w.buf.data(), w.buf.size(), pos, tab.max_len)];
        if (e == 0 || (e & 0xFF) != b || (e >> 8) != cc.len[b]) return false;
        pos += e >> 8;
    }
    return pos == w.bits;
}

static CanonicalCode from_data(const std::vector<uint8_t>& d) {
    Freq f = count_frequencies_seq(d.data(), d.size());
    return assign_canonical(build_code_lengths(f, kMaxCodeLen));
}

static bool throws(const CanonicalCode& cc) {
    try { build_decode_table(cc); } catch (const std::runtime_error&) { return true; }
    return false;
}

int main() {
    std::mt19937 rng(12345);

    { // file rỗng -> bảng rỗng
        CanonicalCode cc{};
        DecodeTable t = build_decode_table(cc);
        CHECK(t.max_len == 0 && t.entries.empty(), "T01 file rong: bang rong");
    }
    { // một loại ký tự
        std::vector<uint8_t> d(1000, 'x');
        CHECK(roundtrip(d, from_data(d)), "T02 mot loai ky tu");
    }
    { // 1 byte
        std::vector<uint8_t> d{0xFF};
        CHECK(roundtrip(d, from_data(d)), "T03 file 1 byte");
    }
    { // đủ 256 giá trị, phân bố đều
        std::vector<uint8_t> d; for (int r = 0; r < 20; ++r) for (int i = 0; i < 256; ++i) d.push_back(static_cast<uint8_t>(i));
        CHECK(roundtrip(d, from_data(d)), "T04 du 256 gia tri, phan bo deu");
    }
    { // ngẫu nhiên đều
        std::vector<uint8_t> d(200000); for (auto& b : d) b = static_cast<uint8_t>(rng());
        CHECK(roundtrip(d, from_data(d)), "T05 ngau nhien deu");
    }
    { // lệch mạnh (hình học) -> mã dài
        std::vector<uint8_t> d; std::geometric_distribution<int> g(0.35);
        for (int i = 0; i < 300000; ++i) d.push_back(static_cast<uint8_t>(g(rng) & 0xFF));
        CHECK(roundtrip(d, from_data(d)), "T06 lech manh (hinh hoc)");
    }
    { // Fibonacci: độ dài mã tối đa = 15 (Q17)
        std::vector<uint8_t> d; uint64_t a = 1, b = 1;
        for (int s = 0; s < 24; ++s) { for (uint64_t i = 0; i < a; ++i) d.push_back(static_cast<uint8_t>(s)); uint64_t c = a + b; a = b; b = c; }
        CanonicalCode cc = from_data(d);
        int mx = 0; for (int i = 0; i < 256; ++i) if (cc.len[i] > mx) mx = cc.len[i];
        CHECK(mx <= kMaxCodeLen && roundtrip(d, cc), "T07 Fibonacci, do dai ma <= 15");
    }
    { // peek_bits: cuối buffer bù 0, không đọc ngoài biên
        std::vector<uint8_t> buf{0xA5};                   // 1010 0101
        CHECK(peek_bits(buf.data(), 1, 0, 4) == 0xA && peek_bits(buf.data(), 1, 6, 4) == 0x4 &&
              peek_bits(buf.data(), 1, 8, 15) == 0 && peek_bits(buf.data(), 1, 3, 0) == 0,
              "T08 peek_bits bu 0 o cuoi buffer");
    }
    { // mã không đầy đủ: 'a' = "0" (len 1), 'b' = "10" (len 2); cửa sổ "11" không hợp lệ
        CanonicalCode cc{}; cc.len['a'] = 1; cc.code['a'] = 0; cc.len['b'] = 2; cc.code['b'] = 2;
        DecodeTable t = build_decode_table(cc);
        CHECK(t.max_len == 2 && t.entries[3] == 0 && t.entries[0] == ((1 << 8) | 'a') && t.entries[2] == ((2 << 8) | 'b'),
              "T09 ma khong day du: cua so khong hop le = 0");
    }
    { // hai mã chồng nhau -> ném lỗi
        CanonicalCode cc{}; cc.len['a'] = 1; cc.code['a'] = 0; cc.len['b'] = 2; cc.code['b'] = 0;   // "0" và "00"
        CHECK(throws(cc), "T10 ma chong nhau: nem loi");
    }
    { // mã dài hơn độ dài khai báo; độ dài > 15 -> ném lỗi
        CanonicalCode a{}; a.len['a'] = 1; a.code['a'] = 2;
        CanonicalCode b{}; b.len['a'] = 16; b.code['a'] = 0;
        CHECK(throws(a) && throws(b), "T11 ma qua dai / do dai > 15: nem loi");
    }
    std::printf("== KET QUA: PASS=%d FAIL=%d\n", g_pass, g_fail);
    return g_fail == 0 ? 0 : 1;
}
