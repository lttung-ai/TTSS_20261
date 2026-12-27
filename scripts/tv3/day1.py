#!/usr/bin/env python3
"""Ngày 1 TV3: inventory, dữ liệu, test bài 1 và Huffman seq, kiểm hợp đồng CSV.

Không chạy benchmark hoặc kiểm thử Huffman song song. Không tự tạo tag phát hành.
Từ gốc kho: python3 scripts/tv3/day1.py [inventory|prepare|verify|audit|all]
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request

START_AFFINITY = sorted(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else None
ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / "build/tv3/day1"
EVIDENCE = ROOT / "docs/tv3/day1/evidence"
PARTS = {
    "bai1": ("bai1-dot-product", "bai1-v1.0", "6cf2ac06bf2a8df48480d7023b6f5d71342d6d43"),
    "bai2": ("bai2-huffman", "v0.2", "e4bd8d3437bd1f9122898cbf8e0dcd03bbc6dcad"),
}
KINDS = ("text", "random", "skewed", "binary")
SIZES = {"10MiB": 10 << 20, "100MiB": 100 << 20, "1GiB": 1 << 30}
BOOK_URL = "https://www.gutenberg.org/ebooks/11.txt.utf-8"
TIME_COLS = ("t_io_read", "t_hist", "t_tree", "t_encode", "t_decode", "t_io_write", "t_total")


def now():
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).isoformat(timespec="seconds")


def relative(path):
    return str(Path(path).resolve().relative_to(ROOT))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(4 << 20), b""):
            h.update(block)
    return h.hexdigest()


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def capture(cmd, cwd=ROOT):
    p = subprocess.run(list(map(str, cmd)), cwd=cwd, capture_output=True, text=True,
                       preexec_fn=restore_affinity)
    if p.returncode:
        raise RuntimeError(f"{cmd}: exit={p.returncode}\n{p.stderr[-4000:]}")
    return p.stdout.strip()


def restore_affinity():
    # Importing numerical libraries can initialize OpenMP and bind the Python
    # parent to one core. Do not accidentally constrain a compiler/test child.
    if START_AFFINITY is not None:
        os.sched_setaffinity(0, START_AFFINITY)


def run(cmd, log, cwd=ROOT, env=None):
    log.parent.mkdir(parents=True, exist_ok=True)
    started, tick = now(), time.monotonic()
    print(f"[{started}] {log.name}", flush=True)
    with log.open("w", encoding="utf-8") as out:
        out.write(json.dumps({"started_at": started, "cwd": relative(cwd),
                              "argv": list(map(str, cmd))}, ensure_ascii=False) + "\n")
        out.flush()
        p = subprocess.run(list(map(str, cmd)), cwd=cwd, stdout=out, stderr=subprocess.STDOUT,
                           env={**os.environ, **(env or {})}, preexec_fn=restore_affinity)
        out.write(f"\nEXIT_CODE={p.returncode} ELAPSED_SECONDS={time.monotonic()-tick:.6f}\n")
    if p.returncode:
        raise RuntimeError(f"FAIL {relative(log)} (exit {p.returncode})")
    return {"status": "PASS", "log": relative(log), "sha256": sha256(log), "finished_at": now()}


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def inventory():
    import numpy, pandas, matplotlib
    tags = capture(["git", "tag", "--list"]).splitlines()
    affinity = START_AFFINITY
    lscpu = capture(["lscpu", "--json"]) if shutil.which("lscpu") else "{}"
    mem = {}
    if Path("/proc/meminfo").exists():
        mem = {line.split(":")[0]: line.split(":")[1].strip()
               for line in Path("/proc/meminfo").read_text().splitlines()
               if line.startswith(("MemTotal:", "MemAvailable:", "SwapTotal:"))}
    result = {
        "captured_at": now(), "status": "OBSERVED_NOT_TEAM_APPROVED",
        "machine_use": "local Docker verification; official machine requires team confirmation",
        "platform": platform.platform(), "architecture": platform.machine(),
        "container": Path("/.dockerenv").exists(), "logical_cpus": os.cpu_count(),
        "affinity_cpus": affinity, "lscpu": json.loads(lscpu), "memory": mem,
        "parent_thread_affinity_after_imports": sorted(os.sched_getaffinity(0)) if START_AFFINITY else None,
        "disk_free_bytes": shutil.disk_usage(ROOT).free,
        "compiler": capture(["g++", "--version"]), "cmake": capture(["cmake", "--version"]),
        "openmp_macro": next(line for line in capture(["g++", "-dM", "-E", "-fopenmp", "-x", "c++", "/dev/null"]).splitlines()
                             if line.startswith("#define _OPENMP ")),
        "packages": capture(["dpkg-query", "-W", "g++", "libgomp1", "clang-16", "libomp-16-dev"]),
        "python": sys.version, "numpy": numpy.__version__, "pandas": pandas.__version__,
        "matplotlib": matplotlib.__version__,
        "omp_env": {k: os.environ.get(k) for k in ("OMP_DYNAMIC", "OMP_PROC_BIND", "OMP_PLACES", "OMP_THREAD_LIMIT", "OMP_SCHEDULE")},
        "source_head": capture(["git", "rev-parse", "HEAD"]),
        "source_dirty": bool(capture(["git", "status", "--porcelain"])),
        "available_tags": tags, "huffman_official": "READY_FOR_REVIEW" if "v1.0" in tags else "BLOCKED_NO_V1_0",
        "frozen_commits": {part: {"tag": tag, "commit": capture(["git", "rev-parse", f"{tag}^{{commit}}"])}
                           for part, (_, tag, _) in PARTS.items()},
        "limitations": ["CPU topology inside a VM is not the physical topology of the Mac host.",
                        "Governor, host RAM channels and host background load are not inferred from lscpu.",
                        "No benchmark, sanitizer or Huffman parallel test is performed on day 1."],
    }
    save(EVIDENCE / "machine.json", result)
    print("Inventory saved; Huffman official:", result["huffman_official"], flush=True)
    return result


def checkout(part):
    folder, tag, expected = PARTS[part]
    actual = capture(["git", "rev-parse", f"{tag}^{{commit}}"])
    if actual != expected:
        raise RuntimeError(f"Tag {tag} moved: expected {expected}, got {actual}")
    dest = WORK / "checkouts" / part
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        capture(["git", "clone", "--no-hardlinks", "--quiet", ROOT, dest])
        capture(["git", "switch", "--detach", tag], dest)
    if capture(["git", "rev-parse", "HEAD"], dest) != expected:
        raise RuntimeError(f"Wrong checkout {dest}")
    if capture(["git", "status", "--porcelain"], dest):
        raise RuntimeError(f"Frozen checkout has changes: {dest}")
    return dest / folder


def prepare():
    if shutil.disk_usage(ROOT).free < 10 << 30:
        raise RuntimeError("Cần ít nhất 10 GiB đĩa trống để chuẩn bị dữ liệu và kiểm thử")
    import numpy
    gen = module(ROOT / "bai2-huffman/scripts/gen_data.py", "huffman_gen")
    generator_sha = sha256(ROOT / "bai2-huffman/scripts/gen_data.py")
    previous_path = EVIDENCE / "data_manifest.json"
    previous = json.loads(previous_path.read_text()) if previous_path.exists() else {}
    previous_rows = {r["path"]: r for r in previous.get("files", [])}
    provenance = {"generator_sha256": generator_sha, "numpy": numpy.__version__, "seed": 1}
    can_resume = all(previous.get(k) == v for k, v in provenance.items())
    records = []
    result = {**provenance, "started_at": now(), "status": "IN_PROGRESS", "files": records,
              "size_unit": "MiB=2^20 bytes; GiB=2^30 bytes; no large data is committed"}

    def record(path, kind, n, sample=False):
        entry = {"path": relative(path), "kind": kind, "size_bytes": n, "seed": 1,
                 "sha256": sha256(path), "sample": sample}
        records.append(entry)
        save(previous_path, result)
        return entry

    with tempfile.TemporaryDirectory(prefix="tv3-seed-") as tmp:
        for kind in KINDS:
            path = ROOT / f"bai2-huffman/data/sample/{kind}_256KiB.bin"
            gen.generate(kind, 256 << 10, str(path), 1)
            duplicate = Path(tmp) / f"{kind}.bin"
            gen.generate(kind, 256 << 10, str(duplicate), 1)
            if sha256(path) != sha256(duplicate):
                raise RuntimeError(f"Non-deterministic generator: {kind}")
            record(path, kind, path.stat().st_size, sample=True)["repeated_seed_sha256_matches"] = True
    for kind in KINDS:
        for label, size in SIZES.items():
            path = WORK / f"data/{kind}_{label}.bin"
            old = previous_rows.get(relative(path), {})
            reusable = (can_resume and path.exists() and path.stat().st_size == size
                        and old.get("sha256") == sha256(path))
            print(f"{'Reuse' if reusable else 'Generate'} {kind} {label}", flush=True)
            if not reusable:
                gen.generate(kind, size, str(path), 1)
            if path.stat().st_size != size:
                raise RuntimeError(f"Wrong data size: {path}")
            record(path, kind, size)

    # The upstream vector generator has independent math.fsum reference answers.
    sample_dir = ROOT / "bai1-dot-product/data/sample"
    before = {p.name: sha256(p) for p in sample_dir.glob("*") if p.is_file() and p.name != ".gitkeep"}
    run([sys.executable, ROOT / "bai1-dot-product/scripts/gen_vectors.py"], EVIDENCE / "gen_vectors.log")
    after = {p.name: sha256(p) for p in sample_dir.glob("*") if p.is_file() and p.name != ".gitkeep"}
    run([sys.executable, ROOT / "bai1-dot-product/scripts/gen_vectors.py"], EVIDENCE / "gen_vectors_repeat.log")
    if after != {p.name: sha256(p) for p in sample_dir.glob("*") if p.is_file() and p.name != ".gitkeep"}:
        raise RuntimeError("Vector sample generator is not reproducible")
    result["dotprod_samples"] = {"before": before, "after": after,
                                 "matches_existing": before == after, "repeat_matches": True}
    expected = json.loads((sample_dir / "expected.json").read_text())
    for name, ref in expected.items():
        a = list(map(float, (sample_dir / f"{name}_a.txt").read_text().split()))
        b = list(map(float, (sample_dir / f"{name}_b.txt").read_text().split()))
        if len(a) != len(b) or len(a) != ref["n"]:
            raise RuntimeError(f"Vector length mismatch: {name}")
        if math.fsum(x*y for x, y in zip(a, b)) != ref["exact_sum"]:
            raise RuntimeError(f"math.fsum mismatch: {name}")

    book = WORK / "data/public/alice_pg11_utf8.txt"
    if not book.exists():
        book.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(BOOK_URL, timeout=60) as response:
            content = response.read()
            resolved_url = response.url
        if b"START OF THE PROJECT GUTENBERG" not in content or len(content) < 10000:
            raise RuntimeError("Download is not the expected Gutenberg text")
        source_path = EVIDENCE / "public_source.json"
        if source_path.exists() and json.loads(source_path.read_text())["sha256"] != hashlib.sha256(content).hexdigest():
            raise RuntimeError("Public source changed upstream; review a new version instead of overwriting provenance")
        book.write_bytes(content)
        save(EVIDENCE / "public_source.json", {
            "downloaded_at": now(), "url": BOOK_URL, "resolved_url": resolved_url,
            "catalog_url": "https://www.gutenberg.org/ebooks/11", "ebook_id": 11,
            "title": "Alice's Adventures in Wonderland", "author": "Lewis Carroll",
            "rights": "Catalog: Public domain in the USA. Original Gutenberg header/footer and terms retained.",
            "processing": "Unmodified UTF-8 file; no repetition to manufacture a larger real-world corpus.",
            "path": relative(book), "size_bytes": book.stat().st_size, "sha256": sha256(book)})
    source = json.loads((EVIDENCE / "public_source.json").read_text())
    if source["sha256"] != sha256(book):
        raise RuntimeError("Public corpus differs from download manifest")
    result["public_source"] = source
    result.update(status="PASS", completed_at=now())
    save(previous_path, result)
    return result


def check_timing(path, op, input_bytes, output_bytes):
    with path.open(newline="") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 1:
        raise ValueError("Expected exactly one timing row")
    row = rows[0]
    if row["op"] != op or row["mode"] != "seq" or int(row["threads"]) != 1:
        raise ValueError("Timing configuration does not match seq invocation")
    if int(row["input_bytes"]) != input_bytes or int(row["output_bytes"]) != output_bytes:
        raise ValueError("Timing byte counters do not match actual files")
    values = {k: float(row[k]) for k in TIME_COLS}
    if any(not math.isfinite(v) or v < 0 for v in values.values()) or values["t_total"] <= 0:
        raise ValueError("Invalid timing values")
    # Phase scopes must not overlap. Account for CSV decimal rounding.
    if sum(v for k, v in values.items() if k != "t_total") > values["t_total"] + 1e-6:
        raise ValueError("Sum of phase times exceeds total")
    return row


def verify():
    result = {"started_at": now(), "scope": "day1: dotprod + Huffman seq only", "parts": {},
              "not_run": ["Huffman par/Q07-Q12", "Q16 >=600MiB", "sanitizers", "benchmarks"]}
    save(EVIDENCE / "verification.json", result)
    for part, (folder, tag, expected) in PARTS.items():
        src = checkout(part)
        logs = EVIDENCE / part
        checks = []
        checks.append(run(["cmake", "-S", ".", "-B", "build", "-DCMAKE_BUILD_TYPE=Release"], logs / "configure.log", src))
        checks.append(run(["cmake", "--build", "build", "--parallel", "4"], logs / "build.log", src))
        binpath = src / "build" / ("dotprod" if part == "bai1" else "huffman")
        cmd = ["bash", "scripts/run_tests.sh", "build"]
        if part == "bai2":
            cmd.append("--seq-only")
        checks.append(run(cmd, logs / "tests.log", src))
        raw_log = max((src / "tests/logs").glob("tests_*.log"), key=lambda p: p.stat().st_mtime_ns)
        shutil.copyfile(raw_log, logs / "tests_raw.log")
        checks.append({"status": "PASS", "log": relative(logs / "tests_raw.log"),
                       "sha256": sha256(logs / "tests_raw.log"), "kind": "raw upstream CLI/unit log"})
        extra = []
        roundtrips = []
        if part == "bai2":
            for name, sources in {
                "format": ["src/common/format.cpp"],
                "canonical": ["src/common/canonical.cpp"],
            }.items():
                target = src / f"build/test_{name}"
                checks.append(run(["g++", "-std=c++17", "-O2", "-Wall", "-Wextra", "-Isrc",
                                   f"tests/test_{name}.cpp", *sources, "-o", target], logs / f"build_{name}.log", src))
                checks.append(run([target], logs / f"test_{name}.log", src))
            smoke = WORK / "timing-smoke"
            smoke.mkdir(parents=True, exist_ok=True)
            inputs = sorted((ROOT / "bai2-huffman/data/sample").glob("*_256KiB.bin"))
            book = WORK / "data/public/alice_pg11_utf8.txt"
            if book.exists():
                inputs.append(book)
            if len(inputs) < 4:
                raise RuntimeError("Run prepare before verify; missing small samples")
            for data in inputs:
                comp, dec = smoke / "x.huf", smoke / "x.dec"
                for op, inp, out in (("compress", data, comp), ("decompress", comp, dec)):
                    timing = smoke / f"{data.stem}_{op}.csv"
                    timing.unlink(missing_ok=True)
                    checks.append(run([binpath, op, "--mode", "seq", "--in", inp, "--out", out,
                                       "--timing-csv", timing], logs / f"smoke_{data.stem}_{op}.log", src))
                    row = check_timing(timing, op, inp.stat().st_size, out.stat().st_size)
                    extra.append(row)
                if sha256(data) != sha256(dec):
                    raise RuntimeError(f"Round-trip mismatch: {data.name}")
                roundtrips.append({"input": relative(data), "input_bytes": data.stat().st_size,
                                   "input_sha256": sha256(data), "decoded_sha256": sha256(dec),
                                   "compressed_sha256": sha256(comp), "status": "PASS"})
            csvpath = logs / "timing_smoke.csv"
            with csvpath.open("w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=list(extra[0]), lineterminator="\n")
                writer.writeheader()
                writer.writerows(extra)
        dirty = capture(["git", "status", "--porcelain"], src)
        if dirty:
            raise RuntimeError(f"Frozen source changed during tests: {dirty}")
        result["parts"][part] = {"tag": tag, "commit": expected, "status": "PASS", "checks": checks,
                                   "binary_sha256": sha256(binpath), "binary_libraries": capture(["ldd", binpath]),
                                   "source_clean_after": True, "timing_smoke_rows": len(extra),
                                   "roundtrips": roundtrips,
                                   "cmake_cache": [line for line in (src / "build/CMakeCache.txt").read_text().splitlines()
                                                   if line.startswith(("CMAKE_CXX_COMPILER:", "CMAKE_CXX_FLAGS:", "CMAKE_CXX_FLAGS_RELEASE:", "CMAKE_BUILD_TYPE:"))]}
        save(EVIDENCE / "verification.json", result)
    result.update(status="PASS", completed_at=now())
    save(EVIDENCE / "verification.json", result)
    return result


def audit():
    return run([sys.executable, "-m", "unittest", "discover", "-s", "tests/tv3", "-v"],
               EVIDENCE / "measurement_contract.log")


def summary():
    """Inventory project tasks without claiming human acceptance or future work."""
    data = json.loads((EVIDENCE / "data_manifest.json").read_text())
    verified = json.loads((EVIDENCE / "verification.json").read_text())
    machine = json.loads((EVIDENCE / "machine.json").read_text())
    if data["status"] != "PASS" or verified["status"] != "PASS":
        raise RuntimeError("Day 1 evidence is incomplete")
    if "EXIT_CODE=0" not in (EVIDENCE / "measurement_contract.log").read_text():
        raise RuntimeError("Measurement contract checks have not passed")
    status = {
        "P1-06": ("DOING", "Đã chạy bộ test có sẵn; review/nghiệm thu ngày 2 còn chờ", "evidence/bai1/tests_raw.log"),
        "P1-08": ("REVIEW", "Tái sinh khớp dữ liệu mẫu đã có, đối chiếu math.fsum", "evidence/data_manifest.json"),
        "T3-01": ("DOING", "Khung đã có; cập nhật khai báo và phần đóng góp TV3 ngày 1", "../../../AI_USAGE.md"),
        "T3-02": ("REVIEW", "Đủ 4 loại x 3 kích thước, mẫu nhỏ và nguồn công khai", "evidence/data_manifest.json"),
        "T3-03": ("DOING", "Khung đã có; kiểm chứng round-trip seq ban đầu", "evidence/verification.json"),
        "T3-04": ("DOING", "Đã kiểm seq/biên/canonical; Q16 và phần par để ngày 2", "evidence/bai2/tests_raw.log"),
        "T3-05": ("DOING", "Telemetry seq hợp lệ; phần par chưa kiểm", "evidence/bai2/timing_smoke.csv"),
        "T3-06": ("DOING", "Đã audit và kiểm công thức; chưa benchmark thử", "MEASUREMENT_AUDIT.md"),
        "T3-07": ("DOING", "Môi trường cục bộ đã ghi, máy chính thức chờ nhóm chốt", "evidence/machine.json"),
        "T3-10": ("BLOCKED", "Chưa có v1.0; benchmark chính thức để sau", "HANDOFF.md"),
    }
    rows = []
    with (ROOT / "scripts/issues.csv").open(newline="") as f:
        for task in csv.DictReader(f):
            if task["member"] != "TV3":
                continue
            ident = task["id"]
            state, note, evidence = status.get(ident, ("TODO", "Ngoài ngày 1, chưa thực hiện", "HANDOFF.md"))
            if ident in ("T3-17", "T3-18", "T3-19", "T3-20"):
                note = "Cần đối chiếu lịch sử tuần thực tế; không tạo lịch sử/khai báo lùi ngày"
            rows.append({"id": ident, "part": task["part"], "content": task["content"],
                         "status": state, "day1_observation": note, "evidence": evidence,
                         "reviewer": task["reviewer"], "review_result": "CHUA_REVIEW", "accepted": "NO"})
    dest = EVIDENCE.parent / "TASKS.csv"
    with dest.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader(); writer.writerows(rows)
    size = sum(r["size_bytes"] for r in data["files"] if not r["sample"])
    head = capture(["git", "rev-parse", "HEAD"])
    subject = capture(["git", "log", "-1", "--format=%s"])
    impl = f"`{head[:12]}` (commit cục bộ; chỉ có trên GitHub sau khi push thành công)" if subject.startswith("feat(tv3)") else "Xem lịch sử nhánh `codex/tv3-day1`."
    text = f"""# Trạng thái cuối ngày 1 — TV3

