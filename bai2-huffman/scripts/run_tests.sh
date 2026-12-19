#!/usr/bin/env bash
# Bộ test tự động (T3-03/T3-04, TV3). Dùng:
#   scripts/run_tests.sh [build_dir] [--big] [--seq-only]
# Kiểm: round-trip SHA-256 (seq và par; 1,2,4,8 thread; nhiều chunk size), trường hợp biên, seq = par (file nén giống nhau),
#       file nén hỏng (Q13), cây lệch kiểu Fibonacci (Q17), thread > số chunk (Q18), file lớn (Q16, chỉ khi --big).
# Thoát mã 0 nếu mọi test PASS, 1 nếu có FAIL.
set -u

BUILD="build"; BIG=0; SEQONLY=0
for a in "$@"; do
  case "$a" in
    --big) BIG=1 ;;
    --seq-only) SEQONLY=1 ;;   # chỉ kiểm bản tuần tự (dùng cho tag v0.1, khi bản song song chưa có)
    *) BUILD="$a" ;;
  esac
done
BIN="$BUILD/huffman"
[ -x "$BIN" ] || { [ ! -x "$BIN.exe" ] || BIN="$BIN.exe"; }
[ -x "$BIN" ] || { echo "Không thấy $BIN — hãy build trước (xem README)."; exit 2; }
command -v sha256sum >/dev/null || { echo "Cần sha256sum"; exit 2; }
command -v python3  >/dev/null || { echo "Cần python3"; exit 2; }

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
mkdir -p "$ROOT/tests/logs"
LOG="$ROOT/tests/logs/tests_$(date +%Y%m%d_%H%M%S).log"
PASS=0; FAIL=0

say()  { echo "$*" | tee -a "$LOG"; }
ok()   { PASS=$((PASS+1)); say "PASS  $*"; }
bad()  { FAIL=$((FAIL+1)); say "FAIL  $*"; }
sum()  { sha256sum "$1" | cut -d' ' -f1; }

say "== $(date -Is)  bin=$BIN  commit=$(git -C "$ROOT" rev-parse --short HEAD 2>/dev/null || echo ?)"

# ---------- sinh file thử (tất định) ----------
python3 - "$TMP" <<'PY'
import os, random, sys
d = sys.argv[1]
def w(name, data): open(os.path.join(d, name), "wb").write(data)
rnd = random.Random(2026)
w("Q01_empty.bin", b"")
w("Q02_one_byte.bin", b"A")
w("Q03_single_symbol.bin", b"A" * 100000)
w("Q04_tiny.bin", bytes(range(10)))
w("Q05_lt_chunk.bin", bytes(rnd.getrandbits(8) for _ in range(1000)))
w("Q06_all256.bin", bytes(range(256)) * 40 + bytes(reversed(range(256))) * 3)
w("Q06_not_multiple.bin", bytes(rnd.getrandbits(8) for _ in range(1000003)))
w("Q06_text.bin", (b"the quick brown fox jumps over the lazy dog " * 30000)[:1234567])
w("Q18_few_chunks.bin", bytes(rnd.getrandbits(8) % 40 for _ in range(5000)))   # ~5 chunk với chunk=1024
# Q17: phân phối Fibonacci -> cây Huffman rất lệch (độ sâu tự nhiên ~ 29 > 15)
a, b = 1, 1
buf = bytearray()
for sym in range(30):
    buf += bytes([sym]) * a
    a, b = b, a + b
buf = list(buf)
rnd.shuffle(buf)
w("Q17_fibonacci.bin", bytes(buf))
PY

# ---------- một vòng nén-giải nén ----------
# roundtrip <file> <nhãn> <các tham số chung cho nén>   (giải nén dùng cùng mode/threads)
roundtrip() {
  local f="$1" label="$2"; shift 2
  local comp="$TMP/rt.huf" dec="$TMP/rt.dec"
  rm -f "$comp" "$dec"
  if ! "$BIN" compress --in "$f" --out "$comp" "$@" >>"$LOG" 2>&1; then bad "$label: nén lỗi ($*)"; return; fi
  if ! "$BIN" decompress --in "$comp" --out "$dec" "$@" >>"$LOG" 2>&1; then bad "$label: giải nén lỗi ($*)"; return; fi
  if [ "$(sum "$f")" = "$(sum "$dec")" ]; then ok "$label ($*)"; else bad "$label: SHA-256 khác ($*)"; fi
}

