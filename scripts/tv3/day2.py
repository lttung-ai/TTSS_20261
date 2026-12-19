#!/usr/bin/env python3
"""TV3 ngày 2: kiểm thử par/Q16, sanitizer, pilot và benchmark bài 1 theo tag.

python3 scripts/tv3/day2.py {inventory,verify,sanitizers,pilot,bai1,recheck,release,summary,all}
Dùng trong image ttss-tv3:debian12, giữ khóa chung với công việc ngày 1.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import struct
import subprocess
import sys
import tempfile
import time

import day1 as c

ROOT = c.ROOT
WORK = ROOT / "build/tv3/day2"
E = ROOT / "docs/tv3/day2/evidence"
R1 = ROOT / "bai1-dot-product/results/day2"
R2 = ROOT / "bai2-huffman/results/day2"
THREADS = [t for t in sorted({1, 2, 4, 8, len(c.START_AFFINITY or range(os.cpu_count() or 1))})
           if t <= len(c.START_AFFINITY or range(os.cpu_count() or 1))]


def save(name, data):
    c.save(E / name, data)


def source(part):
    src = c.checkout(part)
    if not (src / "build" / ("huffman" if part == "bai2" else "dotprod")).exists():
        c.run(["cmake", "-S", ".", "-B", "build", "-DCMAKE_BUILD_TYPE=Release"], E / part / "configure.log", src)
        c.run(["cmake", "--build", "build", "--parallel", "4"], E / part / "build.log", src)
    cache = (src/"build/CMakeCache.txt").read_text()
    if "CMAKE_BUILD_TYPE:STRING=Release" not in cache or "SANITIZE:STRING=\n" not in cache:
        raise RuntimeError("Measurements require a Release build without sanitizer")
    return src


def inventory():
    WORK.mkdir(parents=True, exist_ok=True)
    E.mkdir(parents=True, exist_ok=True)
    result = {
        "at": c.now(), "platform": platform.platform(), "architecture": platform.machine(),
        "cpu_affinity_at_start": c.START_AFFINITY, "benchmark_threads": THREADS,
        "machine_selection": "User confirmed Mac M3 Pro / Docker from day 1 for both exercises",
        "memory": {line.split(":")[0]: line.split(":")[1].strip()
                   for line in Path("/proc/meminfo").read_text().splitlines()
                   if line.startswith(("MemTotal:", "MemAvailable:", "SwapTotal:"))},
        "compiler": c.capture(["g++", "--version"]), "cmake": c.capture(["cmake", "--version"]),
        "omp": {k: os.environ.get(k) for k in ("OMP_DYNAMIC", "OMP_PROC_BIND", "OMP_PLACES", "OMP_THREAD_LIMIT")},
        "tags": c.capture(["git", "tag", "--list"]).splitlines(),
        "limitations": ["11 vCPU in Docker VM; host has heterogeneous cores. VM topology is not a claim about equal physical cores.",
                        "Warm filesystem cache; no privileged cache eviction. No other TV3 job runs concurrently."]}
    save("machine.json", result)


def verify():
    src = source("bai2")
    exe = src / "build/huffman"
    logs = E / "release"
    checks = [c.run(["ctest", "--test-dir", "build", "--output-on-failure"], logs / "ctest.log", src),
              c.run(["bash", "scripts/run_tests.sh", "build"], logs / "cli.log", src)]
    latest = max((src / "tests/logs").glob("tests_*.log"), key=lambda p: p.stat().st_mtime_ns)
    shutil.copyfile(latest, logs / "cli_raw.log")
    repeated, malformed, big = [], [], []
    with tempfile.TemporaryDirectory(prefix="tv3-day2-", dir=WORK) as tmpname:
        tmp = Path(tmpname)
        for kind in ("text", "random", "skewed"):
            data = ROOT / f"bai2-huffman/data/sample/{kind}_256KiB.bin"
            baseline = tmp / "seq.huf"
            c.capture([exe, "compress", "--mode", "seq", "--chunk", "65536", "--in", data, "--out", baseline], src)
            expected = c.sha256(baseline)
            for schedule in ("static", "dynamic"):
                for threads in (1, 2, 4, 8):
                    for rep in range(1, 6):
                        out = tmp / "par.huf"
                        c.capture([exe, "compress", "--mode", "par", "--threads", threads,
                                   "--schedule", schedule, "--chunk", "65536", "--in", data, "--out", out], src)
                        actual = c.sha256(out)
                        if actual != expected:
                            raise RuntimeError(f"Non-deterministic file: {kind} {schedule} {threads} {rep}")
                        repeated.append({"file": data.name, "schedule": schedule, "threads": threads, "rep": rep,
                                         "seq_sha256": expected, "par_sha256": actual, "status": "PASS"})
        payload = baseline.read_bytes()
        corrupt = {"magic": b"XXXX" + payload[4:], "crc": payload[:40] + bytes([payload[40] ^ 255]) + payload[41:],
                   "header_cut": payload[:20], "payload_cut": payload[:len(payload)//2], "empty": b""}
        for name, content in corrupt.items():
            broken = tmp / "bad.huf"; broken.write_bytes(content)
            for mode, schedule in (("seq", "static"), ("par", "static"), ("par", "dynamic")):
                out = tmp / "must_remain.bin"; out.write_bytes(b"existing-output-must-survive")
                p = subprocess.run(list(map(str, [exe, "decompress", "--mode", mode, "--schedule", schedule,
                                                 "--threads", 4, "--in", broken, "--out", out])),
                                   capture_output=True, text=True, preexec_fn=c.restore_affinity)
                ok = 1 <= p.returncode < 128 and out.read_bytes() == b"existing-output-must-survive"
                malformed.append({"case": name, "mode": mode, "schedule": schedule, "returncode": p.returncode,
                                  "stderr": p.stderr.strip(), "output_unchanged": ok, "status": "PASS" if ok else "FAIL"})
                if not ok:
                    raise RuntimeError(f"Corrupt file handling failed: {malformed[-1]}")

        gen = c.module(src / "scripts/gen_data.py", "day2_gen")
        data = tmp / "random_600MiB.bin"
        gen.generate("random", 600 << 20, str(data), 1)
        expected = c.sha256(data)
        baseline_sha = None
        for mode, schedule, threads in (("seq", "static", 1), ("par", "static", 4), ("par", "dynamic", 8)):
            compressed, decoded = tmp / "big.huf", tmp / "big.dec"
            for op, inp, out in (("compress", data, compressed), ("decompress", compressed, decoded)):
                checks.append(c.run([exe, op, "--mode", mode, "--threads", threads, "--schedule", schedule,
                                     "--chunk", 1 << 20, "--in", inp, "--out", out],
                                    logs / f"q16_{mode}_{schedule}_{op}.log", src))
            with compressed.open("rb") as f:
                fixed = f.read(293)
                count = struct.unpack_from("<Q", fixed, 20)[0]
                bits = struct.unpack_from("<Q", fixed, 28)[0]
                f.seek(293 + 8*(count-1))
                last = struct.unpack("<Q", f.read(8))[0]
            actual = c.sha256(decoded)
            compressed_sha = c.sha256(compressed)
            baseline_sha = baseline_sha or compressed_sha
            if not (actual == expected and bits > 2**32 and last > 2**32 and compressed_sha == baseline_sha):
                raise RuntimeError("Q16 SHA/offset/determinism failed")
            big.append({"mode": mode, "schedule": schedule, "threads": threads, "input_bytes": data.stat().st_size,
                        "input_sha256": expected, "decoded_sha256": actual, "compressed_sha256": compressed_sha,
                        "num_chunks": count, "payload_bits": bits, "last_chunk_offset_bits": last, "status": "PASS"})
    if c.capture(["git", "status", "--porcelain"], src):
        raise RuntimeError("Frozen source changed during verification")
    save("verification.json", {"at": c.now(), "tag": "v0.2", "commit": c.PARTS["bai2"][2], "status": "PASS",
                               "checks": checks, "determinism": repeated, "corrupt_files": malformed, "q16": big,
                               "source_clean_after": not bool(c.capture(["git", "status", "--porcelain"], src))})


def sanitizers():
    from sanitizer_logs import verify_output

    src = source("bai2")
    evidence = E / "sanitizer_rechecks" / c.now().replace(":", "-")
    upstream = "9d9f8ae170eabe9710d7310065d1b74bfa168d6b"
    results = {"at": c.now(), "source_tag": "v0.2", "source_sha": c.PARTS["bai2"][2], "local": {}, "upstream": {}}
    # Upstream evidence is separately labelled, never represented as a local run.
    for sanitizer in ("tsan", "asan"):
        path = f"bai2-huffman/logs/{sanitizer}.log"
        raw = subprocess.check_output(["git", "show", f"{upstream}:{path}"], cwd=ROOT)
        text = raw.decode("utf-8")
        out = evidence / "upstream" / f"{sanitizer}.log"; out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(raw)
        if f"T208_TESTED_COMMIT={c.PARTS['bai2'][2]}" not in text:
            raise RuntimeError("Upstream sanitizer evidence has a different source SHA")
        results["upstream"][sanitizer] = {"source_path": path, "source_commit": upstream,
            "sha256": c.sha256(out), "tested_sha_matches": True, "platform": "Debian 12 x86_64, TV2 run; see raw log"}
    for name, flag in (("asan", "address"), ("tsan", "thread")):
        logs = evidence / name
        probe_cpp = WORK / f"probe_{name}.cpp"; probe_cpp.write_text("int main() { return 0; }\n")
        probe = WORK / f"probe_{name}"
        env = {"OMP_NUM_THREADS": "8", "OMP_THREAD_LIMIT": "16", "OMP_WAIT_POLICY": "PASSIVE"}
        if name == "asan":
            env.update(ASAN_OPTIONS="halt_on_error=1:detect_leaks=1", UBSAN_OPTIONS="halt_on_error=1:print_stacktrace=1")
        else:
            env.update(TSAN_OPTIONS="ignore_noninstrumented_modules=1:halt_on_error=1:exitcode=66",
                       OMP_TOOL="enabled", OMP_TOOL_LIBRARIES="/usr/lib/llvm-16/lib/libarcher.so", ARCHER_OPTIONS="verbose=1")
        try:
            c.run(["clang++-16", f"-fsanitize={flag}", probe_cpp, "-o", probe], logs / "probe_build.log")
            c.run([probe], logs / "probe.log", env=env)
        except RuntimeError as error:
            results["local"][name] = {"status": "BLOCKED_RUNTIME", "reason": str(error),
                                      "explanation": "An empty, valid program could not start with this sanitizer; not a Huffman race verdict."}
            c.save(evidence / "sanitizers.json", results)
            continue
        build = f"build/day2-{name}"
        try:
            c.run(["cmake", "-S", ".", "-B", build, "-DCMAKE_CXX_COMPILER=clang++-16", "-DCMAKE_BUILD_TYPE=RelWithDebInfo",
                   f"-DSANITIZE={flag}"], logs / "configure.log", src)
            c.run(["cmake", "--build", build, "--parallel", "4"], logs / "build.log", src)
            c.run(["ctest", "--test-dir", build, "-V", "--output-on-failure"], logs / "ctest.log", src, env)
            test_dir = src / "tests/logs"
            before = {p: p.stat().st_mtime_ns for p in test_dir.glob("tests_*.log")}
            raw_logs = []
            try:
                c.run(["bash", "scripts/run_tests.sh", build], logs / "cli.log", src, env)
            finally:
                for path in sorted(test_dir.glob("tests_*.log")):
                    if path.stat().st_mtime_ns != before.get(path):
                        raw = logs / path.name
                        shutil.copyfile(path, raw)
                        raw_logs.append(raw)
            if not raw_logs:
                raise RuntimeError("Missing raw CLI test log")
            verify_output("\n".join(p.read_text(errors="replace") for p in [logs / "ctest.log", *raw_logs]),
                          require_archer=name == "tsan")
            results["local"][name] = {"status": "PASS", "build": build, "compiler": "Clang 16 + LLVM OpenMP",
                                      "env": env, "leak_detection": name == "asan",
                                      "raw_logs": [{"path": c.relative(p), "sha256": c.sha256(p)} for p in raw_logs],
                                      "archer_loaded": name == "tsan"}
        except RuntimeError as error:
            results["local"][name] = {"status": "FAIL", "reason": str(error), "env": env}
        c.save(evidence / "sanitizers.json", results)
    if any(run["status"] != "PASS" for run in results["local"].values()):
        raise RuntimeError(f"Sanitizer checks incomplete or failed. See {c.relative(evidence / 'sanitizers.json')}")


def pilot():
    from validation import validate_pair
    src = source("bai2")
    manifest = json.loads((c.EVIDENCE / "data_manifest.json").read_text())
    files = {Path(x["path"]).name: x for x in manifest["files"]}
    all_runs = []
    for schedule in ("static", "dynamic"):
        for filename in ("text_10MiB.bin", "random_100MiB.bin"):
            record = files[filename]; data = ROOT / record["path"]
            if c.sha256(data) != record["sha256"]:
                raise RuntimeError("Pilot input differs from day 1 manifest")
            dest = R2 / "pilot" / schedule / data.stem
            scratch = WORK / "pilot" / schedule / data.stem; scratch.mkdir(parents=True, exist_ok=True)
            cmd = [sys.executable, "scripts/run_bench.py", "--bin", "build/huffman", "--files", data,
                   "--threads", ",".join(map(str, THREADS)), "--chunks", 1 << 20, "--schedules", schedule,
                   "--boundaries", "pad", "--reps", 5, "--require-tag", "v0.2", "--out", scratch/"raw.csv",
                   "--summary", scratch/"summary.csv", "--env", scratch/"env.json"]
            c.run(cmd, E / "pilot" / f"{schedule}_{data.stem}.log", src)
            expected = {(filename, filename.split("_")[0], str(data.stat().st_size), mode, str(th), str(1<<20), schedule, "pad", op)
                        for mode, th in [("seq", 1)]+[("par", t) for t in THREADS] for op in ("compress", "decompress")}
            checked = validate_pair(scratch/"raw.csv", scratch/"summary.csv", "huffman", expected, 5)
            env = json.loads((scratch/"env.json").read_text())
            if env["git_commit"] != c.PARTS["bai2"][2] or env["git_tag_exact"] != "v0.2" or env["git_dirty"]:
                raise RuntimeError("Pilot provenance mismatch")
            dest.mkdir(parents=True, exist_ok=True)
            for p in scratch.iterdir(): shutil.copyfile(p, dest/p.name)
            c.run([sys.executable, ROOT/"bai2-huffman/scripts/plot.py", "--summary", dest/"summary.csv", "--out", dest/"figures"],
                  E / "pilot" / f"plot_{schedule}_{data.stem}.log", src)
            all_runs.append({"schedule": schedule, "file": filename, "input_sha256": record["sha256"],
                             "directory": c.relative(dest), **checked})
    save("pilot.json", {"at": c.now(), "kind": "PILOT_ONLY_V0_2", "runs": all_runs, "status": "PASS"})


def bai1():
    from validation import validate_pair
    src = source("bai1")
    records = []
    for n in (1_000_000, 10_000_000, 100_000_000):
        scratch = WORK / "bai1" / str(n); scratch.mkdir(parents=True, exist_ok=True)
        c.run([sys.executable, "scripts/run_bench.py", "--bin", "build/dotprod", "--sizes", n,
               "--variants", "seq,omp,simd,block_simd", "--threads", ",".join(map(str, THREADS)), "--blocks", 4096,
               "--reps", 5, "--inproc-reps", 1, "--warmup", 1, "--require-tag", "bai1-v1.0",
               "--out", scratch/"raw.csv", "--summary", scratch/"summary.csv", "--env", scratch/"env.json"],
              E / "bai1" / f"bench_{n}.log", src)
        expected = {(v, str(n), str(t), "4096" if v == "block_simd" else "0")
                    for v in ("seq", "omp", "simd", "block_simd") for t in ([1] if v == "seq" else THREADS)}
        checked = validate_pair(scratch/"raw.csv", scratch/"summary.csv", "dotprod", expected, 5)
        env = json.loads((scratch/"env.json").read_text())
        if env["git_commit"] != c.PARTS["bai1"][2] or env["git_tag_exact"] != "bai1-v1.0" or env["git_dirty"]:
            raise RuntimeError("Bai1 benchmark provenance mismatch")
        dest = R1 / str(n); dest.mkdir(parents=True, exist_ok=True)
        for p in scratch.iterdir(): shutil.copyfile(p, dest/p.name)
        records.append({"n": n, "directory": c.relative(dest), **checked})
        save("bai1.json", {"at": c.now(), "status": "IN_PROGRESS", "runs": records})
    for name in ("raw.csv", "summary.csv"):
        with (R1/name).open("w", newline="") as output:
            writer = None
            for row in records:
                with (ROOT/row["directory"]/name).open() as f:
                    reader = csv.DictReader(f)
                    if writer is None: writer = csv.DictWriter(output, fieldnames=reader.fieldnames, lineterminator="\n"); writer.writeheader()
                    writer.writerows(reader)
    c.run([sys.executable, "scripts/plot.py", "--summary", R1/"summary.csv", "--out", R1/"figures"], E/"bai1/plot.log", src)
    save("bai1.json", {"at": c.now(), "status": "PASS", "kind": "FROZEN_TAG_BENCHMARK", "runs": records,
                      "tag": "bai1-v1.0", "source_sha": c.PARTS["bai1"][2], "threads": THREADS,
                      "machine": "Mac M3 Pro / Docker confirmed by user; VM limitations recorded", "verify": True})


def release():
    # No self-release: TV1/TV2 own review, tag and handoff. A local tag alone is not acceptance.
    tags = c.capture(["git", "tag", "--list"]).splitlines()
    try:
        remote = c.capture(["git", "ls-remote", "--tags", "origin"])
    except RuntimeError as error:
        save("huffman_release.json", {"checked_at": c.now(), "status": "UNKNOWN_REMOTE",
            "reason": str(error), "official_benchmark_started": False})
        return
    remote_refs = dict(line.split()[::-1] for line in remote.splitlines())
    save("huffman_release.json", {"checked_at": c.now(), "available_local_tags": tags,
        "remote": "https://github.com/lttung-ai/TTSS_20261.git", "remote_tag_refs": remote_refs,
        "status": "BLOCKED_NO_V1_0" if "refs/tags/v1.0" not in remote_refs else "WAITING_HANDOFF_REVIEW",
        "next": "TV1/TV2 must provide v1.0 source SHA and final Release/TSan/ASan evidence before official Huffman measurement",
        "official_benchmark_started": False})


def recheck():
    """Post-hoc diagnostic for the high dispersion seen in the two small cases.

    Preserve the original five-run matrix. Extra runs must not replace its samples.
    """
    from validation import validate_pair
    src = source("bai1")
    checks = []
    for n in (1_000_000, 10_000_000):
        with (R1/str(n)/"summary.csv").open() as f:
            candidates = [r for r in csv.DictReader(f) if r["variant"] != "seq"]
        best = min(candidates, key=lambda r: float(r["median_compute"]))
        ratio = float(best["iqr_compute"])/float(best["median_compute"])
        if ratio <= .20: continue
        scratch = WORK/"recheck"/str(n); scratch.mkdir(parents=True, exist_ok=True)
        c.run([sys.executable,"scripts/run_bench.py","--bin","build/dotprod","--sizes",n,
               "--variants","seq,"+best["variant"],"--threads",best["threads"],"--blocks",4096,
               "--reps",15,"--inproc-reps",1,"--warmup",1,"--require-tag","bai1-v1.0",
               "--out",scratch/"raw.csv","--summary",scratch/"summary.csv","--env",scratch/"env.json"],
              E/"bai1"/f"recheck_{n}.log",src)
        expected = {("seq",str(n),"1","0"),(best["variant"],str(n),best["threads"],best["block"])}
        validated = validate_pair(scratch/"raw.csv",scratch/"summary.csv","dotprod",expected,15)
        env = json.loads((scratch/"env.json").read_text())
        if env["git_commit"] != c.PARTS["bai1"][2] or env["git_tag_exact"] != "bai1-v1.0" or env["git_dirty"]:
            raise RuntimeError("Stability recheck provenance mismatch")
        dest = R1/"stability_recheck"/str(n);dest.mkdir(parents=True, exist_ok=True)
        for p in scratch.iterdir():shutil.copyfile(p,dest/p.name)
        checks.append({"n":n,"selected_variant":best["variant"],"threads":best["threads"],
                       "original_iqr_over_median":ratio,"directory":c.relative(dest),**validated})
    save("stability_recheck.json",{"at":c.now(),"status":"PASS","purpose":"POST_HOC_DIAGNOSTIC",
        "rule":"Recheck best observed non-seq configuration and seq where initial IQR/median >20%; same warmup=1, 15 processes.",
        "original_samples_preserved":True,"runs":checks})


def summary():
    from reporting_day2 import write_summary
    write_summary(ROOT, E, R1, R2)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("stage", choices=("inventory", "verify", "sanitizers", "pilot", "bai1", "recheck", "release", "summary", "all"), nargs="?", default="all")
    args = ap.parse_args()
    WORK.mkdir(parents=True, exist_ok=True); E.mkdir(parents=True, exist_ok=True)
    import fcntl
    with (WORK.parent/"measurement.lock").open("w") as lock:
        try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError: raise SystemExit("Another TV3 test/benchmark owns measurement.lock")
        for stage in (("inventory", "verify", "sanitizers", "pilot", "bai1", "recheck", "release", "summary") if args.stage == "all" else (args.stage,)):
            globals()[stage]()


if __name__ == "__main__":
    try: main()
    except Exception as error:
        save("last_failure.json", {"at": c.now(), "error": str(error), "status": "FAIL"})
        raise
