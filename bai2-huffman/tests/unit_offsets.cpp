#include "par/offsets.hpp"
#include "par/schedule.hpp"

#include <cstdint>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <vector>

namespace {

void expect(bool condition, const char* name) {
    if (!condition) throw std::runtime_error(name);
}

void check_offsets(const std::vector<uint64_t>& sizes, bool pad,
                   const std::vector<uint64_t>& expected, uint64_t expected_total,
                   const char* name) {
    uint64_t total = 0;
    const auto offsets = huf::exclusive_prefix_sum(sizes, pad, total);
    expect(offsets == expected && total == expected_total, name);
}

void check_overflow(const std::vector<uint64_t>& sizes, bool pad, const char* name) {
    uint64_t total = 7;
    try {
        huf::exclusive_prefix_sum(sizes, pad, total);
    } catch (const std::overflow_error&) {
        expect(total == 7, "overflow changed the reported total");
        return;
    }
    throw std::runtime_error(name);
}

} // namespace

int main() {
    try {
        huf::CodeLens lengths{};
        lengths[0] = 1;
        lengths[1] = 3;
        lengths[2] = 2;
        lengths[255] = 15;
        const std::vector<uint8_t> mixed{0, 255, 1, 2, 0};
        const std::vector<uint8_t> repeated(4097, 255);
        std::vector<uint64_t> repeated_expected(16, 3840);
        repeated_expected.push_back(15);

        expect(huf::chunk_bit_sizes(nullptr, 0, 0, lengths, 0).empty(), "empty input");
        omp_set_schedule(omp_sched_guided, 3);
        {
            huf::ScopedChunkSchedule schedule("dynamic");
            omp_sched_t selected;
            int work_size;
            omp_get_schedule(&selected, &work_size);
            expect(selected == omp_sched_dynamic && work_size == 1, "dynamic schedule should assign one chunk at a time");
        }
        for (int threads : {0, 1, 2, 4, 8}) {
            expect(huf::chunk_bit_sizes(mixed.data(), mixed.size(), 2, lengths, threads)
                   == std::vector<uint64_t>{16, 5, 1}, "short final chunk");
            expect(huf::chunk_bit_sizes(mixed.data(), mixed.size(), 100, lengths, threads)
                   == std::vector<uint64_t>{22}, "single chunk");
            expect(huf::chunk_bit_sizes(repeated.data(), repeated.size(), 256, lengths, threads)
                   == repeated_expected, "multiple full chunks and one trailing byte");
            expect(huf::chunk_bit_sizes(repeated.data(), repeated.size(), 256, lengths, threads, "dynamic")
                   == repeated_expected, "dynamic schedule changed the bit sizes");
        }
        try {
            huf::chunk_bit_sizes(mixed.data(), mixed.size(), 0, lengths, 1);
            throw std::runtime_error("accepted a zero chunk size");
        } catch (const std::invalid_argument&) {
            // Expected for nonempty input.
        }
        omp_sched_t restored;
        int restored_work_size;
        omp_get_schedule(&restored, &restored_work_size);
        expect(restored == omp_sched_guided && restored_work_size == 3, "chunk operations changed caller's OpenMP schedule");

        check_offsets({}, false, {}, 0, "empty pack layout");
        check_offsets({}, true, {}, 0, "empty padded layout");
        check_offsets({16, 5, 1}, false, {0, 16, 21}, 22, "pack layout");
        check_offsets({16, 5, 1}, true, {0, 16, 24}, 32, "padded layout");
        check_offsets({3, 2, 4}, false, {0, 3, 5}, 9, "pack example from the notes");
        check_offsets({3, 2, 4}, true, {0, 8, 16}, 24, "pad example from the notes");
        check_offsets({0, 8, 0}, true, {0, 0, 8}, 8, "zero-bit and already aligned chunks");

        const uint64_t above32 = uint64_t{1} << 32;
        check_offsets({above32 + 1, 8}, true, {0, above32 + 8}, above32 + 16, "64-bit offset");
        const uint64_t max_bits = std::numeric_limits<uint64_t>::max();
        check_offsets({max_bits}, false, {0}, max_bits, "maximum packed total");
        check_offsets({max_bits - 7}, true, {0}, max_bits - 7, "maximum aligned total");
        check_overflow({max_bits}, true, "padding overflow");
        check_overflow({max_bits, 1}, false, "sum overflow");
        check_overflow({max_bits - 7, 1}, true, "padded sum overflow");
    } catch (const std::exception& error) {
        std::cerr << "Q09: " << error.what() << '\n';
        return 1;
    }
}
