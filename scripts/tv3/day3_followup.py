#!/usr/bin/env python3
"""Follow-up 18/12: reproduce TV2's Q13 failures and audit its pilot analysis.

No release, algorithm changes, benchmark reruns or edits to historical evidence.
"""
import csv
import argparse
import fcntl
import json
from pathlib import Path
import re
import statistics
import subprocess
import sys
import time

import day1 as c
import day3 as d

ROOT=c.ROOT
DOC=ROOT/"docs/tv3/day3/updates/2026-12-18"
E=DOC/"evidence"
WORK=ROOT/"build/tv3/day3/followup_2026_12_18"
REGRESSION="9e020efc9f48a40e9af2c60551382020ee519203"
ANALYSIS="58fb2369b9d2c043dd6e4ddc670e0f4098179f30"
PARALLEL_NOTES="d18eaf30a896ba3acfee9c0204fcf0d09a73ecf8"


def logged(cmd,path,cwd):
    path.parent.mkdir(parents=True,exist_ok=True)
    tick=time.monotonic()
    with path.open("w") as out:
        out.write(json.dumps({"at":c.now(),"argv":list(map(str,cmd)),"cwd":c.relative(cwd)})+"\n");out.flush()
        p=subprocess.run(list(map(str,cmd)),cwd=cwd,stdout=out,stderr=subprocess.STDOUT,preexec_fn=c.restore_affinity)
        out.write(f"\nEXIT_CODE={p.returncode} ELAPSED_SECONDS={time.monotonic()-tick:.6f}\n")
    return p.returncode


def archive(ref,path):
    dest=E/"upstream"/Path(path).name;dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_bytes(subprocess.check_output(["git","show",f"{ref}:{path}"],cwd=ROOT))
    return {"source_sha":ref,"source_path":path,"saved_path":c.relative(dest),"sha256":c.sha256(dest)}


def snapshot():
    pr=d.api("/pulls/75")
    tags={ref:sha for sha,ref in (line.split() for line in c.capture(["git","ls-remote","--tags","origin"]).splitlines())}
    c.save(E/"github.json",{"at":c.now(),"repository":d.API,
        "pr75":{k:pr[k] for k in ("number","state","draft","updated_at","html_url","merged_at")},
        "head_sha":pr["head"]["sha"],"reviews":d.api("/pulls/75/reviews"),"comments":d.api("/issues/75/comments"),
        "remote_tags":tags,"official_status":"BLOCKED_NO_V1_0" if "refs/tags/v1.0" not in tags else "WAITING_HANDOFF_REVIEW",
        "regression_branch_sha":c.capture(["git","rev-parse","origin/codex/tv2-t2-10-q13-regression"]),
        "analysis_branch_sha":c.capture(["git","rev-parse","origin/codex/tv2-t2-12"])})
    sources=[archive(REGRESSION,"bai2-huffman/scripts/run_tests.sh"),archive(REGRESSION,"bai2-huffman/tests/README.md"),
        archive(ANALYSIS,"bai2-huffman/deliverables/report/04a_t2_12_speedup.md"),
        archive(PARALLEL_NOTES,"bai2-huffman/docs/03_parallel_notes.md")]
    c.save(E/"upstream.json",{"at":c.now(),"files":sources})


