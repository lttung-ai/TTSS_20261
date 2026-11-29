#include "lib/reference.h"
#include <cmath>

namespace dot {

long double dot_reference(const double* a, const double* b, std::size_t n) {
    long double sum = 0.0L, c = 0.0L;  // Neumaier
    for (std::size_t i = 0; i < n; ++i) {
        long double x = static_cast<long double>(a[i]) * static_cast<long double>(b[i]);
        long double t = sum + x;
        if (std::fabs(sum) >= std::fabs(x)) c += (sum - t) + x;
        else                                c += (x - t) + sum;
        sum = t;
    }
    return sum + c;
}

long double abs_dot(const double* a, const double* b, std::size_t n) {
    long double s = 0.0L;
    for (std::size_t i = 0; i < n; ++i)
        s += std::fabs(static_cast<long double>(a[i]) * static_cast<long double>(b[i]));
    return s;
}

} // namespace dot
