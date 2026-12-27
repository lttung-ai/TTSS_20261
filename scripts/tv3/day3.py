#!/usr/bin/env python3
"""TV3 ngày 3: cập nhật GitHub, kiểm ứng viên, đo/khảo sát có kiểm soát phiên bản.

Huffman v0.2/candidate chỉ là thử nghiệm. Official/params yêu cầu tag v1.0
và hồ sơ review/bàn giao thật, không tự tạo tag hay chấp thuận thay TV1/TV2.
"""
from __future__ import annotations
import argparse
import csv
import fcntl
import json
import os
import platform
import re
from pathlib import Path
import shutil
import subprocess
import sys
import urllib.request

import day1 as c
from validation import validate_pair

ROOT = c.ROOT
WORK = ROOT/"build/tv3/day3"
DOC = ROOT/"docs/tv3/day3"
E = DOC/"evidence"
RESULTS = ROOT/"bai2-huffman/results/day3"
CANDIDATE = "fee1c9efc78d61fcb93ee93c0076a427df9af509"
TESTED_CANDIDATE = "5ffc4fcadfbae572726493fce01d1e84f964bffe"
THREADS = sorted({1, 2, 4, 8, len(c.START_AFFINITY or range(os.cpu_count() or 1))})
THREADS = [t for t in THREADS if t <= len(c.START_AFFINITY or range(os.cpu_count() or 1))]
CHUNKS = (65536, 262144, 1048576, 4194304)
API = "https://api.github.com/repos/lttung-ai/TTSS_20261"


