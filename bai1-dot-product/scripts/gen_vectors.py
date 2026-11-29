#!/usr/bin/env python3
"""Sinh dữ liệu mẫu nhỏ cho bài tích vô hướng (T P1-08, TV3) + đáp án độc lập bằng math.fsum.

  python3 scripts/gen_vectors.py            # ghi data/sample/*.txt và data/sample/expected.json

Mỗi bộ gồm 2 file (mỗi dòng một số, %.17g để đọc lại chính xác) và đáp án chính xác (fsum của các tích a[i]*b[i]).
Dữ liệu lớn KHÔNG cần file: chương trình tự sinh vector tất định theo (--n, --seed).
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "data", "sample")


def write_vec(path, v):
    with open(path, "w") as f:
        for x in v:
            f.write("%.17g\n" % x)


def main():
    os.makedirs(OUT, exist_ok=True)
    rng = np.random.default_rng(2026)
    sets = {}
    sets["uniform_1000"] = (rng.uniform(0, 100, 1000), rng.uniform(0, 100, 1000))
    a = rng.uniform(0.5, 1.5, 5000); a[::2] *= -1
    sets["cancel_5000"] = (a, rng.uniform(0.5, 1.5, 5000))
    sets["integers_2000"] = (np.arange(2000) % 1000 + 0.0, np.arange(2000) % 7 + 0.0)
    sets["tiny_7"] = (np.array([1.5, -2.0, 3.25, 0.0, 4.0, -1.0, 2.5]), np.array([2.0, 4.0, -1.0, 9.0, 0.5, 3.0, 2.0]))

    expected = {}
    for name, (a, b) in sets.items():
        write_vec(os.path.join(OUT, f"{name}_a.txt"), a)
        write_vec(os.path.join(OUT, f"{name}_b.txt"), b)
        prods = [float(x) * float(y) for x, y in zip(a, b)]
        expected[name] = {
            "n": len(prods),
            "exact_sum": math.fsum(prods),                      # tổng chính xác của các tích đã làm tròn
            "abs_sum": math.fsum(abs(p) for p in prods),        # để chặn sai số n*u*sum|ab|
        }
    with open(os.path.join(OUT, "expected.json"), "w") as f:
        json.dump(expected, f, indent=2)
    for k, v in expected.items():
        print(f"{k}: n={v['n']} exact_sum={v['exact_sum']!r}")


if __name__ == "__main__":
    sys.exit(main())