def regression():
    src=WORK/"checkout/bai2-huffman"
    if not src.exists():
        src.parent.parent.mkdir(parents=True,exist_ok=True)
        c.capture(["git","clone","--quiet","--no-hardlinks",ROOT,src.parent])
        c.capture(["git","switch","--detach",REGRESSION],src.parent)
    if c.capture(["git","rev-parse","HEAD"],src)!=REGRESSION or c.capture(["git","status","--porcelain"],src):
        raise RuntimeError("Need the clean, exact regression checkout")
    changed=c.capture(["git","diff","--name-only",d.CANDIDATE,REGRESSION,"--","bai2-huffman/src","bai2-huffman/CMakeLists.txt"])
    if changed:raise RuntimeError("Production code changed; inspect before calling this a regression of the measured candidate")
    c.run(["cmake","-S",".","-B","build","-DCMAKE_BUILD_TYPE=Release"],E/"configure.log",src)
    c.run(["cmake","--build","build","--parallel",4],E/"build.log",src)
    c.run(["ctest","--test-dir","build","--output-on-failure"],E/"ctest.log",src)
    code=logged(["bash","scripts/run_tests.sh","build"],E/"cli.log",src)
    counts=re.findall(r"KẾT QUẢ: PASS=(\d+) FAIL=(\d+)",(E/"cli.log").read_text())
    if not counts:raise RuntimeError("No CLI test summary; inspect the raw failure")
    passed,failed=map(int,counts[-1])
    exe=src/"build/huffman"
    from q13_contract import probe
    rows=probe(exe,src,WORK/"fixtures")
    control=[r for r in rows if r["valid_control"]];corrupt=[r for r in rows if not r["valid_control"]]
    failures=[r for r in corrupt if not r["requirement_met"]]
    if not all(r["requirement_met"] for r in control):raise RuntimeError("Valid controls failed; diagnose before claiming a corruption regression")
    if code!=1 or (passed,failed)!=(215,2) or len(failures)!=2 or any(r["mode"]!="seq" for r in failures):
        raise RuntimeError("Regression outcome differs from TV2 handoff; inspect actual logs")
    c.save(E/"regression.json",{"at":c.now(),"status":"CONFIRMED_CORRECTNESS_FAILURE",
        "tested_checkout_sha":REGRESSION,"production_code_identical_to":d.CANDIDATE,
        "source_clean_after":not bool(c.capture(["git","status","--porcelain"],src)),
        "cli":{"exit_code":code,"pass":passed,"fail":failed,"log":c.relative(E/"cli.log")},
        "independent_valid_controls":len(control),"independent_corrupt_checks":len(corrupt),"failures":len(failures),"cases":rows,
        "compiler":c.capture(["g++","--version"]),"effective_flags":(src/"build/CMakeFiles/huffman.dir/flags.make").read_text(),
        "binary_sha256":c.sha256(exe),"omp_env":{k:__import__('os').environ.get(k) for k in ("OMP_DYNAMIC","OMP_PLACES","OMP_PROC_BIND")}})
    print("CONFIRMED: CLI 215 PASS / 2 FAIL; six valid controls passed; two seq corruption checks failed",flush=True)


def numeric(text):
    percent=text.endswith("%")
    value=text.rstrip("%").replace(",",".")
    precision=len(value.split(".")[1]) if "." in value else 0
    scale=100 if percent else 1
    return float(value)/scale,.50001*10**(-precision)/scale


