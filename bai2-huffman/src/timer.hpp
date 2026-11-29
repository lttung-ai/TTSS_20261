#pragma once
// Đo thời gian theo pha (T3-05, TV3). Dùng đồng hồ đơn điệu; đơn vị: giây.
#include <chrono>
#include <cstdint>
#include <fstream>
#include <string>

namespace huf {

struct PhaseTimes {
    double io_read = 0, hist = 0, tree = 0, encode = 0, decode = 0, io_write = 0, total = 0;
};

class Stopwatch {
public:
    Stopwatch() : t0_(clock::now()) {}
    double seconds() const { return std::chrono::duration<double>(clock::now() - t0_).count(); }
    void reset() { t0_ = clock::now(); }
private:
    using clock = std::chrono::steady_clock;
    clock::time_point t0_;
};

// Cộng thời gian vào *slot khi ra khỏi phạm vi.
class ScopedTimer {
public:
    explicit ScopedTimer(double& slot) : slot_(slot) {}
    ~ScopedTimer() { slot_ += sw_.seconds(); }
    ScopedTimer(const ScopedTimer&) = delete;
    ScopedTimer& operator=(const ScopedTimer&) = delete;
private:
    double& slot_;
    Stopwatch sw_;
};

struct RunInfo {
    std::string mode, schedule, boundary, op;
    int threads = 1;
    uint32_t chunk = 0;
    uint64_t input_bytes = 0, output_bytes = 0;
};

// Thêm 1 dòng vào CSV (tự ghi header nếu file chưa có / rỗng). Cột phải khớp scripts/run_bench.py.
inline void append_timing_csv(const std::string& path, const RunInfo& r, const PhaseTimes& t) {
    bool need_header = true;
    { std::ifstream f(path, std::ios::binary); if (f && f.peek() != std::ifstream::traits_type::eof()) need_header = false; }
    std::ofstream out(path, std::ios::app);
    if (!out) return;
    if (need_header)
        out << "mode,threads,chunk,schedule,boundary,op,input_bytes,output_bytes,"
               "t_io_read,t_hist,t_tree,t_encode,t_decode,t_io_write,t_total\n";
    out.precision(9);
    out << r.mode << ',' << r.threads << ',' << r.chunk << ',' << r.schedule << ',' << r.boundary << ','
        << r.op << ',' << r.input_bytes << ',' << r.output_bytes << ','
        << t.io_read << ',' << t.hist << ',' << t.tree << ',' << t.encode << ',' << t.decode << ','
        << t.io_write << ',' << t.total << '\n';
}

} // namespace huf
