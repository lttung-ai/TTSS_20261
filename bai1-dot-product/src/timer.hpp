#pragma once
// Đồng hồ đo thời gian (đơn vị: giây). Dùng omp_get_wtime để khớp với mã đo sẵn có của nhóm.
#include <omp.h>

namespace dot {
class Stopwatch {
public:
    Stopwatch() : t0_(omp_get_wtime()) {}
    double seconds() const { return omp_get_wtime() - t0_; }
    void reset() { t0_ = omp_get_wtime(); }
private:
    double t0_;
};
} // namespace dot
