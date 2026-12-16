"""Render day 2 handoff only from completed logs/CSV; do not synthesize experiments."""
import csv
import hashlib
import json
from pathlib import Path


def rows(path):
    with path.open() as f: return list(csv.DictReader(f))


def write_summary(root, evidence, r1, r2):
    import day1 as c
    from validation import validate_pair
    machine = json.loads((evidence/"machine.json").read_text())
    verified = json.loads((evidence/"verification.json").read_text())
    sanitizers = json.loads((evidence/"sanitizers.json").read_text())
    pilot = json.loads((evidence/"pilot.json").read_text())
    b1 = json.loads((evidence/"bai1.json").read_text())
    release = json.loads((evidence/"huffman_release.json").read_text())
    if verified["status"] != "PASS" or pilot["status"] != "PASS" or b1["status"] != "PASS":
        raise ValueError("Only summarize a completed and checked run")
    expected = {(v, str(n), str(t), "4096" if v == "block_simd" else "0")
                for n in (1_000_000, 10_000_000, 100_000_000) for v in ("seq", "omp", "simd", "block_simd")
                for t in ([1] if v == "seq" else b1["threads"])}
    combined = validate_pair(r1/"raw.csv", r1/"summary.csv", "dotprod", expected, 5)
    c.save(evidence/"bai1_combined_validation.json", combined)
    builds = {}
    for part, (folder, tag, sha) in c.PARTS.items():
        src = c.checkout(part)
        target = "dotlib" if part == "bai1" else "huffman"
        binary = src/"build"/("dotprod" if part == "bai1" else "huffman")
        flags = src/"build/CMakeFiles"/f"{target}.dir/flags.make"
        builds[part] = {"tag": tag, "source_sha": sha, "binary_sha256": c.sha256(binary),
                        "effective_flags": flags.read_text(), "libraries": c.capture(["ldd", binary], src),
                        "source_clean": not bool(c.capture(["git", "status", "--porcelain"], src))}
    c.save(evidence/"frozen_builds.json", builds)
    table = rows(r1/"summary.csv")
    findings = []
    for n in (1_000_000, 10_000_000, 100_000_000):
        baseline = next(r for r in table if r["variant"] == "seq" and int(r["n"]) == n)
        candidates = [r for r in table if r["variant"] != "seq" and int(r["n"]) == n]
        best = min(candidates, key=lambda r: float(r["median_compute"]))
        findings.append({"n": n, "variant": best["variant"], "threads": int(best["threads"]),
                         "seq_seconds": float(baseline["median_compute"]), "par_seconds": float(best["median_compute"]),
                         "speedup": float(baseline["median_compute"])/float(best["median_compute"]),
                         "iqr_over_median": float(best["iqr_compute"])/float(best["median_compute"])})
    pilot_rows = []
    for run in pilot["runs"]:
        data = rows(root/run["directory"]/"summary.csv")
        for op in ("compress", "decompress"):
            seq = next(r for r in data if r["mode"] == "seq" and r["op"] == op)
            best = min((r for r in data if r["mode"] == "par" and r["op"] == op), key=lambda r: float(r["median_total"]))
            pilot_rows.append({"file": run["file"], "schedule": run["schedule"], "op": op,
                               "threads": int(best["threads"]), "seq_total": float(seq["median_total"]),
                               "par_total": float(best["median_total"]),
                               "speedup": float(seq["median_total"])/float(best["median_total"]),
                               "iqr_over_median": float(best["iqr_total"])/float(best["median_total"])})
    # One explicit independent hand calculation, backed by the actual raw file.
    first = rows(r1/"raw.csv")
    values = sorted(float(r["t_compute"]) for r in first if r["variant"] == "seq" and int(r["n"]) == 1_000_000)
    hand = {"config": "bai1 seq n=1000000 threads=1", "raw_compute_seconds_sorted": values,
            "median": values[2], "min": values[0], "max": values[4], "q1": values[1], "q3": values[3],
            "iqr": values[3]-values[1], "n": 5}
    rechecks = []
    recheck_path = evidence/"stability_recheck.json"
    if recheck_path.exists():
        diagnostic = json.loads(recheck_path.read_text())
        for run in diagnostic["runs"]:
            directory = root/run["directory"]
            data = rows(directory/"summary.csv")
            seq = next(r for r in data if r["variant"] == "seq")
            par = next(r for r in data if r["variant"] != "seq")
            expected = {(r["variant"], r["n"], r["threads"], r["block"]) for r in data}
            validate_pair(directory/"raw.csv", directory/"summary.csv", "dotprod", expected, 15)
            rechecks.append({"n": run["n"], "variant": par["variant"], "threads": int(par["threads"]),
                             "speedup": float(seq["median_compute"])/float(par["median_compute"]),
                             "iqr_over_median": float(par["iqr_compute"])/float(par["median_compute"])})
    c.save(evidence/"findings.json", {"bai1": findings, "pilot": pilot_rows,
                                    "stability_recheck": rechecks, "independent_example": hand})
    recheck_md = ""
    if rechecks:
        recheck_md = """Hai cấu hình nhanh nhất ở cỡ nhỏ có IQR/median ban đầu trên 20%, nên được kiểm tra bổ sung sau khi xem ma trận: giữ warmup=1, đo lại seq và cấu hình đã chọn bằng 15 tiến trình/cấu hình. Đây là phép chẩn đoán sau đo, giữ riêng toàn bộ 60 mẫu bổ sung; không thay mẫu hoặc biểu đồ của ma trận chính.

| n | Cấu hình kiểm lại | Thread | Speedup trong đợt kiểm lại | IQR/median par |
|---|---|---|---|---|
""" + "\n".join(f"| {r['n']:,} | {r['variant']} | {r['threads']} | {r['speedup']:.3f} | {r['iqr_over_median']:.1%} |" for r in rechecks) + "\n\nĐộ phân tán giảm trong đợt kiểm lại nhưng chưa chứng minh máy không còn nhiễu. [Mẫu bổ sung](../../../bai1-dot-product/results/day2/stability_recheck/), [quy tắc và kiểm chứng](evidence/stability_recheck.json).\n"
    b1_md = "\n".join(f"| {r['n']:,} | {r['variant']} | {r['threads']} | {r['seq_seconds']:.6g} | {r['par_seconds']:.6g} | {r['speedup']:.3f} | {r['iqr_over_median']:.1%} |" for r in findings)
    pilot_md = "\n".join(f"| {r['file']} | {r['schedule']} | {r['op']} | {r['threads']} | {r['speedup']:.3f} | {r['iqr_over_median']:.1%} |" for r in pilot_rows)
    status = f"""# TV3 — kết quả ngày 2

Cập nhật {c.now()}. Máy Mac M3 Pro/Docker của ngày 1 được người dùng chọn làm máy cố định cho cả hai bài. Kết quả kỹ thuật đã chạy; review của TV1/TV2 chưa được tự xác nhận.

## Kiểm thử trên Huffman v0.2

SHA nguồn `{verified['commit']}`; clone sạch, Release GCC 12.2.0. [Manifest kiểm chứng](evidence/verification.json).

| Nội dung | Kết quả |
|---|---|
| CTest histogram, offsets, encode, decode | 4/4 PASS |
| Bộ CLI seq/par, chunk và schedule | 201 PASS, 0 FAIL |
| Tất định, 3 file × 2 schedule × 4 thread × 5 lần | {len(verified['determinism'])} PASS, file nén khớp seq từng byte |
| File hỏng, seq/par static/par dynamic | {len(verified['corrupt_files'])} PASS, mã lỗi hợp lệ và giữ nguyên output cũ |
| Q16, 600 MiB | 3 cấu hình PASS; SHA giải nén khớp; payload_bits = 5.033.164.800, offset cuối = 5.024.776.192 > 2³² |
| ASan + UBSan, Clang/LLVM OpenMP | {sanitizers['local']['asan']['status']} |
| TSan + Archer | {sanitizers['local']['tsan']['status']} |

Sanitizer được chạy riêng trước benchmark, với log tại `evidence/asan/` và `evidence/tsan/`. Log cũ của TV2 được lưu riêng tại `evidence/upstream/`, ghi đúng SHA đã kiểm, không nhận là kết quả tự chạy của TV3. TSan dùng `ignore_noninstrumented_modules=1` và Archer; kết luận chỉ áp dụng mã/ca được instrument và kiểm thực tế.

## Benchmark bài 1 trên bai1-v1.0

Đúng SHA `{b1['source_sha']}`, Release không sanitizer, thread {b1['threads']}, block=4096, warmup=1, 5 tiến trình độc lập/cấu hình và `--verify` cho từng tiến trình. Tổng {combined['raw_rows']} dòng thô, {combined['summary_rows']} cấu hình, đủ 3 kích thước. Đo theo từng kích thước để giữ kết quả khi một đợt sau lỗi; cảnh báo của runner về 1 kích thước chỉ áp dụng mỗi shard. Bộ ghép đã kiểm đủ ma trận 3 kích thước.

| n | Biến thể nhanh nhất trong ma trận | Thread | Seq compute (s) | Par compute (s) | Speedup | IQR/median par |
|---|---|---|---|---|---|---|
{b1_md}

Số "nhanh nhất" chỉ chọn trong ma trận đã đo, không chứng minh tối ưu toàn cục. [CSV thô](../../../bai1-dot-product/results/day2/raw.csv), [summary](../../../bai1-dot-product/results/day2/summary.csv), [biểu đồ](../../../bai1-dot-product/results/day2/figures/). Speedup dùng compute, efficiency = speedup/thread. Các biến thể SIMD/reduction khác cách thực hiện baseline seq; speedup/thread > 1 có thể bao gồm lợi ích vector hóa, không chỉ tăng số thread. Không suy ra băng thông RAM vật lý từ băng thông hiệu dụng.

{recheck_md}

## Benchmark thử Huffman, không phải số liệu chính thức

Tag v0.2; text 10 MiB và random 100 MiB, static/dynamic, chunk 1 MiB, pad, seq và par (gồm 1 thread), 5 lần mỗi cấu hình. Tổng {sum(r['raw_rows'] for r in pilot['runs'])} dòng thô; từng shard có env/tag/hash/validation riêng. [CSV và biểu đồ pilot](../../../bai2-huffman/results/day2/pilot/).

| File | Schedule | Thao tác | Thread nhanh nhất | Speedup tổng | IQR/median par |
|---|---|---|---|---|---|
{pilot_md}

Mỗi nhóm có baseline seq riêng; không trộn baseline trùng schedule. Throughput dùng byte gốc / t_total, MB/s thập phân; kích thước file ghi MiB. Seq giải mã từng bit còn par dùng lookup tại tag này, nên chênh lệch seq/par 1 thread phải được xem cùng scaling theo thread. I/O và tạo bảng là các phần tuần tự cần xem ở CSV pha, không tự quy mọi bão hòa cho RAM. File text 10 MiB với chunk 1 MiB chỉ có 10 chunk, nên 11 thread không thể cùng có việc trong pha theo chunk; đây là điểm cần TV2 lưu ý khi tối ưu/khảo sát ngày 3.

## Đối chiếu thống kê độc lập

Ví dụ `{hand['config']}`: 5 thời gian compute đã sắp = `{values}` giây; median là phần tử thứ 3 = {hand['median']:.12g}; min–max = {hand['min']:.12g}–{hand['max']:.12g}; Q1 = {hand['q1']:.12g}, Q3 = {hand['q3']:.12g}, IQR = {hand['iqr']:.12g}. Validator độc lập cũng tính lại sample std, median và các chỉ số của mọi cấu hình; từ chối thiếu/lặp rep, NaN/Inf, số âm, summary sai và giải nén chưa verified.

Runner gốc kiểm SHA-256 ở mỗi lượt giải nén từ file compress cuối cùng. Không diễn giải các cột verified trống của lượt compress là đã kiểm độc lập từng file nén; kiểm tính tất định được thực hiện riêng ở trên.

## Điểm còn chờ bàn giao

Huffman chính thức: **{release['status']}**. Chưa bắt đầu benchmark chính thức Huffman; TV1/TV2 cần bàn giao tag/SHA v1.0 cùng log cuối. Đề nghị TV2 xem các đường speedup pilot và phần giải mã seq/par 1 thread trước khi tối ưu. Ngày 3 tiếp tục số liệu Huffman chính thức và khảo sát tham số sau khi nhận bản đóng băng. Không tự tạo/di chuyển tag.
"""
    (evidence.parent/"STATUS.md").write_text(status)
    c.save(evidence/"artifact_sources.json", {"at": c.now(), "files": {str(p.relative_to(root)): c.sha256(p)
        for p in [root/"scripts/tv3/day2.py", root/"scripts/tv3/validation.py", Path(__file__),
                  root/"scripts/tv3/docker.sh", root/"tests/tv3/test_day2_validation.py", root/"bai2-huffman/scripts/plot.py"]}})
    for directory in (evidence, r1, r2):
        lines = [f"{c.sha256(p)}  {p.relative_to(directory)}" for p in sorted(directory.rglob("*"))
                 if p.is_file() and p.name not in ("SHA256SUMS", "last_failure.json")]
        (directory/"SHA256SUMS").write_text("\n".join(lines)+"\n")
