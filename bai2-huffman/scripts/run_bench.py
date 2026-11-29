#!/usr/bin/env python3
"""Chạy benchmark (T3-06 / T3-10 / T3-11, TV3).

Với mỗi file dữ liệu và mỗi cấu hình (mode/threads/chunk/schedule/boundary), chạy nén rồi giải nén `--reps` lần,
đọc thời gian theo pha do chương trình ghi (--timing-csv), kiểm tra round-trip bằng SHA-256, rồi xuất:
  --out      CSV từng lần chạy (thô)
  --summary  CSV tóm tắt: median, min, max, Q1, Q3, IQR, độ lệch chuẩn của t_total, speed, tỉ lệ nén
  --env      JSON môi trường (CPU, lõi, RAM, OS, compiler, cờ, commit/tag, biến OpenMP)

Ví dụ:
  python3 scripts/run_bench.py --bin build/huffman --data-dir data/generated --threads 1,2,4,8 \\
      --chunks 1048576 --reps 5 --require-tag v1.0 --out results/bench_raw.csv \\
      --summary results/bench_summary.csv --env results/env.json

Quy tắc đề + kế hoạch: >= 5 lần/cấu hình; đo bản tuần tự thuần (mode=seq) và bản song song với 1 thread; chạy trên mã đóng băng.
"""
import argparse
import csv
import glob
import hashlib
import json
import os
import platform
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

TIME_COLS = ["t_io_read", "t_hist", "t_tree", "t_encode", "t_decode", "t_io_write", "t_total"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def run(cmd, env=None):
    return subprocess.run(cmd, capture_output=True, text=True, env=env)


def git(*args):
    try:
        r = subprocess.run(["git", *args], capture_output=True, text=True)
        return r.stdout.strip() if r.returncode == 0 else ""
    except FileNotFoundError:
        return ""


def collect_env(bin_path):
    env = {
        "date": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "platform": platform.platform(),
        "python": platform.python_version(),
        "logical_cpus": os.cpu_count(),
        "git_commit": git("rev-parse", "HEAD"),
        "git_tag_exact": git("describe", "--tags", "--exact-match"),
        "git_dirty": bool(git("status", "--porcelain")),
        "omp_env": {k: os.environ.get(k) for k in ("OMP_NUM_THREADS", "OMP_PROC_BIND", "OMP_PLACES", "OMP_SCHEDULE")},
        "binary": os.path.abspath(bin_path),
    }
    try:
        for line in open("/proc/cpuinfo"):
            if line.startswith("model name"):
                env["cpu_model"] = line.split(":", 1)[1].strip()
                break
        for line in open("/proc/meminfo"):
            if line.startswith("MemTotal"):
                env["mem_total_kb"] = int(line.split()[1])
                break
    except OSError:
        pass
    if shutil.which("lscpu"):
        out = run(["lscpu"]).stdout
        for key in ("Thread(s) per core", "Core(s) per socket", "Socket(s)", "CPU max MHz", "L3 cache"):
            for line in out.splitlines():
                if line.startswith(key + ":"):
                    env["lscpu_" + key] = line.split(":", 1)[1].strip()
    for comp in ("c++", "g++", "clang++"):
        if shutil.which(comp):
            env["compiler"] = run([comp, "--version"]).stdout.splitlines()[0]
            break
    cache = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(bin_path))), "build", "CMakeCache.txt")
    for cand in (os.path.join(os.path.dirname(os.path.abspath(bin_path)), "CMakeCache.txt"), cache):
        if os.path.exists(cand):
            for line in open(cand):
                if line.startswith(("CMAKE_BUILD_TYPE", "CMAKE_CXX_FLAGS", "CMAKE_CXX_COMPILER:")):
                    env.setdefault("cmake_cache", []).append(line.strip())
            break
    return env


