#!/usr/bin/env python3
"""Chạy benchmark bài tích vô hướng (T P1-09 / P1-10, TV3).

Mỗi cấu hình (variant, n, threads, block) được chạy `--reps` LẦN TIẾN TRÌNH riêng (mặc định 5), mỗi lần có khởi động nóng
(--warmup) rồi đo `--inproc-reps` lần phép tính; chương trình ghi t_init / t_io_read / t_compute / t_total.
Xuất:
  --out      CSV từng lần chạy (thô)
  --summary  CSV tóm tắt: median, min, max, Q1, Q3, IQR, độ lệch chuẩn của t_compute và t_total; GFLOPS; băng thông (GB/s)
  --env      JSON môi trường (CPU, lõi, RAM, OS, compiler, cờ, commit/tag, biến OpenMP)

Ví dụ:
  python3 scripts/run_bench.py --bin build/dotprod --sizes 1000000,10000000,100000000 --threads 1,2,4,8 \\
      --reps 5 --require-tag bai1-v1.0 --out results/bench_raw.csv --summary results/bench_summary.csv --env results/env.json

Lưu ý: tích vô hướng bị giới hạn bởi băng thông bộ nhớ (mỗi phần tử đọc 16 byte, 2 phép tính) — xem docs/02_variants_accuracy.md.
Mỗi vector n phần tử double = 8n byte; n=1e8 cần ~1.6 GB RAM cho hai vector: chọn kích thước lớn nhất vừa RAM máy đo.
"""
import argparse
import csv
import json
import os
import platform
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

RAW_COLS = ["variant", "n", "threads", "block", "seed", "proc_rep", "rep", "t_init", "t_io_read", "t_compute", "t_total", "result"]


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def git(*args):
    try:
        r = subprocess.run(["git", *args], capture_output=True, text=True)
        return r.stdout.strip() if r.returncode == 0 else ""
    except FileNotFoundError:
        return ""


def collect_env(bin_path):
    env = {
        "date": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "platform": platform.platform(), "python": platform.python_version(),
        "logical_cpus": os.cpu_count(), "git_commit": git("rev-parse", "HEAD"),
        "git_tag_exact": git("describe", "--tags", "--exact-match"), "git_dirty": bool(git("status", "--porcelain")),
        "omp_env": {k: os.environ.get(k) for k in ("OMP_NUM_THREADS", "OMP_PROC_BIND", "OMP_PLACES", "OMP_SCHEDULE")},
        "binary": os.path.abspath(bin_path),
    }
    try:
        for line in open("/proc/cpuinfo"):
            if line.startswith("model name"):
                env["cpu_model"] = line.split(":", 1)[1].strip(); break
        for line in open("/proc/meminfo"):
            if line.startswith("MemTotal"):
                env["mem_total_kb"] = int(line.split()[1]); break
    except OSError:
        pass
    if shutil.which("lscpu"):
        out = run(["lscpu"]).stdout
        for key in ("Thread(s) per core", "Core(s) per socket", "Socket(s)", "CPU max MHz", "L2 cache", "L3 cache"):
            for line in out.splitlines():
                if line.startswith(key + ":"):
                    env["lscpu_" + key] = line.split(":", 1)[1].strip()
    for comp in ("c++", "g++", "clang++"):
        if shutil.which(comp):
            env["compiler"] = run([comp, "--version"]).stdout.splitlines()[0]; break
    cands = [os.path.join(os.path.dirname(os.path.abspath(bin_path)), "CMakeCache.txt")]
    for cand in cands:
        if os.path.exists(cand):
            for line in open(cand):
                if line.startswith(("CMAKE_BUILD_TYPE", "CMAKE_CXX_FLAGS", "CMAKE_CXX_COMPILER:")):
                    env.setdefault("cmake_cache", []).append(line.strip())
    return env


def quartiles(xs):
    if len(xs) < 2:
        return xs[0], xs[0]
    q = statistics.quantiles(xs, n=4, method="inclusive")
    return q[0], q[2]