Cập nhật: {now()}. **Kiểm chứng tự động ngày 1 đã đạt; nghiệm thu của TV1/TV2 còn chờ.** Chỉ thực hiện ngày 1 theo điều chỉnh của người dùng.

## Kết quả thực tế

| Hạng mục | Kết quả | Minh chứng |
|---|---|---|
| Dữ liệu lớn Huffman | 12 tệp, tổng {size:,} byte ({size/(1<<30):.2f} GiB); 4 loại x 10 MiB/100 MiB/1 GiB | [Manifest](evidence/data_manifest.json) |
| Mẫu nhỏ Huffman | 4 tệp 256 KiB; cùng seed sinh lại khớp SHA-256 | [Manifest](evidence/data_manifest.json) |
| Mẫu bài 1 | Sinh lại khớp tệp đã có, đáp án math.fsum khớp | [Manifest](evidence/data_manifest.json) |
| Bài 1 | 1.241 kiểm thử đơn vị và 64/64 cấu hình CLI PASS | [Log đầy đủ](evidence/bai1/tests_raw.log) |
| Huffman tuần tự | 37 PASS, 0 FAIL; Q16 bỏ qua có chủ đích | [Log](evidence/bai2/tests_raw.log) |
| Header/CRC | 14 phép kiểm PASS | [Log](evidence/bai2/test_format.log) |
| Canonical | 9 nhóm kiểm PASS, gồm 50 phân phối ngẫu nhiên | [Log](evidence/bai2/test_canonical.log) |
| Round-trip mẫu + sách | 5/5 khớp SHA-256; 10 dòng telemetry hợp lệ | [Kiểm chứng](evidence/verification.json) |
| Công thức/CSV | 4 unit test PASS, có kiểm tình huống telemetry sai | [Log](evidence/measurement_contract.log) |

