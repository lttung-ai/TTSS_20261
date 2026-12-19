// Bộ kiểm thử đơn vị cho các biến thể tích vô hướng (T P1-07, TV3). Không cần thư viện test ngoài.
//   build/test_dotprod            -> in PASS/FAIL từng kiểm tra; mã thoát 0 nếu tất cả PASS
// Phương pháp kiểm: so với đáp án tham chiếu long double (reference.h) với chặn sai số n*u*sum|ab|;
// riêng các trường hợp số nguyên thì yêu cầu KHỚP CHÍNH XÁC (mọi thứ tự cộng đều cho cùng kết quả).
#include "lib/dot_product.h"
#include "lib/random_generator.h"
#include "lib/reference.h"

#include <omp.h>

#include <cmath>
#include <cstdio>
#include <functional>
#include <limits>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>

using namespace dot;

static int g_pass = 0, g_fail = 0;
static const double kU = 1.1102230246251565e-16;  // 2^-53

struct Variant {
    std::string name;
    std::function<double(const double*, const double*, std::size_t)> fn;
    bool parallel;
};

static std::vector<Variant> make_variants() {
    return {
        {"seq",                [](const double* a, const double* b, std::size_t n) { return dot_product_seq(a, b, n); }, false},
        {"omp_reduction",      [](const double* a, const double* b, std::size_t n) { return dot_product_omp_reduction(a, b, n); }, true},
        {"omp_simd",           [](const double* a, const double* b, std::size_t n) { return dot_product_omp_simd(a, b, n); }, true},
        {"block_simd(auto)",   [](const double* a, const double* b, std::size_t n) { return dot_product_omp_block_simd(a, b, n, 0); }, true},
        {"block_simd(B=1000)", [](const double* a, const double* b, std::size_t n) { return dot_product_omp_block_simd(a, b, n, 1000); }, true},
        {"block_simd(B=7)",    [](const double* a, const double* b, std::size_t n) { return dot_product_omp_block_simd(a, b, n, 7); }, true},
        // {"compensated", ...} — thêm nếu nhóm cài biến thể bù sai số
    };
}

static void report(bool ok, const std::string& what) {
    if (ok) { ++g_pass; std::printf("PASS  %s\n", what.c_str()); }
    else    { ++g_fail; std::printf("FAIL  %s\n", what.c_str()); }
}

// Kiểm một lần gọi. exact = đòi khớp chính xác với `expected_exact`.
static void check_close(const Variant& v, int th, const std::string& tag,
                        const std::vector<double>& a, const std::vector<double>& b, std::size_t off = 0) {
    std::size_t n = a.size() - off;
    omp_set_num_threads(th);
    double got = v.fn(a.data() + off, b.data() + off, n);
    long double ref = dot_reference(a.data() + off, b.data() + off, n);
    long double S = abs_dot(a.data() + off, b.data() + off, n);
    long double err = std::fabs(static_cast<long double>(got) - ref);
    long double bound = static_cast<long double>(n) * kU * S;
    bool ok = std::isfinite(got) && err <= bound;
    char buf[256];
    std::snprintf(buf, sizeof buf, "%s th=%d %s n=%zu (err=%.3Lg bound=%.3Lg)", v.name.c_str(), th, tag.c_str(), n, err, bound);
    report(ok, buf);
}

static void check_exact(const Variant& v, int th, const std::string& tag,
                        const std::vector<double>& a, const std::vector<double>& b, double expected) {
    omp_set_num_threads(th);
    double got = v.fn(a.data(), b.data(), a.size());
    char buf[256];
    std::snprintf(buf, sizeof buf, "%s th=%d %s n=%zu (got=%.17g expected=%.17g)", v.name.c_str(), th, tag.c_str(), a.size(), got, expected);
    report(got == expected, buf);
}