for f in "$TMP"/Q*.bin; do
  name="$(basename "$f" .bin)"
  for chunk in 1024 65536 1048576; do
    roundtrip "$f" "$name round-trip" --mode seq --chunk "$chunk"
    [ "$SEQONLY" = 1 ] && continue
    for th in 1 2 4 8; do
      roundtrip "$f" "$name round-trip" --mode par --threads "$th" --chunk "$chunk"
    done
  done
  [ "$SEQONLY" = 1 ] && continue
  for sch in static dynamic; do
    roundtrip "$f" "$name schedule" --mode par --threads 4 --chunk 4096 --schedule "$sch"
  done
done

# ---------- Q07/Q10: file nén của seq và par phải giống nhau (cùng định dạng, cùng quy tắc phá hòa) ----------
for f in "$TMP"/Q06_text.bin "$TMP"/Q06_not_multiple.bin "$TMP"/Q17_fibonacci.bin; do
  [ "$SEQONLY" = 1 ] && break
  name="$(basename "$f" .bin)"
  if ! "$BIN" compress --in "$f" --out "$TMP/s.huf" --mode seq --chunk 65536 >>"$LOG" 2>&1; then
    bad "$name: không tạo được file nén tuần tự để đối chiếu"
    continue
  fi
  for sch in static dynamic; do
    for th in 1 2 4 8; do
      if "$BIN" compress --in "$f" --out "$TMP/p.huf" --mode par --threads "$th" --chunk 65536 \
          --schedule "$sch" --boundary pad >>"$LOG" 2>&1 && cmp -s "$TMP/s.huf" "$TMP/p.huf"; then
        ok "$name: seq = par (file nén giống nhau), threads=$th schedule=$sch"
      else
        bad "$name: nén par lỗi hoặc file nén seq khác par, threads=$th schedule=$sch"
      fi
    done
  done
done

# ---------- Q10: tất định — chạy lặp nhiều lần (cùng cấu hình) cho cùng file nén ----------
f="$TMP/Q06_text.bin"
if [ "$SEQONLY" = 1 ]; then M10="--mode seq"; else M10="--mode par --threads 4"; fi
"$BIN" compress --in "$f" --out "$TMP/d0.huf" $M10 --chunk 65536 >>"$LOG" 2>&1
same=1
for i in 1 2 3 4 5; do
  "$BIN" compress --in "$f" --out "$TMP/d$i.huf" $M10 --chunk 65536 >>"$LOG" 2>&1
  cmp -s "$TMP/d0.huf" "$TMP/d$i.huf" || same=0
done
if [ "$same" = 1 ]; then ok "Q10 chạy lặp 5 lần cho cùng file nén"; else bad "Q10 file nén thay đổi giữa các lần chạy"; fi

# ---------- Q17: độ dài mã trong header <= 15 (docs/02_format_spec.md: max_code_len ở byte 36, code_len[256] từ byte 37) ----------
"$BIN" compress --in "$TMP/Q17_fibonacci.bin" --out "$TMP/q17.huf" --mode seq --chunk 65536 >>"$LOG" 2>&1
if python3 - "$TMP/q17.huf" <<'PY'
import sys
g = open(sys.argv[1], "rb").read()
ok = len(g) >= 293 and g[:4] == b"HUFP" and max(g[37:293]) <= g[36] <= 15
sys.exit(0 if ok else 1)
PY
then ok "Q17 độ dài mã tối đa <= 15 với phân bố Fibonacci"; else bad "Q17 header: độ dài mã vượt 15 hoặc header sai"; fi

