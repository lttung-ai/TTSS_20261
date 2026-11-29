#!/usr/bin/env python3
"""Vẽ biểu đồ bài tích vô hướng từ CSV tóm tắt của run_bench.py (T P1-10, TV3). Chỉ vẽ từ số liệu thật trong CSV.

  python3 scripts/plot.py --summary results/bench_summary.csv --out results/figures

Sinh: speedup, efficiency (theo số thread, mỗi đường một kích thước n), thời gian compute theo n (log-log),
băng thông hiệu dụng GB/s theo số thread. Speedup = median t_compute của seq (cùng n) / median t_compute của biến thể song song.
Thanh sai số = khoảng min–max của t_compute quy đổi sang speedup.
"""
import argparse
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--summary", default="results/bench_summary.csv")
    ap.add_argument("--out", default="results/figures")
    a = ap.parse_args()

    df = pd.read_csv(a.summary)
    os.makedirs(a.out, exist_ok=True)
    seq = df[df["variant"] == "seq"].set_index("n")
    par = df[df["variant"] != "seq"].copy()
    if seq.empty or par.empty:
        sys.exit("Cần cả dòng variant=seq và các biến thể song song trong summary.")

    par["speedup"] = par.apply(lambda r: seq.loc[r["n"], "median_compute"] / r["median_compute"], axis=1)
    par["speedup_lo"] = par.apply(lambda r: seq.loc[r["n"], "median_compute"] / r["max_compute"], axis=1)
    par["speedup_hi"] = par.apply(lambda r: seq.loc[r["n"], "median_compute"] / r["min_compute"], axis=1)
    par["efficiency"] = par["speedup"] / par["threads"]
    par["vlabel"] = par.apply(lambda r: r["variant"] + (f"(B={int(r['block'])})" if r["variant"] == "block_simd" and r["block"] else ""), axis=1)

    made = []
    for var, g in par.groupby("vlabel"):
        for metric, ylabel in (("speedup", "Speedup (so với seq)"), ("efficiency", "Efficiency = speedup / thread"),
                               ("bandwidth_GBps", "Băng thông hiệu dụng (GB/s)")):
            fig, ax = plt.subplots(figsize=(6, 4))
            for n, gg in g.groupby("n"):
                gg = gg.sort_values("threads")
                if metric == "speedup":
                    ax.errorbar(gg["threads"], gg["speedup"], yerr=[gg["speedup"] - gg["speedup_lo"], gg["speedup_hi"] - gg["speedup"]],
                                marker="o", capsize=3, label=f"n={int(n):,}")
                else:
                    ax.plot(gg["threads"], gg[metric], marker="o", label=f"n={int(n):,}")
            if metric == "speedup":
                tmax = g["threads"].max(); ax.plot([1, tmax], [1, tmax], "k--", linewidth=0.8, label="lý tưởng")
            ax.set_xlabel("Số thread"); ax.set_ylabel(ylabel); ax.set_title(f"{metric} — {var}")
            ax.set_xticks(sorted(g["threads"].unique())); ax.grid(alpha=0.3); ax.legend(fontsize=7)
            path = os.path.join(a.out, f"{metric}_{var.replace('(', '_').replace(')', '').replace('=', '')}.png")
            fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig); made.append(path)

    tmax = par["threads"].max()
    fig, ax = plt.subplots(figsize=(6, 4))
    s = seq.reset_index().sort_values("n")
    ax.loglog(s["n"], s["median_compute"], marker="s", label="seq (1 thread)")
    for var, g in par[par["threads"] == tmax].groupby("vlabel"):
        g = g.sort_values("n"); ax.loglog(g["n"], g["median_compute"], marker="o", label=f"{var}, {tmax} thread")
    ax.set_xlabel("n (số phần tử mỗi vector)"); ax.set_ylabel("Thời gian compute (s, median)")
    ax.set_title("Thời gian theo kích thước"); ax.grid(alpha=0.3, which="both"); ax.legend(fontsize=7)
    path = os.path.join(a.out, "time_vs_n.png"); fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig); made.append(path)
    print("\n".join(made))


if __name__ == "__main__":
    main()
