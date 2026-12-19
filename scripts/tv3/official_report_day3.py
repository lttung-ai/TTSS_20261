"""Export the v1.0 report from validated day-3 checkpoints."""

from collections import defaultdict
import json
from pathlib import Path
from statistics import median
import sys
from tempfile import TemporaryDirectory

import day1 as c
from day3 import CHUNKS, check_acceptance
from reporting_day3 import param_plots, read, write_csv
from validation import validate_pair


THREADS = [1, 2, 4, 8, 11]
OPS = ("compress", "decompress")
FIELDS = ("file", "op", "chunk", "schedule", "boundary", "mode", "threads")


def verified_matrix(root, evidence, results, name, specs, sha, runtime=None):
    path = evidence / f"{name}.json"
    if not path.is_file():
        raise RuntimeError(f"Chưa có minh chứng {name}.json")
    manifest = json.loads(path.read_text())
    directories = {(results / directory).relative_to(root).as_posix() for directory in specs}
    recorded = [run["directory"] for run in manifest["runs"]]
    if manifest["status"] != "PASS" or len(recorded) != len(directories) or set(recorded) != directories:
        raise RuntimeError(f"Ma trận {name} thiếu hoặc trùng đợt đo")

    raw, summary = [], []
    for directory, (record, threads, chunk, schedule, kind) in sorted(specs.items()):
        folder = results / directory
        marker = json.loads((folder / "validation.json").read_text())
        observed = marker["identity"].get("runtime")
        if (not isinstance(observed, dict) or not observed.get("cpu_affinity")
                or not observed.get("binary_sha256") or not isinstance(observed.get("openmp_env"), dict)
                or not observed.get("platform")):
            raise RuntimeError(f"Thiếu thông tin môi trường đo: {directory}")
        if runtime is None:
            runtime = observed
        identity = {"kind": kind, "source_sha": sha, "input_sha256": record["sha256"], "threads": threads,
                    "chunk": chunk, "schedule": schedule, "reps": 5, "required_tag": "v1.0", "runtime": runtime}
        if marker["identity"] != identity:
            raise RuntimeError(f"Sai phiên bản hoặc cấu hình đo: {directory}")
        for filename in ("raw.csv", "summary.csv", "env.json"):
            if c.sha256(folder / filename) != marker["files"].get(filename):
                raise RuntimeError(f"Mã băm không khớp: {directory}/{filename}")
        env = json.loads((folder / "env.json").read_text())
        if (env["git_commit"] != sha or env["git_tag_exact"] != "v1.0" or env["git_dirty"]
                or env.get("tv3_measurement_runtime") != runtime):
            raise RuntimeError(f"env.json không khớp bản đóng băng: {directory}")
        expected = {
            (Path(record["path"]).name, record["kind"], str(record["size_bytes"]),
             mode, str(thread), str(chunk), schedule, "pad", op)
            for mode, thread in [("seq", 1)] + [("par", thread) for thread in threads] for op in OPS
        }
        validate_pair(folder / "raw.csv", folder / "summary.csv", "huffman", expected, 5)
        raw.extend(read(folder / "raw.csv"))
        summary.extend(read(folder / "summary.csv"))
    return raw, summary, runtime


def scaling_table(raw, summary):
    def key(row):
        return tuple(row[field] for field in FIELDS)

    totals = {key(row): float(row["median_total"]) for row in summary}
    phases = ("t_io_read", "t_io_write", "t_hist", "t_tree", "t_encode", "t_decode")
    fractions = defaultdict(list)
    for row in raw:
        total = float(row["t_total"])
        io = (float(row["t_io_read"]) + float(row["t_io_write"])) / total
        fractions[key(row)].append([io] + [float(row[name]) / total for name in phases])
    output = []
    for row in summary:
        if row["mode"] == "par":
            group = key(row)
            total = totals[group]
            speedup = totals[group[:-2] + ("seq", "1")] / total
            par1 = totals.get(group[:-2] + ("par", "1"))
            phase_medians = dict(zip(("io",) + phases, map(median, zip(*fractions[group]))))
            output.append({**row, "speedup_seq": speedup, "efficiency": speedup / int(row["threads"]),
                           "speedup_par1": par1 / total if par1 is not None else "",
                           **{f"median_fraction_{name}": value for name, value in phase_medians.items()}})
    return output


def best_rows(rows, parameters=False):
    groups = defaultdict(list)
    for row in rows:
        group = (row["file"], row["op"], row["schedule"]) if parameters else (row["file"], row["op"])
        groups[group].append(row)
    for group, options in sorted(groups.items()):
        field = "chunk" if parameters else "threads"
        best = min(options, key=lambda row: (float(row["median_total"]), int(row[field])))
        med = float(best["median_total"])
        shared = f"{med:.6g} | {float(best['iqr_total']) / med:.1%} |"
        if parameters:
            yield f"| {' | '.join(group)} | {int(best['chunk']) // 1024} | {shared}"
        else:
            at_max = next(row for row in options if row["threads"] == "11")
            yield (f"| {' | '.join(group)} | {best['threads']} | {shared} {best['speedup_seq']:.3f} | "
                   f"{best['efficiency']:.1%} | {best['speedup_par1']:.3f} | "
                   f"{best['median_fraction_io']:.1%} | {at_max['speedup_seq']:.3f} |")