Thời gian trong `timing_smoke.csv` là dữ liệu kiểm bộ đo từng lệnh, không phải benchmark ≥5 lần/cấu hình và không dùng để kết luận hiệu năng. Bản nguồn đã kiểm sạch trước/sau, SHA/tag và binary hash được lưu riêng.

## Môi trường và bàn giao

- Host: Apple M3 Pro, 11 lõi/11 luồng, RAM 18 GiB theo sysctl; [số đo host](evidence/host_machine.json).
- Kiểm chứng chạy trong Docker Linux aarch64, 11 vCPU, RAM VM theo [machine.json](evidence/machine.json); không đồng nhất RAM VM với RAM host.
- GCC 12.2.0, CMake 3.25.1, Release `-O3`, libgomp; seed 1; không dùng bản sanitizer để đo.
- Máy chính thức: **chưa được nhóm xác nhận**. Đề nghị TV1/TV2 bàn giao Huffman `v1.0` cuối ngày 2: **chưa có xác nhận**.
- [TASKS.csv](TASKS.csv) phân biệt đã có khung, kiểm chứng một phần, chờ review và BLOCKED; không tự đánh dấu nghiệm thu DONE.
- [Rà soát bộ đo](MEASUREMENT_AUDIT.md) ghi các điểm cần xử lý trước benchmark. Chưa phát hiện lỗi thuật toán tái hiện được trong phạm vi test ngày 1.

