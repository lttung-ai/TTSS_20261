"""Independent checks for the unchanged upstream benchmark CSV schemas."""
from __future__ import annotations
import csv
import math


class InvalidMeasurement(ValueError):
    pass


def number(value):
    try: x = float(value)
    except (TypeError, ValueError) as error: raise InvalidMeasurement(f"Invalid numeric value: {value}") from error
    if not math.isfinite(x): raise InvalidMeasurement(f"Non-finite number: {value}")
    return x


def describe(xs):
    xs = sorted(xs)
    if not xs: raise InvalidMeasurement("Empty sample")
    def quantile(q):
        pos = (len(xs)-1)*q
        lo, hi = math.floor(pos), math.ceil(pos)
        return xs[lo] + (xs[hi]-xs[lo])*(pos-lo)
    mean = math.fsum(xs)/len(xs)
    q1, q3 = quantile(.25), quantile(.75)
    return {"median": quantile(.5), "min": xs[0], "max": xs[-1], "q1": q1, "q3": q3, "iqr": q3-q1,
            "std": math.sqrt(math.fsum((x-mean)**2 for x in xs)/(len(xs)-1)) if len(xs)>1 else 0.0}


def equal(actual, expected, label):
    if not math.isclose(number(actual), expected, rel_tol=1e-9, abs_tol=1e-12):
        raise InvalidMeasurement(f"{label}: got {actual}, recomputed {expected}")


def read(path):
    with path.open(newline="") as f: return list(csv.DictReader(f))


def validate_pair(raw_path, summary_path, kind, expected_groups, reps=5):
    if reps < 5: raise InvalidMeasurement("Need at least five independent process repetitions")
    if kind not in ("huffman", "dotprod"): raise InvalidMeasurement("Unknown benchmark schema")
    fields = (["file", "type", "size_bytes", "mode", "threads", "chunk", "schedule", "boundary", "op"]
              if kind == "huffman" else ["variant", "n", "threads", "block"])
    raw, summary = read(raw_path), read(summary_path)
    groups = {}
    for row in raw:
        try:
            key = tuple(row[k] for k in fields)
            phase_keys = [k for k in row if k.startswith("t_")]
            if not phase_keys: raise InvalidMeasurement("No timing columns")
            if any(number(row[k]) < 0 for k in phase_keys): raise InvalidMeasurement("Negative phase time")
            primary = "t_total" if kind == "huffman" else "t_compute"
            if number(row[primary]) <= 0: raise InvalidMeasurement("Non-positive primary timing")
            if kind == "huffman" and row["op"] == "decompress" and row["verified"] != "yes":
                raise InvalidMeasurement("Unverified decompression")
            groups.setdefault(key, []).append(row)
        except KeyError as error: raise InvalidMeasurement(f"Missing CSV field: {error}") from error
    expected_groups = set(expected_groups)
    if set(groups) != expected_groups:
        raise InvalidMeasurement(f"Raw matrix differs: missing={expected_groups-set(groups)}, extra={set(groups)-expected_groups}")
    summaries = {}
    for row in summary:
        key = tuple(row[k] for k in fields)
        if key in summaries: raise InvalidMeasurement("Duplicate summary/baseline")
        summaries[key] = row
    if set(summaries) != expected_groups: raise InvalidMeasurement("Summary matrix differs from plan")
    recomputed = []
    for key, rows in groups.items():
        row = summaries[key]
        ids = [int(r["rep" if kind == "huffman" else "proc_rep"]) for r in rows]
        if len(rows) != reps or sorted(ids) != list(range(1, reps+1)):
            raise InvalidMeasurement(f"Missing/duplicate repetitions for {key}")
        if kind == "dotprod" and any(r["rep"] != "1" for r in rows):
            raise InvalidMeasurement("Expected one timed in-process sample per independent process")
        equal(row["n" if kind == "huffman" else "samples"], reps, "sample count")
        phases = {"total": "t_total"}
        if kind == "dotprod": phases["compute"] = "t_compute"
        stats = {}
        for label, field in phases.items():
            stats[label] = describe([number(r[field]) for r in rows])
            for metric, value in stats[label].items(): equal(row[f"{metric}_{label}"], value, metric)
        if kind == "huffman":
            field = "t_encode" if key[-1] == "compress" else "t_decode"
            equal(row["median_compute"], describe([number(r[field]) for r in rows])["median"], "codec phase median")
            size = int(key[2])
            equal(row["throughput_MBps"], size/1e6/stats["total"]["median"], "throughput")
            if key[-1] == "compress": equal(row["compress_ratio"], number(rows[0]["output_bytes"])/size, "ratio")
        else:
            n, med = int(key[1]), stats["compute"]["median"]
            equal(row["gflops"], 2*n/med/1e9, "GFLOPS")
            equal(row["bandwidth_GBps"], 16*n/med/1e9, "bandwidth")
        recomputed.append({"key": list(key), "median": stats["total" if kind == "huffman" else "compute"]["median"],
                           "sample_count": len(rows), "status": "PASS"})
    return {"raw_rows": len(raw), "summary_rows": len(summary), "reps": reps, "recomputed": recomputed,
            "validation": "PASS: complete matrix, independent repetitions, finite times and recomputed statistics"}
