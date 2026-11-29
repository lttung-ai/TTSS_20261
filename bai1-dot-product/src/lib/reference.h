#pragma once
// Đáp án tham chiếu để KIỂM ĐÚNG (không dùng để đo thời gian): cộng bù Neumaier trong long double.
#include <cstddef>

namespace dot {

// Giá trị tham chiếu của sum a[i]*b[i].
long double dot_reference(const double* a, const double* b, std::size_t n);

// sum |a[i]*b[i]| — dùng để chặn sai số làm tròn cho phép kiểm: |lỗi| <= n * u * sum|ab|, u = 2^-53.
long double abs_dot(const double* a, const double* b, std::size_t n);

} // namespace dot
