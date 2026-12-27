#!/usr/bin/env python3
"""Vẽ biểu đồ từ CSV tóm tắt của run_bench.py (T3-12 / T3-13, TV3). Chỉ vẽ từ số liệu thật trong CSV.

  python3 scripts/plot.py --summary results/bench_summary.csv --out results/figures

Sinh (cho từng loại dữ liệu x thao tác): speedup, efficiency, throughput (MB/s), và compression ratio.
Speedup = median t_total của bản tuần tự thuần (mode=seq, cùng file/op/chunk) / median t_total của cấu hình song song.
Thanh sai số = khoảng min–max của t_total quy đổi sang speedup.
"""
import argparse
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def label_size(b):
    b = int(b)
    for unit, mul in (("GiB", 1 << 30), ("MiB", 1 << 20), ("KiB", 1 << 10)):
        if b >= mul:
            return f"{b / mul:g}{unit}"
    return f"{b}B"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--summary", default="results/bench_summary.csv")
    ap.add_argument("--out", default="results/figures")
    ap.add_argument("--schedule", default=None, help="lọc theo schedule (mặc định: tất cả)")
    ap.add_argument("--boundary", default=None, help="lọc theo boundary (mặc định: tất cả)")
    a = ap.parse_args()

    df = pd.read_csv(a.summary)
    if a.schedule: df = df[(df["schedule"] == a.schedule) | (df["mode"] == "seq")]
    if a.boundary: df = df[(df["boundary"] == a.boundary) | (df["mode"] == "seq")]
    os.makedirs(a.out, exist_ok=True)

    seq = df[df["mode"] == "seq"].set_index(["file", "op", "chunk"])
    par = df[df["mode"] == "par"].copy()
    if seq.empty or par.empty:
        sys.exit("Cần cả dòng mode=seq và mode=par trong summary.")

    def base(r, col):
        return seq.loc[(r["file"], r["op"], r["chunk"]), col]

    par["speedup"] = par.apply(lambda r: base(r, "median_total") / r["median_total"], axis=1)
    par["speedup_lo"] = par.apply(lambda r: base(r, "median_total") / r["max_total"], axis=1)
    par["speedup_hi"] = par.apply(lambda r: base(r, "median_total") / r["min_total"], axis=1)
    par["efficiency"] = par["speedup"] / par["threads"]
    par["size_label"] = par["size_bytes"].map(label_size)

    made = []
    for (ftype, op), g in par.groupby(["type", "op"]):
        for metric, ylabel, fname in (("speedup", "Speedup (so với bản tuần tự)", "speedup"),
                                      ("efficiency", "Efficiency = speedup / thread", "efficiency"),
                                      ("throughput_MBps", "Throughput (MB/s, dữ liệu gốc)", "throughput")):
            fig, ax = plt.subplots(figsize=(6, 4))
            for (size, sched, bd, chunk), gg in g.groupby(["size_label", "schedule", "boundary", "chunk"]):
                gg = gg.sort_values("threads")
                lab = f"{size}, chunk={chunk}, {sched}/{bd}"
                if metric == "speedup":
                    yerr = [gg["speedup"] - gg["speedup_lo"], gg["speedup_hi"] - gg["speedup"]]
                    ax.errorbar(gg["threads"], gg["speedup"], yerr=yerr, marker="o", capsize=3, label=lab)
                else:
                    ax.plot(gg["threads"], gg[metric], marker="o", label=lab)
            if metric == "speedup":
                tmax = g["threads"].max()
                ax.plot([1, tmax], [1, tmax], "k--", linewidth=0.8, label="lý tưởng")
            ax.set_xlabel("Số thread"); ax.set_ylabel(ylabel)
            ax.set_title(f"{fname} — dữ liệu {ftype}, {op}")
            ax.set_xticks(sorted(g["threads"].unique()))
            ax.grid(alpha=0.3); ax.legend(fontsize=7)
            path = os.path.join(a.out, f"{fname}_{ftype}_{op}.png")
            fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)
            made.append(path)

    comp = df[(df["op"] == "compress") & (df["mode"] == "seq")].dropna(subset=["compress_ratio"])
    if not comp.empty:
        fig, ax = plt.subplots(figsize=(6, 4))
        comp = comp.copy(); comp["size_label"] = comp["size_bytes"].map(label_size)
        for ftype, g in comp.groupby("type"):
            g = g.sort_values("size_bytes")
            ax.plot(g["size_label"], g["compress_ratio"], marker="o", label=ftype)
        ax.set_xlabel("Kích thước dữ liệu"); ax.set_ylabel("Tỉ lệ nén (nén / gốc)")
        ax.set_title("Compression ratio (bản tuần tự)"); ax.grid(alpha=0.3); ax.legend()
        path = os.path.join(a.out, "compression_ratio.png")
        fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)
        made.append(path)
    print("\n".join(made))


if __name__ == "__main__":
    main()