def audit_analysis():
    report=(E/"upstream/04a_t2_12_speedup.md").read_text()
    upstream_rows=[line.strip().strip("|").split("|") for line in report.splitlines() if line.startswith(("| text 10 MiB |","| random 100 MiB |"))]
    upstream_rows=[[x.strip() for x in row] for row in upstream_rows]
    output=[];checked=0
    for kind,size in (("text","10MiB"),("random","100MiB")):
        path=ROOT/f"bai2-huffman/results/day3/candidate_pilot/static/{kind}_{size}/raw.csv"
        with path.open() as f:raw=list(csv.DictReader(f))
        for op,vietnamese in (("compress","Nén"),("decompress","Giải nén")):
            def group(mode,th):
                return [r for r in raw if r["mode"]==mode and int(r["threads"])==th and r["op"]==op]
            seq,one,many=group("seq",1),group("par",1),group("par",11)
            if any(len(g)!=5 for g in (seq,one,many)):raise RuntimeError("Incomplete pilot group")
            if op=="decompress" and any(r["verified"]!="yes" for r in seq+one+many):raise RuntimeError("Unverified pilot")
            ts,t1,t11=[statistics.median(float(r["t_total"]) for r in g) for g in (seq,one,many)]
            def fraction(g,keys):return statistics.median(sum(float(r[k]) for k in keys)/float(r["t_total"]) for r in g)
            io=fraction(many,["t_io_read","t_io_write"]);tree=fraction(many,["t_tree"])
            serial=fraction(one,["t_io_read","t_tree","t_io_write"])
            s1,s11,g11=ts/t1,ts/t11,t1/t11
            amdahl=1/(serial+(1-serial)/11)
            values=[ts*1000,t1*1000,t11*1000,s1,s11,s11/11,g11,g11/11]
            phases=[io,tree,serial,amdahl,g11]
            label=f"{kind} {10 if kind=='text' else 100} MiB"
            for expected in (values,phases):
                candidates=[r for r in upstream_rows if r[:2]==[label,vietnamese] and len(r)==len(expected)+2]
                if len(candidates)!=1:raise RuntimeError("Cannot uniquely locate TV2 analysis table row")
                for printed,actual in zip(candidates[0][2:],expected):
                    rounded,tolerance=numeric(printed)
                    if abs(rounded-actual)>tolerance:raise RuntimeError(f"TV2 analysis differs: {label}/{op}: {printed} vs {actual}")
                    checked+=1
            output.append({"file":path.parent.name+".bin","op":op,"seq_total":ts,"par1_total":t1,"par11_total":t11,
                "S1":s1,"S11":s11,"E11":s11/11,"G11":g11,"G11_over_11":g11/11,
                "io_fraction_par11":io,"tree_fraction_par11":tree,"serial_fraction_par1":serial,"amdahl11_model":amdahl})
    with (E/"pilot_scaling_audit.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=output[0].keys(),lineterminator="\n");w.writeheader();w.writerows(output)
    c.save(E/"analysis_audit.json",{"at":c.now(),"status":"PASS","source_analysis_commit":ANALYSIS,
        "source_pilot_commit":"19ec2617b05b0087d142b9f2f507e0ce7a51cb6e","numeric_cells_checked":checked,
        "rounding_rule":"Half a last displayed decimal unit, percentages scaled by 100",
        "scope":"Pilot candidate only; Amdahl is an illustrative model, not measured hardware capacity",
        "files":{str(p.relative_to(ROOT)):c.sha256(p) for p in sorted((ROOT/"bai2-huffman/results/day3/candidate_pilot").rglob("raw.csv"))}})
    print("TV2 pilot analysis audited:",checked,"numeric cells",flush=True)


def main():
    global E,WORK
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--attempt",help="new replay directory, e.g. replay_01; preserve the original published evidence")
    args=ap.parse_args()
    if args.attempt:
        if not re.fullmatch(r"[A-Za-z0-9_-]+",args.attempt):raise SystemExit("Use letters, digits, '_' or '-' for attempt")
        E=DOC/"attempts"/args.attempt/"evidence"
        WORK=WORK/"attempts"/args.attempt
    if (E/"regression.json").exists():raise SystemExit("Evidence already exists; use a new --attempt name to preserve it")
    WORK.mkdir(parents=True,exist_ok=True);E.mkdir(parents=True,exist_ok=True)
    with (ROOT/"build/tv3/measurement.lock").open("w") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        snapshot();regression();audit_analysis()
        c.save(E/"artifact_sources.json",{"at":c.now(),"files":{c.relative(p):c.sha256(p) for p in (Path(__file__),ROOT/"scripts/tv3/q13_contract.py",ROOT/"scripts/tv3/day3.py",ROOT/"scripts/tv3/reporting_day3.py")}})
        (E/"SHA256SUMS").write_text("\n".join(f"{c.sha256(p)}  {p.relative_to(E)}" for p in sorted(E.rglob("*")) if p.is_file() and p.name!="SHA256SUMS")+"\n")


if __name__=="__main__":main()
