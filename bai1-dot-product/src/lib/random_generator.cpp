#include "lib/random_generator.h"

#include <omp.h>

#include <cstdio>
#include <fstream>
#include <iomanip>
#include <stdexcept>

namespace dot {

// splitmix64: băm 64-bit, dùng theo kiểu "counter-based" (giá trị i chỉ phụ thuộc seed, stream, i).
static inline std::uint64_t splitmix64(std::uint64_t x) {
    x += 0x9E3779B97F4A7C15ull;
    x = (x ^ (x >> 30)) * 0xBF58476D1CE4E5B9ull;
    x = (x ^ (x >> 27)) * 0x94D049BB133111EBull;
    return x ^ (x >> 31);
}

std::vector<double> generateRandomVector_parallel(std::size_t n, double lo, double hi, int threads,
                                                  std::uint64_t seed, std::uint64_t stream) {
    std::vector<double> v(n);
    const std::uint64_t base = splitmix64(seed ^ splitmix64(stream + 0xD1B54A32D192ED03ull));
    const double scale = (hi - lo) * (1.0 / 9007199254740992.0);  // 2^-53
    const long long nn = static_cast<long long>(n);
    int th = threads > 0 ? threads : omp_get_max_threads();
#pragma omp parallel for num_threads(th) schedule(static)
    for (long long i = 0; i < nn; ++i) {
        std::uint64_t r = splitmix64(base + static_cast<std::uint64_t>(i));
        v[static_cast<std::size_t>(i)] = lo + scale * static_cast<double>(r >> 11);  // 53 bit cao
    }
    return v;
}

void writeVectorToFile(const std::string& path, const std::vector<double>& v, int precision) {
    std::ofstream f(path, std::ios::trunc);
    if (!f) throw std::runtime_error("không mở được file ghi: " + path);
    f << std::setprecision(precision);
    for (double x : v) f << x << '\n';
    if (!f) throw std::runtime_error("lỗi ghi file: " + path);
}

std::vector<double> readVectorFromFile(const std::string& path) {
    std::ifstream f(path);
    if (!f) throw std::runtime_error("không mở được file đọc: " + path);
    std::vector<double> v;
    double x;
    while (f >> x) v.push_back(x);
    if (!f.eof()) throw std::runtime_error("sai định dạng số trong file: " + path);
    return v;
}

} // namespace dot
