#pragma once
#include <cstdint>
#include <string>

namespace huf {
struct Options {
    bool compress = true;
    bool par = false;
    int threads = 0;                 // 0 = để OpenMP quyết định (chỉ dùng khi par)
    uint32_t chunk = 1u << 20;       // byte dữ liệu gốc mỗi chunk
    std::string schedule = "static"; // static | dynamic
    std::string boundary = "pad";    // pad | or
    std::string in_path, out_path, timing_csv;
};
} // namespace huf
