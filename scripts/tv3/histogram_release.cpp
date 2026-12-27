#include "par/histogram.hpp"

#include <chrono>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
constexpr int repetitions = 5;
constexpr std::streamsize input_size = 100 * 1024 * 1024;

void measure(const char* kind, const char* path, int threads, std::ostream& out) {
    std::ifstream input(path, std::ios::binary | std::ios::ate);
    if (input.tellg() != input_size) {
        throw std::runtime_error("Expected a 100 MiB input");
    }
    input.seekg(0);
    std::vector<uint8_t> data(input_size);
    if (!input.read(reinterpret_cast<char*>(data.data()), input_size)) {
        throw std::runtime_error("Cannot read histogram input");
    }

    huf::Freq expected{};
    for (auto byte : data) {
        ++expected[byte];
    }
    const auto run = [&](bool atomic, int rep) {
        const auto histogram = atomic ? huf::histogram_atomic : huf::histogram_local;
        const auto start = std::chrono::steady_clock::now();
        const auto actual = histogram(data.data(), data.size(), threads);
        const auto stop = std::chrono::steady_clock::now();
        if (actual != expected) {
            throw std::runtime_error("Histogram differs from serial reference");
        }
        if (rep > 0) {
            out << kind << ',' << (atomic ? "atomic" : "local") << ',' << threads << ',' << rep
                << ',' << std::chrono::duration<double>(stop - start).count() << '\n';
        }
    };

    run(false, 0);
    run(true, 0);
    for (int rep = 1; rep <= repetitions; ++rep) {
        const bool atomic_first = rep % 2 == 1;
        run(atomic_first, rep);
        run(!atomic_first, rep);
    }
}
}  // namespace

int main(int argc, char** argv) {
    if (argc != 5) {
        std::cerr << "Usage: histogram_release THREADS RANDOM_100MIB SKEWED_100MIB RAW_CSV\n";
        return 2;
    }
    try {
        const int threads = std::stoi(argv[1]);
        std::ofstream out(argv[4]);
        out.exceptions(std::ios::failbit | std::ios::badbit);
        out << "input,histogram,threads,rep,seconds\n" << std::setprecision(12);
        measure("random", argv[2], threads, out);
        measure("skewed", argv[3], threads, out);
        out.close();
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