# ---------- Q13: file nén hỏng phải trả mã lỗi CLI và giữ nguyên file đầu ra ----------
if ! {
  printf 'BAACA' > "$TMP/pad_source.bin" &&
  "$BIN" compress --in "$TMP/Q06_text.bin" --out "$TMP/good.huf" --mode seq &&
  "$BIN" compress --in "$TMP/pad_source.bin" --out "$TMP/good_pad.huf" --mode seq --chunk 2 &&
  "$BIN" compress --in "$TMP/Q01_empty.bin" --out "$TMP/good_empty.huf" --mode seq
} >>"$LOG" 2>&1; then
  say "Q13: không tạo được file nén mẫu"
  exit 1
fi
printf 'existing output\n' > "$TMP/c.expected"
corrupt_check() {  # corrupt_check <tên> <file hỏng> <tham số giải nén>
  local name="$1" input="$2"
  shift 2
  cp "$TMP/c.expected" "$TMP/c.dec" || exit 1
  "$BIN" decompress --in "$input" --out "$TMP/c.dec" "$@" >>"$LOG" 2>&1
  local rc=$?
  if [ "$rc" -eq 1 ] && cmp -s "$TMP/c.expected" "$TMP/c.dec"; then
    ok "Q13 $name: báo lỗi và giữ nguyên đầu ra ($*)"
  else
    bad "Q13 $name: mã thoát $rc hoặc file đầu ra bị thay đổi ($*)"
  fi
}
if ! python3 - "$TMP" <<'PY'
from pathlib import Path
import sys

d = Path(sys.argv[1])
g = (d / "good.huf").read_bytes()
(d / "bad_magic.huf").write_bytes(b"XXXX" + g[4:])
(d / "bad_header_byte.huf").write_bytes(g[:40] + bytes([g[40] ^ 0xFF]) + g[41:])
(d / "trunc_header.huf").write_bytes(g[:20])
(d / "trunc_payload.huf").write_bytes(g[: len(g) // 2])
(d / "empty.huf").write_bytes(b"")

# Chunk cuối của BAACA chỉ chứa A; bit thấp nhất của byte cuối là bit đệm.
padded = (d / "good_pad.huf").read_bytes()
if padded[-1] & 1:
    raise ValueError("Q13: bit đệm cuối của file mẫu phải bằng 0")
(d / "nonzero_tail_padding.huf").write_bytes(padded[:-1] + bytes([padded[-1] | 1]))

# File nén của dữ liệu rỗng chỉ có header; nối một byte để tạo payload thừa.
empty_archive = (d / "good_empty.huf").read_bytes()
(d / "empty_with_payload.huf").write_bytes(empty_archive + b"\x00")
PY
then
  say "Q13: không tạo được dữ liệu kiểm thử file nén hỏng"
  exit 1
fi
for n in bad_magic bad_header_byte trunc_header trunc_payload empty nonzero_tail_padding empty_with_payload; do
  corrupt_check "$n" "$TMP/$n.huf" --mode seq
  if [ "$SEQONLY" = 0 ]; then
    for schedule in static dynamic; do
      corrupt_check "$n" "$TMP/$n.huf" --mode par --threads 4 --schedule "$schedule"
    done
  fi
done

# ---------- Q16: file lớn (tổng bit nén > 2^32) — chỉ chạy khi --big ----------
if [ "$BIG" = 1 ]; then
  say "-- Q16 (file lớn, có thể mất vài phút)"
  # dữ liệu ngẫu nhiên nén gần như không giảm => tổng bit nén ≈ 600MB*8 ≈ 4.8e9 > 2^32
  python3 "$ROOT/scripts/gen_data.py" --type random --size 600MB --out "$TMP/big.bin" >>"$LOG" 2>&1
  roundtrip "$TMP/big.bin" "Q16 file 600MB" --mode seq
  [ "$SEQONLY" = 1 ] || roundtrip "$TMP/big.bin" "Q16 file 600MB" --mode par --threads 4
  rm -f "$TMP/big.bin"
else
  say "-- Bỏ qua Q16 (dùng --big để chạy)"
fi

say "== KẾT QUẢ: PASS=$PASS FAIL=$FAIL   (log: $LOG)"
[ "$FAIL" -eq 0 ]
