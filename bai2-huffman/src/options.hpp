#pragma once
#include <cstdint>
#include <string>

namespace huf {
struct Options {
    bool compress = true;
    bool par = false;
    int threads = 0;                 // 0 = để OpenMP quyết định (chỉ dùng khi par)
    uint32_t chunk = 1u << 20;       // byte dữ liệu gốc mỗi chunk
    std::string schedule = "static"; // static | dynamic cho các vòng lặp theo chunk
    std::string boundary = "pad";    // căn byte cho từng chunk (chế độ của CLI)
    std::string in_path, out_path, timing_csv;
};
} // namespace huf
