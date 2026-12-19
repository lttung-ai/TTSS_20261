#pragma once
// Sinh vector ngẫu nhiên TẤT ĐỊNH theo (seed, stream, chỉ số): kết quả không phụ thuộc số thread,
// nên mọi cấu hình đều tính trên đúng cùng dữ liệu (tái lập được).
// Tên hàm khớp mã đã có (generateRandomVector_parallel, writeVectorToFile); thêm tham số seed/stream.
#include <cstddef>
#include <cstdint>
#include <string>
#include <vector>

namespace dot {

std::vector<double> generateRandomVector_parallel(std::size_t n, double lo, double hi, int threads,
                                                  std::uint64_t seed = 1, std::uint64_t stream = 0);

// Ghi mỗi phần tử một dòng. precision = số chữ số có nghĩa; 17 để round-trip chính xác.
void writeVectorToFile(const std::string& path, const std::vector<double>& v, int precision = 17);

// Đọc file mỗi dòng một số thực, chấp nhận BOM UTF-8. Ném std::runtime_error nếu không mở được hoặc sai định dạng.
std::vector<double> readVectorFromFile(const std::string& path);

} // namespace dot