def experiment_specs(root):
    manifest = json.loads((root / "docs/tv3/day1/evidence/data_manifest.json").read_text())
    files = {Path(r["path"]).name: r for r in manifest["files"]}
    official_specs = {
        Path("official/static") / f"{kind}_{size}":
        (files[f"{kind}_{size}.bin"], THREADS, 1 << 20, "static", "OFFICIAL_V1_0")
        for kind in c.KINDS for size in c.SIZES
    }
    param_specs = {
        Path("params") / schedule / f"{kind}_100MiB" / str(chunk):
        (files[f"{kind}_100MiB.bin"], [11], chunk, schedule, "PARAMS_V1_0")
        for kind in ("random", "skewed") for schedule in ("static", "dynamic") for chunk in CHUNKS
    }
    return official_specs, param_specs


def generate(root, evidence, results):
    release = json.loads((evidence / "release.json").read_text())
    path = evidence / "release_acceptance.json"
    sha = check_acceptance(release["remote_tags"], json.loads(path.read_text()) if path.is_file() else {}, root)
    official_specs, param_specs = experiment_specs(root)
    raw, summary, runtime = verified_matrix(root, evidence, results, "official", official_specs, sha)
    param_raw, params, _ = verified_matrix(root, evidence, results, "params", param_specs, sha, runtime=runtime)
    scaling = scaling_table(raw, summary)
    survey = scaling_table(param_raw, params)
    rows = "\n".join(best_rows(scaling))
    chunks = "\n".join(best_rows(survey, parameters=True))
    dest = results / "official_report"
    with TemporaryDirectory(dir=results) as tmp:
        stage = Path(tmp)
        for name, data in (("bench_raw.csv", raw), ("bench_summary.csv", summary), ("scaling.csv", scaling),
                           ("params_raw.csv", param_raw), ("params.csv", params), ("params_scaling.csv", survey)):
            write_csv(stage / name, data)
        c.capture([sys.executable, root / "bai2-huffman/scripts/plot.py", "--summary", stage / "bench_summary.csv",
                   "--out", stage / "figures"], root)
        param_plots(params, stage / "params_figures", "HUFFMAN v1.0")
        (stage / "04_results_v1.0.md").write_text(f"""# Kết quả benchmark Huffman v1.0

Tag `v1.0`, commit `{sha}`. Ma trận chính gồm {len(raw)} mẫu và {len(summary)} cấu hình. Khảo sát gồm {len(param_raw)} mẫu và {len(params)} cấu hình. Mọi lượt giải nén trong hai ma trận đã khớp SHA-256. Môi trường từng đợt đo nằm trong `official/` và `params/`.

## Tăng tốc theo tệp và thao tác

| Tệp | Thao tác | Luồng có median thấp nhất | Median (s) | IQR/median | S so với seq | E | G so với par1 | Tỷ trọng I/O | S ở 11 luồng |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
{rows}

S dùng baseline seq, E = S/p và G dùng baseline par1. Mỗi baseline khớp tệp, thao tác, chunk và schedule. Tỷ trọng I/O là median của `(t_io_read + t_io_write) / t_total` qua từng lượt. Xem min–max và IQR khi so sánh các trung vị gần nhau.

Throughput dùng kích thước gốc chia median tổng thời gian, tính bằng MB/s thập phân. Tỷ lệ nén bằng kích thước tệp nén chia kích thước gốc. [Hình benchmark](figures/) · [CSV thống kê](bench_summary.csv) · [CSV tăng tốc và tỷ trọng từng pha](scaling.csv)

## Ảnh hưởng của chunk và schedule

| Tệp | Thao tác | Schedule | Chunk có median thấp nhất (KiB) | Median (s) | IQR/median |
|---|---|---|---:|---:|---:|
{chunks}

CLI dùng histogram cục bộ và boundary `pad`. So sánh histogram atomic và cục bộ cần phép đo pha riêng của TV2. [Hình khảo sát](params_figures/) · [CSV tham số](params.csv)
""")
        hashes = {p.relative_to(stage): c.sha256(p) for p in sorted(stage.rglob("*")) if p.is_file()}
        (stage / "SHA256SUMS").write_text("".join(f"{digest}  {path}\n" for path, digest in hashes.items()))
        if not dest.exists():
            stage.rename(dest)
        elif any(not (dest / p).is_file() or c.sha256(dest / p) != digest for p, digest in hashes.items()):
            raise RuntimeError("Báo cáo đã tồn tại và khác nội dung vừa dựng. Lưu bản cũ trước khi dựng lại.")
    print(c.relative(dest))