def stats(prefix, xs):
    q1, q3 = quartiles(xs)
    return {f"median_{prefix}": statistics.median(xs), f"min_{prefix}": min(xs), f"max_{prefix}": max(xs),
            f"q1_{prefix}": q1, f"q3_{prefix}": q3, f"iqr_{prefix}": q3 - q1,
            f"std_{prefix}": statistics.stdev(xs) if len(xs) > 1 else 0.0}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bin", default="build/dotprod")
    ap.add_argument("--variants", default="seq,omp,simd,block_simd")
    ap.add_argument("--sizes", default="1000000,10000000,100000000")
    ap.add_argument("--threads", default="1,2,4,8", help="áp dụng cho các biến thể song song; seq luôn 1")
    ap.add_argument("--blocks", default="0", help="danh sách block size cho block_simd (0 = mặc định)")
    ap.add_argument("--reps", type=int, default=5, help="số lần chạy TIẾN TRÌNH cho mỗi cấu hình (>= 5)")
    ap.add_argument("--inproc-reps", type=int, default=1, help="số lần đo phép tính trong 1 tiến trình")
    ap.add_argument("--warmup", type=int, default=1)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--no-verify", action="store_true", help="bỏ kiểm đúng (--verify) trong mỗi lần chạy")
    ap.add_argument("--require-tag", help="từ chối chạy nếu HEAD không đúng tag này (ví dụ bai1-v1.0) hoặc cây làm việc bị sửa")
    ap.add_argument("--allow-dirty", action="store_true")
    ap.add_argument("--out", default="results/bench_raw.csv")
    ap.add_argument("--summary", default="results/bench_summary.csv")
    ap.add_argument("--env", default="results/env.json")
    a = ap.parse_args()

    if a.reps < 5:
        print("Cảnh báo: đề yêu cầu >= 5 lần/cấu hình (đang dùng %d)." % a.reps, file=sys.stderr)
    sizes = [int(x) for x in a.sizes.split(",")]
    if len(sizes) < 3:
        print("Cảnh báo: đề yêu cầu >= 3 kích thước dữ liệu (đang dùng %d)." % len(sizes), file=sys.stderr)
    if not os.path.isfile(a.bin):
        sys.exit(f"Không thấy {a.bin} — build trước.")
    if a.require_tag:
        tag = git("describe", "--tags", "--exact-match")
        if tag != a.require_tag:
            sys.exit(f"HEAD không phải tag {a.require_tag} (hiện: {tag or 'không có tag'}). Benchmark chính thức phải chạy trên mã đóng băng.")
        if git("status", "--porcelain") and not a.allow_dirty:
            sys.exit("Cây làm việc có thay đổi chưa commit; commit/stash hoặc dùng --allow-dirty (không khuyến nghị).")

    configs = []
    for var in a.variants.split(","):
        ths = [1] if var == "seq" else [int(x) for x in a.threads.split(",")]
        blks = [int(x) for x in a.blocks.split(",")] if var == "block_simd" else [0]
        for n in sizes:
            for th in ths:
                for blk in blks:
                    configs.append((var, n, th, blk))

    for p in (a.out, a.summary, a.env):
        os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    json.dump(collect_env(a.bin), open(a.env, "w"), indent=2, ensure_ascii=False)

    rows = []
    tmp = tempfile.mkdtemp(prefix="dot_bench_")
    try:
        total = len(configs) * a.reps
        done = 0
        for var, n, th, blk in configs:
            for pr in range(1, a.reps + 1):
                tcsv = os.path.join(tmp, "t.csv")
                if os.path.exists(tcsv):
                    os.remove(tcsv)
                cmd = [a.bin, "--variant", var, "--n", str(n), "--threads", str(th), "--block", str(blk), "--seed", str(a.seed),
                       "--reps", str(a.inproc_reps), "--warmup", str(a.warmup), "--timing-csv", tcsv]
                if not a.no_verify:
                    cmd.append("--verify")
                r = run(cmd)
                if r.returncode != 0:
                    sys.exit(f"Lỗi khi chạy: {' '.join(cmd)}\n{r.stdout}\n{r.stderr}")
                with open(tcsv) as f:
                    for rec in csv.DictReader(f):
                        rows.append({"variant": var, "n": n, "threads": th, "block": blk, "seed": a.seed, "proc_rep": pr,
                                     "rep": rec["rep"], "t_init": rec["t_init"], "t_io_read": rec["t_io_read"],
                                     "t_compute": rec["t_compute"], "t_total": rec["t_total"], "result": rec["result"]})
                done += 1
            print(f"[{done}/{total}] {var} n={n} threads={th} block={blk}", flush=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    with open(a.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=RAW_COLS, lineterminator="\n"); w.writeheader(); w.writerows(rows)

    groups = {}
    for r in rows:
        groups.setdefault((r["variant"], r["n"], r["threads"], r["block"]), []).append(r)
    sum_cols = ["variant", "n", "threads", "block", "samples"]
    for pre in ("compute", "total"):
        sum_cols += [f"{k}_{pre}" for k in ("median", "min", "max", "q1", "q3", "iqr", "std")]
    sum_cols += ["gflops", "bandwidth_GBps"]
    out_rows = []
    for (var, n, th, blk), rs in groups.items():
        tc = [float(x["t_compute"]) for x in rs]
        tt = [float(x["t_total"]) for x in rs]
        row = {"variant": var, "n": n, "threads": th, "block": blk, "samples": len(tc)}
        row.update(stats("compute", tc)); row.update(stats("total", tt))
        med = row["median_compute"]
        row["gflops"] = (2.0 * n / med) / 1e9 if med > 0 else ""
        row["bandwidth_GBps"] = (16.0 * n / med) / 1e9 if med > 0 else ""   # đọc a[i], b[i]: 2 x 8 byte
        out_rows.append(row)
    with open(a.summary, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=sum_cols, lineterminator="\n"); w.writeheader(); w.writerows(out_rows)
    print(f"Đã ghi {a.out}, {a.summary}, {a.env}")


if __name__ == "__main__":
    main()