def api(path):
    req = urllib.request.Request(API+path, headers={"User-Agent": "TTSS-TV3-reproducibility", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)


def refresh():
    prs = api("/pulls?state=all&sort=updated&direction=desc&per_page=10")
    wanted = ("number", "title", "state", "draft", "merged_at", "updated_at", "body")
    records = [{**{k:p[k] for k in wanted}, "url":p["html_url"], "head":p["head"]["ref"],
                "head_sha":p["head"]["sha"], "base":p["base"]["ref"], "base_sha":p["base"]["sha"]} for p in prs]
    c.save(E/"github_snapshot.json", {"checked_at":c.now(), "repository":API,
        "pull_requests":records, "reviews_75":api("/pulls/75/reviews"), "comments_75":api("/issues/75/comments"),
        "issues":[api(f"/issues/{n}") for n in (56,57,59)]})
    refs = c.capture(["git", "ls-remote", "--tags", "origin"])
    tags = {ref:sha for sha,ref in (line.split() for line in refs.splitlines())}
    c.save(E/"release.json", {"checked_at":c.now(), "remote_tags":tags,
        "status":"BLOCKED_NO_V1_0" if "refs/tags/v1.0" not in tags else "WAITING_HANDOFF_REVIEW",
        "official_benchmark_started":(E/"official.json").exists()})


def inventory():
    manifest=json.loads((c.EVIDENCE/"data_manifest.json").read_text())
    benchmark_inputs=[r for r in manifest["files"] if Path(r["path"]).name in inputs()]
    c.save(E/"machine.json",{"at":c.now(),"platform":platform.platform(),"architecture":platform.machine(),
        "affinity_cpus":c.START_AFFINITY,"threads":THREADS,"compiler":c.capture(["g++","--version"]),
        "memory":{s.split(":")[0]:s.split(":")[1].strip() for s in Path("/proc/meminfo").read_text().splitlines()
                  if s.startswith(("MemTotal:","SwapTotal:"))},
        "omp":{k:os.environ.get(k) for k in ("OMP_DYNAMIC","OMP_PLACES","OMP_PROC_BIND","OMP_THREAD_LIMIT")},
        "host_reference":"docs/tv3/day1/evidence/host_machine.json","machine_selected_by_user":True,
        "cache_policy":"SHA input read before measurement; no cache eviction or fsync; bind-mount input, container tmp outputs"})
    c.save(E/"measurement_plan.json",{"at":c.now(),"official":{"tag":"v1.0","inputs":benchmark_inputs,
        "threads":THREADS,"modes":["seq","par"],"chunks":[1<<20],"schedules":["static"],"boundary":"pad",
        "reps":5,"expected_raw_rows":720,"expected_summary_rows":144},
        "params":{"files":["random_100MiB.bin","skewed_100MiB.bin"],"threads":[THREADS[-1]],
            "chunks":CHUNKS,"schedules":["static","dynamic"],"reps":5,"expected_raw_rows":320,"expected_summary_rows":64},
        "histogram":"CLI local only; atomic/local requires separate TV2 measurements, not inferred from CLI",
        "requirements":"No concurrent TV3 job; exact release SHA/tag, actual approval and final handoff logs before official"})


def clone_at(name, sha):
    dest = WORK/"checkouts"/name
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        c.capture(["git", "clone", "--no-hardlinks", "--quiet", ROOT, dest])
        c.capture(["git", "switch", "--detach", sha], dest)
    if c.capture(["git", "rev-parse", "HEAD"], dest) != sha or c.capture(["git", "status", "--porcelain"], dest):
        raise RuntimeError("Wrong or dirty experimental checkout")
    src = dest/"bai2-huffman"
    if not (src/"build/huffman").exists():
        c.run(["cmake", "-S", ".", "-B", "build", "-DCMAKE_BUILD_TYPE=Release"], E/name/"configure.log", src)
        c.run(["cmake", "--build", "build", "--parallel", 4], E/name/"build.log", src)
    cache = (src/"build/CMakeCache.txt").read_text()
    if "CMAKE_BUILD_TYPE:STRING=Release" not in cache or "SANITIZE:STRING=\n" not in cache:
        raise RuntimeError("Only Release without sanitizer may be measured")
    c.save(E/name/"build.json", {"at":c.now(), "source_sha":sha, "binary_sha256":c.sha256(src/"build/huffman"),
        "effective_flags":(src/"build/CMakeFiles/huffman.dir/flags.make").read_text(),
        "libraries":c.capture(["ldd", src/"build/huffman"]), "source_clean":True})
    return src


def candidate():
    src = clone_at("candidate", CANDIDATE)
    algorithm_paths = ["bai2-huffman/src", "bai2-huffman/CMakeLists.txt", "bai2-huffman/tests", "bai2-huffman/scripts"]
    changed = c.capture(["git", "diff", "--name-only", TESTED_CANDIDATE, CANDIDATE, "--", *algorithm_paths])
    if changed: raise RuntimeError("Candidate head differs from TV2-tested code: "+changed)
    for filename in ("t2_10_candidate_release.log", "t2_10_candidate_asan.log", "t2_10_candidate_tsan.log"):
        dest=E/"upstream"/filename;dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(subprocess.check_output(["git", "show", f"{CANDIDATE}:bai2-huffman/logs/{filename}"],cwd=ROOT))
    handoff = E/"upstream/H09_candidate.md"
    handoff.write_bytes(subprocess.check_output(["git","show",f"{CANDIDATE}:bai2-huffman/docs/06_handoff_h09.md"],cwd=ROOT))
    checks = [c.run(["ctest","--test-dir","build","--output-on-failure"],E/"candidate/ctest.log",src),
              c.run(["bash","scripts/run_tests.sh","build"],E/"candidate/cli.log",src)]
    # Prove that an untagged candidate is refused before any output is created.
    rejected = WORK/"candidate_tag_guard"
    rejected.mkdir(parents=True,exist_ok=True)
    if any(rejected.iterdir()): raise RuntimeError("Tag-guard diagnostic directory must be empty")
    cmd=[sys.executable,"scripts/run_bench.py","--bin","build/huffman","--require-tag","v1.0",
         "--out",str(rejected/"raw.csv"),"--summary",str(rejected/"summary.csv"),"--env",str(rejected/"env.json")]
    p=subprocess.run(cmd,cwd=src,capture_output=True,text=True,preexec_fn=c.restore_affinity)
    if p.returncode == 0 or any(rejected.iterdir()) or "HEAD không phải tag v1.0" not in p.stderr:
        raise RuntimeError("Candidate must fail the official-tag guard without creating output")
    c.save(E/"candidate.json",{"at":c.now(),"status":"PASS","kind":"CANDIDATE_NOT_RELEASE",
        "source_sha":CANDIDATE,"tv2_tested_sha":TESTED_CANDIDATE,"code_tests_scripts_identical":True,
        "checks":checks,"tag_guard":{"returncode":p.returncode,"stderr":p.stderr,"no_outputs":True},
        "source_clean_after":not bool(c.capture(["git","status","--porcelain"],src))})


def expected_groups(data, threads, chunk, schedule):
    name=data.name;size=data.stat().st_size
    return {(name,name.split("_")[0],str(size),mode,str(t),str(chunk),schedule,"pad",op)
            for mode,t in [("seq",1)]+[("par",t) for t in threads] for op in ("compress","decompress")}


def measurement_runtime(src):
    return {"platform": platform.platform(), "cpu_affinity": c.START_AFFINITY,
            "openmp_env": {name: value for name, value in sorted(os.environ.items())
                           if name.startswith(("OMP_", "GOMP_", "KMP_", "LIBOMP_"))},
            "binary_sha256": c.sha256(src / "build/huffman")}


def measure(src, data, dest, threads, chunk, schedule, kind, tag=None):
    """One file/chunk/schedule checkpoint. Never silently overwrite successful evidence."""
    sha=c.capture(["git","rev-parse","HEAD"],src)
    if c.capture(["git","status","--porcelain"],src): raise RuntimeError("Dirty measurement source")
    wanted=expected_groups(data,threads,chunk,schedule)
    identity={"kind":kind,"source_sha":sha,"input_sha256":c.sha256(data),"threads":threads,
              "chunk":chunk,"schedule":schedule,"reps":5,"required_tag":tag,
              "runtime":measurement_runtime(src)}
    manifest=json.loads((c.EVIDENCE/"data_manifest.json").read_text())
    original=next(r for r in manifest["files"] if ROOT/r["path"]==data)
    if original["sha256"]!=identity["input_sha256"]:
        raise RuntimeError("Input differs from the day 1 data manifest")
    marker=dest/"validation.json"
    if marker.exists():
        old=json.loads(marker.read_text())
        if old["identity"] != identity: raise RuntimeError("Existing checkpoint has a different experiment identity")
        validate_pair(dest/"raw.csv",dest/"summary.csv","huffman",wanted,5)
        for name,digest in old["files"].items():
            if c.sha256(dest/name)!=digest: raise RuntimeError("Checkpoint checksum changed")
        print("Reused verified checkpoint:",c.relative(dest),flush=True)
        return old
    scratch=WORK/"measurements"/dest.relative_to(RESULTS)
    scratch.mkdir(parents=True,exist_ok=True)
    cmd=[sys.executable,"scripts/run_bench.py","--bin","build/huffman","--files",data,
         "--threads",",".join(map(str,threads)),"--chunks",chunk,"--schedules",schedule,"--boundaries","pad","--reps",5,
         "--out",scratch/"raw.csv","--summary",scratch/"summary.csv","--env",scratch/"env.json"]
    if tag:cmd += ["--require-tag",tag]
    logdir=E/"measurements"/dest.relative_to(RESULTS)
    attempt=1
    while (logdir/f"run_{attempt:03}.log").exists():attempt+=1
    log=logdir/f"run_{attempt:03}.log"
    c.run(cmd,log,src)
    checked=validate_pair(scratch/"raw.csv",scratch/"summary.csv","huffman",wanted,5)
    env=json.loads((scratch/"env.json").read_text())
    if env["git_commit"]!=sha or env["git_dirty"] or (tag and env["git_tag_exact"]!=tag):
        raise RuntimeError("Measured source/tag provenance mismatch")
    if measurement_runtime(src) != identity["runtime"]:
        raise RuntimeError("Measurement environment or binary changed during this run")
    env["tv3_measurement_runtime"] = identity["runtime"]
    c.save(scratch / "env.json", env)
    dest.mkdir(parents=True,exist_ok=True)
    for name in ("raw.csv","summary.csv","env.json"):shutil.copyfile(scratch/name,dest/name)
    checked={"at":c.now(),"identity":identity,**checked,
             "files":{name:c.sha256(dest/name) for name in ("raw.csv","summary.csv","env.json")}}
    c.save(marker,checked)
    return checked


def inputs():
    manifest=json.loads((c.EVIDENCE/"data_manifest.json").read_text())
    expected={f"{kind}_{size}.bin" for kind in c.KINDS for size in c.SIZES}
    data={Path(r["path"]).name:ROOT/r["path"] for r in manifest["files"] if Path(r["path"]).name in expected}
    if set(data)!=expected:raise RuntimeError("Need exactly four data types and three benchmark sizes")
    return data


def candidate_pilot():
    src=clone_at("candidate",CANDIDATE)
    records=[]
    for name in ("text_10MiB.bin","random_100MiB.bin"):
        dest=RESULTS/"candidate_pilot"/"static"/Path(name).stem
        record=measure(src,inputs()[name],dest,[1,THREADS[-1]],1<<20,"static","CANDIDATE_PILOT_NOT_OFFICIAL")
        records.append({"directory":c.relative(dest),**record})
    c.save(E/"candidate_pilot.json",{"at":c.now(),"status":"PASS","runs":records})


def rehearsal():
    """Exercise the full parameter pipeline on v0.2 while v1.0 is unavailable."""
    src=c.checkout("bai2")
    records=[]
    for name in ("random_100MiB.bin","skewed_100MiB.bin"):
        for schedule in ("static","dynamic"):
            for chunk in CHUNKS:
                dest=RESULTS/"params_rehearsal_v0_2"/schedule/Path(name).stem/str(chunk)
                record=measure(src,inputs()[name],dest,[THREADS[-1]],chunk,schedule,"REHEARSAL_V0_2_NOT_OFFICIAL","v0.2")
                records.append({"directory":c.relative(dest),**record})
                c.save(E/"rehearsal.json",{"at":c.now(),"status":"IN_PROGRESS","runs":records})
    c.save(E/"rehearsal.json",{"at":c.now(),"status":"PASS","runs":records})


def verify_release_log(path, kind, sha):
    from sanitizer_logs import verify_output

    text = path.read_text(encoding="utf-8")
    verify_output(text, require_archer=kind == "tsan")
    identities = re.findall(r"(?im)^\s*(?:[A-Z0-9]+_)?(?:TESTED_COMMIT|SOURCE_SHA|GIT_COMMIT|COMMIT)\s*[:=]\s*([a-f0-9]{40})\b", text)
    cli = re.findall(r"(?m)^== KẾT QUẢ: PASS=(\d+) FAIL=(\d+)\b", text)
    explicit_failure = re.search(r"(?im)^\s*(?:FAIL\b|(?:[A-Z0-9]+_)?RESULT\s*[:=]\s*FAIL\b)|\bFAIL=[1-9]\d*\b", text)
    exits = re.findall(r"(?m)^\s*(?:[A-Z0-9]+_)?(?:CTEST_EXIT|CLI_EXIT|EXIT_CODE)=(\d+)\b", text)
    if set(identities) != {sha} or not cli or int(cli[-1][0]) == 0 or any(fail != "0" for _, fail in cli):
        raise RuntimeError(f"Log content does not prove the tested SHA and passing CLI suite: {kind}")
    if explicit_failure or any(status != "0" for status in exits):
        raise RuntimeError(f"Log records a test failure: {kind}")


def check_acceptance(tags, acceptance, root=ROOT):
    """Validate actual external handoff evidence, not a user-supplied yes/no switch."""
    if "refs/tags/v1.0" not in tags:raise RuntimeError("BLOCKED_NO_V1_0")
    sha=tags.get("refs/tags/v1.0^{}",tags["refs/tags/v1.0"])
    if acceptance.get("source_sha")!=sha:raise RuntimeError("Handoff SHA does not match remote v1.0")
    review=acceptance.get("review",{})
    if (review.get("state") not in {"APPROVED", "RELEASE_MERGED"}
            or review.get("commit_id") != acceptance.get("reviewed_sha") or not review.get("html_url")):
        raise RuntimeError("Missing real TV1 approval on the reviewed code")
    if not acceptance.get("code_identical_to_reviewed") or not acceptance.get("h09_url"):
        raise RuntimeError("Missing H09 or reviewed-code comparison")
    logs=acceptance.get("logs",{})
    if set(logs)!={"release","asan","tsan"}:raise RuntimeError("Need final Release/ASan/TSan handoff")
    for kind, log in logs.items():
        path = root / log["path"]
        if log.get("tested_sha")!=sha or log.get("status")!="PASS" or c.sha256(path)!=log.get("sha256"):
            raise RuntimeError("Final log is not verified on the exact release SHA")
        verify_release_log(path, kind, sha)
    return sha


def verify_tv1_review(acceptance, sha):
    review = acceptance["review"]
    pr_number = acceptance["pr_number"]
    if review["state"] == "RELEASE_MERGED":
        # TV1 recorded the review in H09 and merged that document into the tag.
        pr = api(f"/pulls/{pr_number}")
        handoff = c.capture(["git", "show", f"{sha}:bai2-huffman/docs/06_handoff_h09.md"])
        if not (pr["merged"] and pr["user"]["login"] == "lttung-ai"
                and pr["merged_by"]["login"] == "lttung-ai" and pr["base"]["ref"] == "main"
                and pr["merge_commit_sha"] == review["commit_id"] == sha
                and pr["html_url"] == review["html_url"]
                and all(phrase in handoff for phrase in ("TV1 đã review", "commit phát hành", "CanonDecoder"))):
            raise RuntimeError("H09 and TV1's release merge do not confirm this tag")
        return

    approved = api(f"/pulls/{pr_number}/reviews")
    tv1 = sorted((r for r in approved if r["user"]["login"] == "lttung-ai" and r["state"] != "COMMENTED"),
                 key=lambda r: r.get("submitted_at") or "")
    if (not tv1 or tv1[-1]["id"] != review["id"] or tv1[-1]["state"] != "APPROVED"
            or tv1[-1]["commit_id"] != review["commit_id"]):
        raise RuntimeError("TV1 approval is missing from the current GitHub review records")


def accepted_source():
    refresh()
    release=json.loads((E/"release.json").read_text())
    path=E/"release_acceptance.json"
    sha=check_acceptance(release["remote_tags"],json.loads(path.read_text()) if path.exists() else {})
    local=c.capture(["git","rev-parse","v1.0^{commit}"])
    if local!=sha:raise RuntimeError("Local and remote v1.0 differ; fetch and inspect before measuring")
    acceptance=json.loads(path.read_text())
    verify_tv1_review(acceptance, sha)
    changed=c.capture(["git","diff","--name-only",acceptance["reviewed_sha"],sha,"--",
                       "bai2-huffman/src","bai2-huffman/tests","bai2-huffman/scripts","bai2-huffman/CMakeLists.txt"])
    if changed:raise RuntimeError("Released code differs from the code approved by TV1")
    release.update(status="HANDOFF_VERIFIED", source_sha=sha, h09_url=acceptance["h09_url"])
    c.save(E/"release.json", release)
    return clone_at("official_"+sha[:12],sha)


def official():
    src=accepted_source()
    # Independently test newly discovered malformed-input cases even if an older
    # upstream CLI suite or historical sanitizer log did not contain them.
    from q13_contract import enforce
    checks=E/"official_checks"/c.now().replace(":","-")
    enforce(src/"build/huffman",src,WORK/"official_q13",checks/"q13.json")
    c.run(["ctest","--test-dir","build","--output-on-failure"],checks/"ctest.log",src)
    c.run(["bash","scripts/run_tests.sh","build"],checks/"cli.log",src)
    records=[]
    for name,data in sorted(inputs().items()):
        if data.suffix!=".bin":continue
        dest=RESULTS/"official"/"static"/data.stem
        records.append({"directory":c.relative(dest),**measure(src,data,dest,THREADS,1<<20,"static","OFFICIAL_V1_0","v1.0")})
        c.save(E/"official.json",{"at":c.now(),"status":"IN_PROGRESS","runs":records})
    c.save(E/"official.json",{"at":c.now(),"status":"PASS","runs":records})


def params():
    src=accepted_source()
    from official_report_day3 import experiment_specs, verified_matrix

    official_specs, _ = experiment_specs(ROOT)
    sha = c.capture(["git", "rev-parse", "HEAD"], src)
    verified_matrix(ROOT, E, RESULTS, "official", official_specs, sha, runtime=measurement_runtime(src))
    records=[]
    for name in ("random_100MiB.bin","skewed_100MiB.bin"):
        for schedule in ("static","dynamic"):
            for chunk in CHUNKS:
                dest=RESULTS/"params"/schedule/Path(name).stem/str(chunk)
                records.append({"directory":c.relative(dest),**measure(src,inputs()[name],dest,[THREADS[-1]],chunk,schedule,"PARAMS_V1_0","v1.0")})
    c.save(E/"params.json",{"at":c.now(),"status":"PASS","runs":records})


def histogram():
    """Measure TV2's two histogram implementations outside the release CLI."""
    from official_report_day3 import experiment_specs, verified_matrix
    from validation import describe, number, read

    src = accepted_source()
    sha = c.capture(["git", "rev-parse", "HEAD"], src)
    _, param_specs = experiment_specs(ROOT)
    runtime = measurement_runtime(src)
    verified_matrix(ROOT, E, RESULTS, "params", param_specs, sha, runtime=runtime)
    dest = RESULTS / "histogram"
    if dest.exists():
        raise RuntimeError("Existing histogram results must be preserved before rerunning")

    kinds = ("random", "skewed")
    files = {kind: inputs()[f"{kind}_100MiB.bin"] for kind in kinds}
    manifest = {ROOT / row["path"]: row["sha256"] for row in
                json.loads((c.EVIDENCE / "data_manifest.json").read_text())["files"]}
    digests = {kind: c.sha256(path) for kind, path in files.items()}
    if any(digests[kind] != manifest[path] for kind, path in files.items()):
        raise RuntimeError("Histogram input differs from the data manifest")

    scratch = WORK / "histogram"
    scratch.mkdir(parents=True, exist_ok=True)
    harness = ROOT / "scripts/tv3/histogram_release.cpp"
    binary = scratch / "histogram_release"
    raw = scratch / "raw.csv"
    logs = E / "histogram" / c.now().replace(":", "-")
    c.run(["g++", "-O3", "-Wall", "-Wextra", "-Wpedantic", "-std=c++17", "-fopenmp", "-Isrc",
           harness, "src/par/histogram.cpp", "-o", binary], logs / "build.log", src)
    threads = THREADS[-1]
    c.run([binary, threads, *files.values(), raw], logs / "run.log", src)

    rows = read(raw)
    expected = {(kind, variant, str(threads), str(rep)) for kind in kinds
                for variant in ("atomic", "local") for rep in range(1, 6)}
    keys = {tuple(row[field] for field in ("input", "histogram", "threads", "rep")) for row in rows}
    if len(rows) != len(expected) or keys != expected or measurement_runtime(src) != runtime:
        raise RuntimeError("Unexpected histogram matrix or runtime change")
    summary = []
    for kind in kinds:
        for variant in ("atomic", "local"):
            times = [number(row["seconds"]) for row in rows if row["input"] == kind and row["histogram"] == variant]
            if min(times) <= 0:
                raise RuntimeError("Invalid histogram timing")
            summary.append({"input": kind, "histogram": variant, **describe(times)})
    dest.mkdir()
    shutil.copyfile(raw, dest / "raw.csv")
    c.save(dest / "summary.json", {"at": c.now(), "source_sha": sha, "tag": "v1.0", "threads": threads,
        "runtime": runtime, "benchmark_binary_sha256": c.sha256(binary), "harness_sha256": c.sha256(harness),
        "input_sha256": digests, "raw_sha256": c.sha256(raw), "log_directory": c.relative(logs), "results": summary})


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("stage",choices=("refresh","inventory","candidate","candidate_pilot","rehearsal","official","params","report","official_report","histogram"))
    args=ap.parse_args();WORK.mkdir(parents=True,exist_ok=True);E.mkdir(parents=True,exist_ok=True)
    with (WORK.parent/"measurement.lock").open("w") as lock:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:raise SystemExit("Another TV3 job owns measurement.lock")
        if args.stage=="report":
            from reporting_day3 import report
            report(ROOT,E,RESULTS)
        elif args.stage=="official_report":
            from official_report_day3 import generate
            generate(ROOT,E,RESULTS)
        else:globals()[args.stage]()


if __name__=="__main__":main()
