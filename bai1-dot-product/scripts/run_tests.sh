#!/usr/bin/env bash
# Chạy toàn bộ kiểm thử bài tích vô hướng (T P1-07, TV3). Dùng: scripts/run_tests.sh [build_dir]
#  1) build/test_dotprod  — test đơn vị (biên, nguyên chính xác, dấu xen kẽ, không căn hàng, thread > n, lặp lại, lớn)
#  2) đối chiếu CLI với đáp án độc lập (math.fsum) trên dữ liệu mẫu nhỏ trong data/sample/
# Thoát 0 nếu mọi thứ PASS.
set -u
BUILD="${1:-build}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
[ -x "$BUILD/test_dotprod" ] && [ -x "$BUILD/dotprod" ] || { echo "Chưa build đủ ($BUILD/test_dotprod, $BUILD/dotprod) — xem README."; exit 2; }
mkdir -p "$ROOT/tests/logs"
LOG="$ROOT/tests/logs/tests_$(date +%Y%m%d_%H%M%S).log"
say() { echo "$*" | tee -a "$LOG"; }

say "== $(date -Is) commit=$(git -C "$ROOT" rev-parse --short HEAD 2>/dev/null || echo ?)"
FAIL=0

say "-- [1] test đơn vị"
"$BUILD/test_dotprod" 2>&1 | tee -a "$LOG" | grep -E '^(FAIL|INFO|==)' 
[ "${PIPESTATUS[0]}" -eq 0 ] || FAIL=1

say "-- [2] đối chiếu CLI với đáp án math.fsum (dữ liệu mẫu)"
[ -f "$ROOT/data/sample/expected.json" ] || python3 "$ROOT/scripts/gen_vectors.py" >>"$LOG"
python3 - "$ROOT" "$BUILD" "$LOG" <<'PY'
import json, subprocess, sys, os
root, build, log = sys.argv[1:4]
exp = json.load(open(os.path.join(root, "data", "sample", "expected.json")))
u = 2.0 ** -53
bad = 0; total = 0
lines = []
for name, e in exp.items():
    a = os.path.join(root, "data", "sample", f"{name}_a.txt")
    b = os.path.join(root, "data", "sample", f"{name}_b.txt")
    bound = e["n"] * u * e["abs_sum"]
    for variant in ("seq", "omp", "simd", "block_simd"):
        for th in (1, 2, 4, 8):
            total += 1
            r = subprocess.run([os.path.join(build, "dotprod"), "--variant", variant, "--threads", str(th),
                                "--in-a", a, "--in-b", b, "--warmup", "0"], capture_output=True, text=True)
            ok = False; msg = ""
            if r.returncode == 0:
                got = None
                for ln in r.stdout.splitlines():
                    if ln.startswith("result="): got = float(ln.split("=", 1)[1])
                if got is not None:
                    err = abs(got - e["exact_sum"])
                    ok = err <= bound if bound > 0 else err == 0.0
                    msg = f"err={err:.3g} bound={bound:.3g}"
            else:
                msg = r.stderr.strip()[:80]
            if not ok: bad += 1
            lines.append(f"{'PASS' if ok else 'FAIL'}  sample {name} {variant} th={th} ({msg})")
open(log, "a").write("\n".join(lines) + "\n")
print("\n".join(l for l in lines if l.startswith("FAIL")))
print(f"== mẫu: {total - bad}/{total} PASS")
sys.exit(1 if bad else 0)
PY
[ $? -eq 0 ] || FAIL=1

say "== TỔNG: $([ $FAIL -eq 0 ] && echo PASS || echo FAIL)   (log: $LOG)"
exit $FAIL
