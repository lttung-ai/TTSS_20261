// Bài test tự kiểm cho T1-05 (dựng mã Huffman chuẩn tắc). Biên dịch và chạy:
//   g++ -std=c++17 -O2 -Isrc bai2-huffman/tests/test_canonical.cpp <file cài đặt canonical.cpp> -o /tmp/tc && /tmp/tc
#include "common/canonical.hpp"
#include <cstdio>
#include <cstdlib>
#include <exception>
#include <string>
#include <vector>
using namespace huf;

static int fails = 0;
#define CHECK(cond, msg) do { if (!(cond)) { std::printf("FAIL  %s\n", msg); ++fails; } else std::printf("PASS  %s\n", msg); } while (0)

static uint64_t kraft15(const CodeLens& len) {          // tổng 2^(15-len)
    uint64_t k = 0;
    for (int s = 0; s < 256; ++s) if (len[s]) k += 1ull << (15 - len[s]);
    return k;
}
static int maxlen(const CodeLens& len) { int m = 0; for (auto l : len) if (l > m) m = l; return m; }
static bool prefix_free(const CanonicalCode& cc) {
    for (int a = 0; a < 256; ++a) {
        if (!cc.len[a]) continue;
        for (int b = 0; b < 256; ++b) {
            if (a == b || !cc.len[b] || cc.len[a] > cc.len[b]) continue;
            if ((cc.code[b] >> (cc.len[b] - cc.len[a])) == cc.code[a]) return false;   // a là tiền tố của b
        }
    }
    return true;
}

static int run() {
    // 1. Không có ký hiệu nào
    { Freq f{}; auto l = build_code_lengths(f, 15); CHECK(maxlen(l) == 0, "rong: moi do dai bang 0"); }
    // 2. Một ký hiệu -> độ dài 1
    { Freq f{}; f[65] = 100; auto l = build_code_lengths(f, 15); CHECK(l[65] == 1 && maxlen(l) == 1, "mot ky hieu: do dai 1"); }
    // 3. Hai ký hiệu -> mỗi cái 1 bit
    { Freq f{}; f[1] = 5; f[2] = 9; auto l = build_code_lengths(f, 15); CHECK(l[1] == 1 && l[2] == 1, "hai ky hieu: moi cai 1 bit"); }
    // 4. 256 ký hiệu tần suất đều -> mọi độ dài bằng 8
    { Freq f; f.fill(1000); auto l = build_code_lengths(f, 15); bool ok = true; for (auto x : l) ok = ok && x == 8;
      CHECK(ok, "256 ky hieu deu: moi do dai bang 8"); }
    // 5. Tần suất Fibonacci 30 ký hiệu: cây tự nhiên sâu ~29, phải bị giới hạn <= 15, mã đầy (Kraft = 1)
    { Freq f{}; uint64_t a = 1, b = 1; for (int s = 0; s < 30; ++s) { f[s] = a; uint64_t c = a + b; a = b; b = c; }
      auto l = build_code_lengths(f, 15);
      CHECK(maxlen(l) <= 15, "fibonacci: do dai toi da <= 15");
      CHECK(kraft15(l) == (1ull << 15), "fibonacci: ma day (Kraft = 1)");
      auto cc = assign_canonical(l); CHECK(prefix_free(cc), "fibonacci: khong ma nao la tien to cua ma khac"); }
    // 6. Ngẫu nhiên có hạt giống: Kraft = 1, không tiền tố, tất định (gọi 2 lần cho cùng kết quả)
    { std::srand(7); for (int t = 0; t < 50; ++t) {
          Freq f{}; int k = 2 + std::rand() % 255;
          for (int i = 0; i < k; ++i) f[std::rand() % 256] += 1 + std::rand() % 100000;
          int distinct = 0; for (auto x : f) if (x) ++distinct;
          auto l1 = build_code_lengths(f, 15), l2 = build_code_lengths(f, 15);
          bool ok = (l1 == l2) && maxlen(l1) <= 15 && (distinct < 2 || kraft15(l1) == (1ull << 15)) && prefix_free(assign_canonical(l1));
          if (!ok) { std::printf("FAIL  ngau nhien lan %d\n", t); ++fails; }
      }
      std::printf("PASS  50 phan phoi ngau nhien da kiem (Kraft, tien to, tat dinh)\n"); }
    // 7. Ví dụ canonical biết trước: độ dài {A:1, B:2, C:3, D:3} -> mã 0, 10, 110, 111
    { CodeLens l{}; l['A'] = 1; l['B'] = 2; l['C'] = 3; l['D'] = 3; auto cc = assign_canonical(l);
      CHECK(cc.code['A'] == 0 && cc.code['B'] == 2 && cc.code['C'] == 6 && cc.code['D'] == 7, "canonical: A=0 B=10 C=110 D=111"); }
    std::printf("== %s\n", fails ? "CO LOI" : "TAT CA PASS");
    return fails ? 1 : 0;
}

int main() {
    try {
        return run();
    } catch (const std::exception& e) {
        std::printf("FAIL  ham chua cai dat hoac nem loi: %s\n", e.what());
        return 1;
    }
}
