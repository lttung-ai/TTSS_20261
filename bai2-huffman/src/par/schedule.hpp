#pragma once

#include <omp.h>
#include <stdexcept>
#include <string_view>

namespace huf {

// schedule(runtime) dùng thiết lập của luồng gọi. Khôi phục khi pha kết thúc.
class ScopedChunkSchedule {
public:
    explicit ScopedChunkSchedule(std::string_view schedule) {
        if (schedule != "static" && schedule != "dynamic") {
            throw std::invalid_argument("lịch chia chunk phải là static hoặc dynamic");
        }
        omp_get_schedule(&previous_, &previous_chunk_);
        if (schedule == "dynamic") {
            omp_set_schedule(omp_sched_dynamic, 1);
        } else {
            omp_set_schedule(omp_sched_static, 0);
        }
    }

    ~ScopedChunkSchedule() { omp_set_schedule(previous_, previous_chunk_); }
    ScopedChunkSchedule(const ScopedChunkSchedule&) = delete;
    ScopedChunkSchedule& operator=(const ScopedChunkSchedule&) = delete;

private:
    omp_sched_t previous_;
    int previous_chunk_;
};

} // namespace huf