def quartiles(xs):
    if len(xs) < 2:
        return xs[0], xs[0]
    q = statistics.quantiles(xs, n=4, method="inclusive")
    return q[0], q[2]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bin", default="build/huffman")
    ap.add_argument("--data-dir", default="data/generated")
    ap.add_argument("--files", nargs="*", help="danh sách file cụ thể (mặc định: *.bin trong --data-dir)")
    ap.add_argument("--modes", default="seq,par")
    ap.add_argument("--threads", default="1,2,4,8", help="danh sách, áp dụng cho mode par")
    ap.add_argument("--chunks", default="1048576")
    ap.add_argument("--schedules", default="static")
    ap.add_argument("--boundaries", default="pad")
    ap.add_argument("--reps", type=int, default=5)
    ap.add_argument("--require-tag", help="từ chối chạy nếu HEAD không đúng tag này (ví dụ v1.0) hoặc cây làm việc bị sửa")
    ap.add_argument("--allow-dirty", action="store_true")
    ap.add_argument("--out", default="results/bench_raw.csv")
    ap.add_argument("--summary", default="results/bench_summary.csv")
    ap.add_argument("--env", default="results/env.json")
    a = ap.parse_args()

    if a.reps < 5:
        print("Cảnh báo: đề yêu cầu >= 5 lần/cấu hình (đang dùng %d)." % a.reps, file=sys.stderr)
    if not os.path.isfile(a.bin):
        sys.exit(f"Không thấy {a.bin} — build trước.")
    if a.require_tag:
        tag = git("describe", "--tags", "--exact-match")
        if tag != a.require_tag:
            sys.exit(f"HEAD không phải tag {a.require_tag} (hiện: {tag or 'không có tag'}). Benchmark chính thức phải chạy trên mã đóng băng.")
        if git("status", "--porcelain") and not a.allow_dirty:
            sys.exit("Cây làm việc có thay đổi chưa commit; commit/stash hoặc dùng --allow-dirty (không khuyến nghị).")

    files = a.files or sorted(glob.glob(os.path.join(a.data_dir, "*.bin")))
    if not files:
        sys.exit(f"Không có file dữ liệu trong {a.data_dir} (chạy scripts/gen_data.py).")

    configs = []
    for mode in a.modes.split(","):
        ths = [1] if mode == "seq" else [int(x) for x in a.threads.split(",")]
        for th in ths:
            for ch in [int(x) for x in a.chunks.split(",")]:
                for sch in a.schedules.split(","):
                    for bd in a.boundaries.split(","):
                        configs.append((mode, th, ch, sch, bd))

    for p in (a.out, a.summary, a.env):
        os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    json.dump(collect_env(a.bin), open(a.env, "w"), indent=2, ensure_ascii=False)

    raw_cols = ["file", "type", "size_bytes", "mode", "threads", "chunk", "schedule", "boundary", "op", "rep",
                "input_bytes", "output_bytes", "verified"] + TIME_COLS
    rows = []
    tmp = tempfile.mkdtemp(prefix="huf_bench_")
    try:
        total_runs = len(files) * len(configs) * a.reps * 2
        done = 0
        for path in files:
            fname = os.path.basename(path)
            ftype = fname.split("_")[0]
            size = os.path.getsize(path)
            ref = sha256(path)
            for mode, th, ch, sch, bd in configs:
                comp = os.path.join(tmp, "x.huf"); dec = os.path.join(tmp, "x.dec")
                common = ["--mode", mode, "--threads", str(th), "--chunk", str(ch), "--schedule", sch, "--boundary", bd]
                for op in ("compress", "decompress"):
                    for rep in range(1, a.reps + 1):
                        tcsv = os.path.join(tmp, "t.csv")
                        if os.path.exists(tcsv):
                            os.remove(tcsv)
                        if op == "compress":
                            cmd = [a.bin, "compress", "--in", path, "--out", comp, *common, "--timing-csv", tcsv]
                        else:
                            cmd = [a.bin, "decompress", "--in", comp, "--out", dec, *common, "--timing-csv", tcsv]
                        r = run(cmd)
                        if r.returncode != 0:
                            sys.exit(f"Lỗi khi chạy: {' '.join(cmd)}\n{r.stderr}")
                        with open(tcsv) as f:
                            rec = next(csv.DictReader(f))
                        verified = ""
                        if op == "decompress":
                            verified = "yes" if sha256(dec) == ref else "NO"
                            if verified == "NO":
                                sys.exit(f"Round-trip SAI với {fname} {common}")
                        rows.append({"file": fname, "type": ftype, "size_bytes": size, "mode": mode, "threads": th,
                                     "chunk": ch, "schedule": sch, "boundary": bd, "op": op, "rep": rep,
                                     "input_bytes": rec["input_bytes"], "output_bytes": rec["output_bytes"],
                                     "verified": verified, **{c: rec[c] for c in TIME_COLS}})
                        done += 1
                    print(f"[{done}/{total_runs}] {fname} {mode} th={th} chunk={ch} {sch}/{bd} {op}", flush=True)
                if os.path.exists(comp): os.remove(comp)
                if os.path.exists(dec): os.remove(dec)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    with open(a.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=raw_cols, lineterminator="\n"); w.writeheader(); w.writerows(rows)

    # ---- tóm tắt ----
    groups = {}
    for r in rows:
        groups.setdefault((r["file"], r["type"], r["size_bytes"], r["mode"], r["threads"], r["chunk"],
                           r["schedule"], r["boundary"], r["op"]), []).append(r)
    sum_cols = ["file", "type", "size_bytes", "mode", "threads", "chunk", "schedule", "boundary", "op", "n",
                "median_total", "min_total", "max_total", "q1_total", "q3_total", "iqr_total", "std_total",
                "median_compute", "throughput_MBps", "compress_ratio"]
    out_rows = []
    for key, rs in groups.items():
        tot = [float(x["t_total"]) for x in rs]
        comp = [float(x["t_encode" if key[8] == "compress" else "t_decode"]) for x in rs]
        q1, q3 = quartiles(tot)
        med = statistics.median(tot)
        size = int(key[2])
        ratio = ""
        if key[8] == "compress":
            ratio = float(rs[0]["output_bytes"]) / size if size else ""
        out_rows.append(dict(zip(sum_cols[:9], key), n=len(tot), median_total=med, min_total=min(tot),
                             max_total=max(tot), q1_total=q1, q3_total=q3, iqr_total=q3 - q1,
                             std_total=statistics.stdev(tot) if len(tot) > 1 else 0.0,
                             median_compute=statistics.median(comp),
                             throughput_MBps=(size / 1e6) / med if med > 0 else "", compress_ratio=ratio))
    with open(a.summary, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=sum_cols, lineterminator="\n"); w.writeheader(); w.writerows(out_rows)
    print(f"Đã ghi {a.out}, {a.summary}, {a.env}")


if __name__ == "__main__":
    main()
