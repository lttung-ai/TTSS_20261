// CLI dotprod — tích vô hướng 2 vector (bài chung). Xem README.md.
//   dotprod --variant seq|omp|simd|block_simd|comp --n N [--threads T] [--block B] [--seed S]
//           [--reps R] [--warmup W] [--in-a FILE --in-b FILE] [--verify] [--timing-csv FILE]
// Đo riêng: t_init (sinh vector), t_io_read (đọc file), t_compute (chỉ phép tính, mỗi lần lặp một dòng CSV).
#include "lib/dot_product.h"
#include "lib/random_generator.h"
#include "lib/reference.h"
#include "timer.hpp"

#include <omp.h>

#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using namespace dot;

struct Args {
    std::string variant = "seq";
    std::size_t n = 0;
    bool have_n = false;
    int threads = 0;            // 0 = mặc định OpenMP
    std::size_t block = 0;      // 0 = mặc định của biến thể block_simd
    std::uint64_t seed = 1;
    int reps = 1, warmup = 1;
    std::string in_a, in_b, timing_csv;
    bool verify = false;
};

static void usage() {
    std::cerr <<
        "Dùng: dotprod --variant seq|omp|simd|block_simd|comp (--n N | --in-a FILE --in-b FILE)\n"
        "              [--threads T] [--block B] [--seed S] [--reps R] [--warmup W] [--verify] [--timing-csv FILE]\n";
}

static bool parse(int argc, char** argv, Args& a) {
    for (int i = 1; i < argc; ++i) {
        std::string k = argv[i];
        auto val = [&](std::string& dst) { if (i + 1 >= argc) return false; dst = argv[++i]; return true; };
        std::string v;
        if (k == "--verify") { a.verify = true; continue; }
        if (!val(v)) return false;
        if (k == "--variant") a.variant = v;
        else if (k == "--n") { a.n = static_cast<std::size_t>(std::strtoull(v.c_str(), nullptr, 10)); a.have_n = true; }
        else if (k == "--threads") { a.threads = std::atoi(v.c_str()); if (a.threads < 1) return false; }
        else if (k == "--block") a.block = static_cast<std::size_t>(std::strtoull(v.c_str(), nullptr, 10));
        else if (k == "--seed") a.seed = std::strtoull(v.c_str(), nullptr, 10);
        else if (k == "--reps") { a.reps = std::atoi(v.c_str()); if (a.reps < 1) return false; }
        else if (k == "--warmup") { a.warmup = std::atoi(v.c_str()); if (a.warmup < 0) return false; }
        else if (k == "--in-a") a.in_a = v;
        else if (k == "--in-b") a.in_b = v;
        else if (k == "--timing-csv") a.timing_csv = v;
        else return false;
    }
    bool from_file = !a.in_a.empty() || !a.in_b.empty();
    if (from_file && (a.in_a.empty() || a.in_b.empty())) return false;
    return from_file || a.have_n;
}

using Fn = double (*)(const double*, const double*, std::size_t, std::size_t);
// Bọc các biến thể về cùng chữ ký (tham số block chỉ dùng cho block_simd).
static double f_seq(const double* a, const double* b, std::size_t n, std::size_t)  { return dot_product_seq(a, b, n); }
static double f_omp(const double* a, const double* b, std::size_t n, std::size_t)  { return dot_product_omp_reduction(a, b, n); }
static double f_simd(const double* a, const double* b, std::size_t n, std::size_t) { return dot_product_omp_simd(a, b, n); }
static double f_blk(const double* a, const double* b, std::size_t n, std::size_t B){ return dot_product_omp_block_simd(a, b, n, B); }
static double f_comp(const double* a, const double* b, std::size_t n, std::size_t) { return dot_product_compensated(a, b, n); }

int main(int argc, char** argv) {
    Args a;
    if (!parse(argc, argv, a)) { usage(); return 2; }
    Fn fn = nullptr;
    if (a.variant == "seq") fn = f_seq;
    else if (a.variant == "omp") fn = f_omp;
    else if (a.variant == "simd") fn = f_simd;
    else if (a.variant == "block_simd") fn = f_blk;
    else if (a.variant == "comp") fn = f_comp;
    else { usage(); return 2; }

    int threads = (a.variant == "seq") ? 1 : (a.threads > 0 ? a.threads : omp_get_max_threads());
    omp_set_num_threads(threads);
    if (a.variant == "block_simd" && std::getenv("OMP_SCHEDULE") == nullptr) {
        omp_set_schedule(omp_sched_static, 0);
    }

    try {
        std::vector<double> va, vb;
        double t_init = 0, t_io = 0;
        if (!a.in_a.empty()) {
            Stopwatch sw;
            va = readVectorFromFile(a.in_a);
            vb = readVectorFromFile(a.in_b);
            t_io = sw.seconds();
            if (va.size() != vb.size()) throw std::runtime_error("hai file vector khác số phần tử");
        } else {
            Stopwatch sw;
            va = generateRandomVector_parallel(a.n, 0.0, 100.0, threads, a.seed, 0);
            vb = generateRandomVector_parallel(a.n, 0.0, 100.0, threads, a.seed, 1);
            t_init = sw.seconds();
        }
        const std::size_t n = va.size();

        volatile double sink = 0.0;  // chặn compiler loại bỏ phép tính
        for (int w = 0; w < a.warmup; ++w) sink = fn(va.data(), vb.data(), n, a.block);

        std::ofstream csv;
        if (!a.timing_csv.empty()) {
            bool need_header = true;
            { std::ifstream f(a.timing_csv, std::ios::binary); if (f && f.peek() != std::ifstream::traits_type::eof()) need_header = false; }
            csv.open(a.timing_csv, std::ios::app);
            if (need_header) csv << "variant,n,threads,block,seed,rep,t_init,t_io_read,t_compute,t_total,result\n";
            csv.precision(17);
        }

        double result = 0.0;
        for (int r = 1; r <= a.reps; ++r) {
            Stopwatch sw;
            result = fn(va.data(), vb.data(), n, a.block);
            double t_compute = sw.seconds();
            sink = result;
            if (csv.is_open())
                csv << a.variant << ',' << n << ',' << threads << ',' << a.block << ',' << a.seed << ',' << r << ','
                    << t_init << ',' << t_io << ',' << t_compute << ',' << (t_init + t_io + t_compute) << ',' << result << '\n';
        }
        (void)sink;
        std::printf("variant=%s n=%zu threads=%d\n", a.variant.c_str(), n, threads);
        std::printf("result=%.17g\n", result);

        if (a.verify) {
            long double ref = dot_reference(va.data(), vb.data(), n);
            long double S = abs_dot(va.data(), vb.data(), n);
            long double err = std::fabs(static_cast<long double>(result) - ref);
            long double bound = static_cast<long double>(n) * 1.1102230246251565e-16L * S;  // n * 2^-53 * sum|ab|
            bool ok = err <= bound;
            std::printf("reference=%.17Lg abs_err=%.3Lg bound=%.3Lg verify=%s\n", ref, err, bound, ok ? "PASS" : "FAIL");
            if (!ok) return 3;
        }
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "lỗi: " << e.what() << "\n";
        return 1;
    }
}
