#!/usr/bin/env python3
"""Sinh dữ liệu thử nghiệm có hạt giống (T3-02, TV3).

Bốn loại: text | random | skewed | binary.
  python3 scripts/gen_data.py --samples
  python3 scripts/gen_data.py --type text --size 100MB --out data/generated/text_100MB.bin [--seed 1]

Lưu ý: nén Huffman bậc 0 chỉ phụ thuộc phân phối tần suất byte, nên các loại này khác nhau chủ yếu ở phân phối đó.
Đây không phải dữ liệu thực; nếu dùng bộ dữ liệu công khai, ghi nguồn/giấy phép trong THIRD_PARTY.md.
"""
import argparse
import os
import sys

import numpy as np

BLOCK = 4 * 1024 * 1024  # sinh theo khối 4 MiB để không tốn RAM với file lớn


def parse_size(s: str) -> int:
    s = s.strip().upper()
    for suf, mul in (("GB", 1 << 30), ("MB", 1 << 20), ("KB", 1 << 10), ("B", 1)):
        if s.endswith(suf):
            return int(float(s[: -len(suf)]) * mul)
    return int(s)


def gen_text(rng, n):
    # Từ giả lập theo phân phối kiểu Zipf; gần giống văn bản tiếng Anh ở chỗ chữ thường + dấu cách chiếm ưu thế.
    vocab_rng = np.random.default_rng(12345)
    letters = np.frombuffer(b"etaoinshrdlcumwfgypbvkjxqz", dtype=np.uint8)
    lw = 1.0 / np.arange(1, len(letters) + 1) ** 0.9
    lw /= lw.sum()
    vocab = []
    for _ in range(2000):
        L = int(vocab_rng.integers(2, 10))
        vocab.append(bytes(vocab_rng.choice(letters, size=L, p=lw)))
    zw = 1.0 / np.arange(1, len(vocab) + 1)
    zw /= zw.sum()
    out = bytearray()
    while len(out) < n:
        idx = rng.choice(len(vocab), size=max(1, (n - len(out)) // 5 + 16), p=zw)
        out += b" ".join(vocab[i] for i in idx) + b" "
    return bytes(out[:n])


def gen_random(rng, n):
    return rng.integers(0, 256, size=n, dtype=np.uint8).tobytes()


def gen_skewed(rng, n, perm):
    # Phân phối hình học rất lệch: vài byte chiếm gần hết.
    p = 0.55 ** np.arange(256)
    p /= p.sum()
    sym = rng.choice(256, size=n, p=p)
    return perm[sym].astype(np.uint8).tobytes()


def gen_binary(rng, n):
    # Dãy số nguyên 32-bit biến thiên chậm (giống dữ liệu nhị phân có cấu trúc): byte cao lặp nhiều.
    cnt = (n + 3) // 4
    steps = rng.integers(0, 64, size=cnt, dtype=np.uint32)
    vals = np.cumsum(steps, dtype=np.uint64).astype(np.uint32)
    return vals.astype("<u4").tobytes()[:n]


def generate(kind, size, out, seed):
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    rng_perm = np.random.default_rng(seed + 999)
    perm = rng_perm.permutation(256)
    written, block_id = 0, 0
    with open(out, "wb") as f:
        while written < size:
            n = min(BLOCK, size - written)
            rng = np.random.default_rng([seed, block_id])
            if kind == "text":
                data = gen_text(rng, n)
            elif kind == "random":
                data = gen_random(rng, n)
            elif kind == "skewed":
                data = gen_skewed(rng, n, perm)
            elif kind == "binary":
                data = gen_binary(rng, n)
            else:
                raise ValueError(kind)
            f.write(data)
            written += len(data)
            block_id += 1
    return written


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--type", choices=["text", "random", "skewed", "binary"])
    ap.add_argument("--size", help="ví dụ 64KB, 100MB, 1GB")
    ap.add_argument("--out")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--samples", action="store_true", help="sinh dữ liệu mẫu nhỏ vào data/sample/")
    a = ap.parse_args()

    if a.samples:
        root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "sample")
        for kind in ("text", "random", "skewed", "binary"):
            path = os.path.join(root, f"{kind}_256KB.bin")
            n = generate(kind, 256 * 1024, path, a.seed)
            print(f"{path}: {n} byte")
        return 0
    if not (a.type and a.size and a.out):
        ap.error("cần --type, --size, --out (hoặc dùng --samples)")
    n = generate(a.type, parse_size(a.size), a.out, a.seed)
    print(f"{a.out}: {n} byte")
    return 0


if __name__ == "__main__":
    sys.exit(main())