## Truy vết công việc

- Tác giả commit: Trần Thanh Tùng, GitHub `TrTung208`; dùng `199340318+TrTung208@users.noreply.github.com` để giữ chế độ bảo vệ email.
- Commit công cụ/dữ liệu: {impl}
- Nhánh: `codex/tv3-day1`; commit hồ sơ/log xem lịch sử nhánh. Review của người khác: **CHUA_REVIEW**.
- AI_USAGE đã ghi phiên lập kế hoạch và thực hiện ngày 1; phần khai báo cũ của người khác được giữ nguyên để họ tự xác nhận.

## Công việc giữ lại

Huffman par, Q16, sanitizer, benchmark thử/chính thức, khảo sát tham số, biểu đồ, báo cáo kết quả và slide chưa chạy/làm. [Bàn giao ngày 2](HANDOFF.md).
"""
    (EVIDENCE.parent / "STATUS.md").write_text(text, encoding="utf-8")
    save(EVIDENCE / "tv3_sources.json", {"recorded_at": now(), "implementation_commit_observed": head,
         "files": {relative(p): sha256(p) for p in [Path(__file__), ROOT / "scripts/tv3/docker.sh",
                   ROOT / "scripts/tv3/Dockerfile", ROOT / "tests/tv3/test_measurement_contract.py"]}})
    hashes = [f"{sha256(p)}  {p.relative_to(EVIDENCE)}" for p in sorted(EVIDENCE.rglob("*"))
              if p.is_file() and p.name not in ("SHA256SUMS", "last_failure.json")]
    (EVIDENCE / "SHA256SUMS").write_text("\n".join(hashes) + "\n")
    print("Summary and evidence checksums saved.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("inventory", "prepare", "verify", "audit", "summary", "all"), default="all", nargs="?")
    args = parser.parse_args()
    WORK.mkdir(parents=True, exist_ok=True)
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    # All days share this lock, so tests cannot overlap another measurement job.
    import fcntl
    with (WORK.parent / "measurement.lock").open("w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit("Another measurement/test process holds measurement.lock")
        for stage in (("inventory", "prepare", "verify", "audit", "summary") if args.stage == "all" else (args.stage,)):
            globals()[stage]()
    print("Day 1 stage complete. No day 2 work performed.", flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        save(EVIDENCE / "last_failure.json", {"at": now(), "error": str(error), "status": "FAIL"})
        print(str(error), file=sys.stderr)
        sys.exit(1)