int main() {
    const std::vector<int> threads = {1, 2, 4, 8};
    for (const Variant& v : make_variants()) {
        // Nếu biến thể chưa cài đặt: ghi đúng 1 dòng FAIL rồi bỏ qua (tránh hàng trăm dòng trùng).
        try {
            std::vector<double> x{1.0}, y{2.0};
            v.fn(x.data(), y.data(), 1);
        } catch (const std::runtime_error& e) {
            report(false, v.name + ": CHƯA CÀI ĐẶT (" + e.what() + ")");
            continue;
        }

        for (int th : threads) {
            // Q-D01: n = 0 -> 0 ; n = 1
            { std::vector<double> e; check_exact(v, th, "n=0", e, e, 0.0); }
            { std::vector<double> a{3.5}, b{-2.0}; check_exact(v, th, "n=1", a, b, -7.0); }

            // Q-D02: n nhỏ (nhỏ hơn bề rộng SIMD / số thread), n = 2..40
            for (std::size_t n = 2; n <= 40; ++n) {
                auto a = generateRandomVector_parallel(n, -100.0, 100.0, 1, 11, 0);
                auto b = generateRandomVector_parallel(n, -100.0, 100.0, 1, 11, 1);
                check_close(v, th, "small", a, b);
            }

            // Q-D03: số nguyên -> kết quả chính xác bất kể thứ tự cộng
            {
                std::size_t n = 1000003;  // không chia hết cho block/thread
                std::vector<double> a(n), b(n);
                long long expect = 0;
                for (std::size_t i = 0; i < n; ++i) { a[i] = static_cast<double>(i % 1000); b[i] = static_cast<double>(i % 7); expect += static_cast<long long>(i % 1000) * static_cast<long long>(i % 7); }
                check_exact(v, th, "integer-exact", a, b, static_cast<double>(expect));
            }

            // Q-D04: toàn 0 và toàn 1
            { std::vector<double> a(12345, 0.0), b(12345, 7.0); check_exact(v, th, "zeros", a, b, 0.0); }
            { std::vector<double> a(12345, 1.0), b(12345, 1.0); check_exact(v, th, "ones", a, b, 12345.0); }

            // Q-D05: ngẫu nhiên [0,100] (đúng như mã đo của nhóm), n lẻ
            {
                auto a = generateRandomVector_parallel(1000003, 0.0, 100.0, 1, 5, 0);
                auto b = generateRandomVector_parallel(1000003, 0.0, 100.0, 1, 5, 1);
                check_close(v, th, "uniform[0,100]", a, b);
            }

            // Q-D06: dấu xen kẽ (triệt tiêu) và dải động lớn
            {
                std::size_t n = 100001;
                auto a = generateRandomVector_parallel(n, 0.5, 1.5, 1, 21, 0);
                auto b = generateRandomVector_parallel(n, 0.5, 1.5, 1, 21, 1);
                for (std::size_t i = 0; i < n; i += 2) a[i] = -a[i];
                check_close(v, th, "alternating-sign", a, b);
                auto c = generateRandomVector_parallel(n, -8.0, 8.0, 1, 33, 0);
                for (std::size_t i = 0; i < n; ++i) c[i] = std::pow(10.0, c[i]);
                check_close(v, th, "wide-dynamic-range", c, b);
            }

            // Q-D07: con trỏ không căn hàng (lệch 1 phần tử = 8 byte) — quan trọng với SIMD
            {
                auto a = generateRandomVector_parallel(50001, 0.0, 100.0, 1, 7, 0);
                auto b = generateRandomVector_parallel(50001, 0.0, 100.0, 1, 7, 1);
                check_close(v, th, "unaligned-offset-1", a, b, 1);
                check_close(v, th, "unaligned-offset-3", a, b, 3);
            }
        }

        // Q-D08: số thread lớn hơn n
        { auto a = generateRandomVector_parallel(3, 0.0, 10.0, 1, 2, 0); auto b = generateRandomVector_parallel(3, 0.0, 10.0, 1, 2, 1);
          check_close(v, 16, "threads>n", a, b); }
        check_exact(v, 16, "threads>n signed integers", {3.0, -2.0, 4.0}, {7.0, 5.0, -3.0}, -1.0);

        // Q-D09: lặp lại 5 lần cùng cấu hình -> luôn trong dung sai (tham khảo: có giống bit hay không)
        if (v.parallel) {
            auto a = generateRandomVector_parallel(2000003, 0.0, 100.0, 1, 9, 0);
            auto b = generateRandomVector_parallel(2000003, 0.0, 100.0, 1, 9, 1);
            omp_set_num_threads(4);
            long double ref = dot_reference(a.data(), b.data(), a.size());
            long double bound = static_cast<long double>(a.size()) * kU * abs_dot(a.data(), b.data(), a.size());
            double first = v.fn(a.data(), b.data(), a.size());
            bool all_ok = std::fabs(static_cast<long double>(first) - ref) <= bound, identical = true;
            for (int r = 1; r < 5; ++r) {
                double x = v.fn(a.data(), b.data(), a.size());
                all_ok = all_ok && std::fabs(static_cast<long double>(x) - ref) <= bound;
                identical = identical && (x == first);
            }
            report(all_ok, v.name + " repeat x5 trong dung sai (th=4)");
            std::printf("INFO  %s repeat x5: %s\n", v.name.c_str(), identical ? "kết quả giống nhau từng bit" : "kết quả khác nhau ở bit cuối (thứ tự cộng không cố định) — ghi vào báo cáo");
        }

        // Q-D10: kích thước lớn hơn (4M phần tử)
        {
            auto a = generateRandomVector_parallel(1u << 22, 0.0, 100.0, 1, 13, 0);
            auto b = generateRandomVector_parallel(1u << 22, 0.0, 100.0, 1, 13, 1);
            for (int th : threads) check_close(v, th, "large(2^22)", a, b);
        }
    }

    // Giá trị khác biệt ở cuối vector giúp phát hiện việc bỏ sót hoặc đếm lặp phần đuôi.
    for (std::size_t n : {2047u, 2048u, 2049u}) {
        std::vector<double> a(n, 1.0), b(n, 2.0);
        a.back() = -3.0;
        b.back() = 7.0;
        const double expected = 2.0 * static_cast<double>(n - 1) - 21.0;
        for (std::size_t block : {std::size_t{0}, std::size_t{1}, std::size_t{2048},
                                  std::numeric_limits<std::size_t>::max()}) {
            const Variant variant{
                "block_simd(B=" + std::to_string(block) + ")",
                [block](const double* x, const double* y, std::size_t size) {
                    return dot_product_omp_block_simd(x, y, size, block);
                },
                true
            };
            for (int th : {1, 8}) {
                check_exact(variant, th, "block-boundary", a, b, expected);
            }
        }
    }

    std::printf("== KẾT QUẢ: PASS=%d FAIL=%d\n", g_pass, g_fail);
    return g_fail == 0 ? 0 : 1;
}
