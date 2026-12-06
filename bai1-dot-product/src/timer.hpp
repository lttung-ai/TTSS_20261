#pragma once
// Đồng hồ đơn điệu để đo thời gian của cả các lần chạy dưới một mili-giây.
#include <chrono>

namespace dot {
class Stopwatch {
public:
    Stopwatch() : t0_(Clock::now()) {}
    double seconds() const { return std::chrono::duration<double>(Clock::now() - t0_).count(); }
    void reset() { t0_ = Clock::now(); }
private:
    using Clock = std::chrono::steady_clock;
    Clock::time_point t0_;
};
} // namespace dot
