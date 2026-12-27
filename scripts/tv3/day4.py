"""Reproduce both short measurement pipelines in fresh, tagged checkouts."""

import argparse
import csv
import fcntl
import json
from pathlib import Path
import sys
from tempfile import mkdtemp

import day1 as c
from validation import validate_pair


HUFFMAN_RELEASE = ("bai2-huffman", "v1.0", "9c67da455f6444b19fccb49beb664cb3b803e25d")


def verify_environment(output, tag, sha):
    env = json.loads((output / "env.json").read_text())
    if env["git_commit"] != sha or env["git_tag_exact"] != tag or env["git_dirty"]:
        raise RuntimeError(f"Benchmark environment does not match {tag} at {sha}")


def checkout(output, source):
    name, tag, sha = source
    tree = output / "source"
    c.run(["git", "clone", "--no-local", c.ROOT, tree], output / "clone.log")
    c.run(["git", "switch", "--detach", tag], output / "checkout.log", tree)
    if c.capture(["git", "rev-parse", "HEAD"], tree) != sha or c.capture(["git", "status", "--porcelain"], tree):
        raise RuntimeError(f"Wrong or dirty source checkout for {tag}")
    return tree / name, tag, sha


def measure(output, part, source):
    src, tag, sha = checkout(output, source)
    def run(label, *args):
        return c.run(args, output / f"{label}.log", src)

    run("configure", "cmake", "-S", ".", "-B", "build", "-DCMAKE_BUILD_TYPE=Release")
    run("build", "cmake", "--build", "build", "--parallel", "4")
    common = ["--threads", "1,2", "--reps", "5", "--require-tag", tag,
              "--out", output / "raw.csv", "--summary", output / "summary.csv", "--env", output / "env.json"]
    if part == "bai1":
        test = run("test", "bash", "scripts/run_tests.sh", "build")
        variants = ["seq", "omp", "simd", "block_simd"]
        run("benchmark", sys.executable, "scripts/run_bench.py", "--sizes", "1000000", "--blocks", "4096", *common)
        expected = {(variant, "1000000", str(thread), "4096" if variant == "block_simd" else "0")
                    for variant in variants for thread in ([1] if variant == "seq" else [1, 2])}
        kind = "dotprod"
        input_record = {"n": 1_000_000, "seed": 1}
    else:
        run("ctest", "ctest", "--test-dir", "build", "--output-on-failure")
        test = run("test", "bash", "scripts/run_tests.sh", "build")
        data = output / "random_256KiB.bin"
        run("generate", sys.executable, "scripts/gen_data.py", "--type", "random", "--size", "256KB",
            "--seed", "1", "--out", data)
        manifest = json.loads((c.EVIDENCE / "data_manifest.json").read_text())
        input_record = next(row for row in manifest["files"] if Path(row["path"]).name == data.name)
        if data.stat().st_size != input_record["size_bytes"] or c.sha256(data) != input_record["sha256"]:
            raise RuntimeError("Regenerated sample differs from the day 1 manifest")
        run("benchmark", sys.executable, "scripts/run_bench.py", "--files", data,
            "--chunks", "65536", "--schedules", "static", "--boundaries", "pad", *common)
        expected = {(data.name, "random", str(data.stat().st_size), mode, str(thread), "65536", "static", "pad", op)
                    for mode, thread in [("seq", 1), ("par", 1), ("par", 2)] for op in ("compress", "decompress")}
        kind = "huffman"
    checked = validate_pair(output / "raw.csv", output / "summary.csv", kind, expected, 5)
    verify_environment(output, tag, sha)
    plot = c.ROOT / "bai2-huffman/scripts/plot.py" if part == "bai2" else "scripts/plot.py"
    run("plot", sys.executable, plot, "--summary", output / "summary.csv", "--out", output / "figures")
    figures = sorted((output / "figures").glob("*.png"))
    if not figures or c.capture(["git", "status", "--porcelain"], src):
        raise RuntimeError(f"Missing figures or source checkout changed for {tag}")
    with (output / "raw.csv").open(newline="") as source:
        verified = sum(row.get("verified") == "yes" for row in csv.DictReader(source))
    return {"tag": tag, "sha": sha, "input": input_record, "test": test,
            "raw_rows": checked["raw_rows"], "summary_rows": checked["summary_rows"],
            "verified_decompressions": verified, "figures": [p.name for p in figures],
            "files": {str(p.relative_to(output)): c.sha256(p) for p in
                      [output / filename for filename in ("raw.csv", "summary.csv", "env.json")] + figures},
            "source_clean": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--huffman-tag", choices=("v1.0", "v0.2"), default="v1.0")
    args = parser.parse_args()
    if c.capture(["git", "status", "--porcelain"]):
        raise SystemExit("Chạy bước kiểm tái lập từ checkout sạch.")
    workspace = c.ROOT / "build/tv3"
    workspace.mkdir(parents=True, exist_ok=True)
    with (workspace / "measurement.lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        attempt = Path(mkdtemp(prefix="day4-smoke-", dir=workspace))
        print(f"Hồ sơ tái lập: {c.relative(attempt)}", flush=True)
        huffman = HUFFMAN_RELEASE if args.huffman_tag == "v1.0" else c.PARTS["bai2"]
        results = {part: measure(attempt / part, part, source)
                   for part, source in (("bai1", c.PARTS["bai1"]), ("bai2", huffman))}
        c.save(attempt / "manifest.json", {"at": c.now(), "kind": "REPRODUCTION_SMOKE",
               "source_sha": c.capture(["git", "rev-parse", "HEAD"]), "results": results})
        print(f"PASS: {c.relative(attempt / 'manifest.json')}")


if __name__ == "__main__":
    main()
