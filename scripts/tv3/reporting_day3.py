"""Bản thảo thực nghiệm ngày 3; kết luận chỉ dựa trên CSV và nguồn được định danh."""
import csv
import json
from pathlib import Path

import day1 as c
from validation import validate_pair


def read(path):
    with path.open() as f:return list(csv.DictReader(f))


def followup_notice(root,prefix):
    path=root/"docs/tv3/day3/updates/2026-12-18/evidence/regression.json"
    if not path.exists():return ""
    finding=json.loads(path.read_text())
    if finding["status"]!="CONFIRMED_CORRECTNESS_FAILURE":return ""
    return f"""> **Cập nhật 18/12/2026 — lỗi đúng/sai Q13 đã tái hiện.** Bộ CLI mới trên nhánh hồi quy TV2 đạt {finding['cli']['pass']} PASS, {finding['cli']['fail']} FAIL. Hai ca seq chấp nhận bit đệm cuối khác 0 hoặc payload thừa cho dữ liệu rỗng và ghi đè đầu ra cũ; par static/dynamic từ chối đúng. Kết quả 211/211 bên dưới thuộc bộ test cũ ngày 17/12, không chứng minh hai ca mới đã đạt. Chưa đủ điều kiện đóng băng hoặc đo chính thức. [Hồ sơ cập nhật]({prefix}updates/2026-12-18/README.md), [log/ca tái hiện]({prefix}updates/2026-12-18/evidence/regression.json).

"""


def audited_phase_analysis(root):
    folder=root/"docs/tv3/day3/updates/2026-12-18/evidence"
    if not (folder/"analysis_audit.json").exists():return ""
    audit=json.loads((folder/"analysis_audit.json").read_text())
    if audit["status"]!="PASS":return ""
    data=read(folder/"pilot_scaling_audit.csv")
    lines="\n".join(f"| {r['file']} | {r['op']} | {float(r['S11']):.3f} | {float(r['E11']):.1%} | {float(r['G11']):.3f} | {float(r['io_fraction_par11']):.1%} | {float(r['amdahl11_model']):.3f} |" for r in data)
    return """## Đối chiếu phân tích TV2, cập nhật 18/12

TV3 đã tính lại 52 ô số trong báo cáo T2-12 từ CSV pilot gốc; tất cả khớp ở độ làm tròn công bố. Bảng bổ sung giữ nguyên pilot ứng viên, không phải số liệu chính thức. G(11)=T_par1/T_par11 giúp xem scaling trên cùng đường par, còn S(11)=T_seq/T_par11 gồm cả khác biệt decoder.

| File | Thao tác | S(11) | E(11) | G(11) | I/O ở par11 | A(11) minh họa |
|---|---|---|---|---|---|---|
"""+lines+"""

I/O là median của (t_io_read+t_io_write)/t_total tính từng lượt, không phải tỷ số hai median. Mô hình Amdahl dùng f=median((t_io_read+t_tree+t_io_write)/t_total) ở par1 và A(p)=1/(f+(1−f)/p). Đây là mô hình minh họa khi giả định phần còn lại chia đều, không phải phép đo giới hạn phần cứng. Đường seq đo khởi tạo CanonDecoder trong t_decode, còn par đo dựng bảng ở t_tree; không so t_tree=0 của seq như chi phí dựng bảng bằng 0.

Ở par11, I/O chiếm khoảng 39,6–56,1% tổng thời gian, còn t_tree chỉ khoảng 0,006–0,051%; tối ưu dựng mã riêng có ít dư địa trong pilot này. G(11) giải nén khoảng 3,8–3,9 lần, thấp hơn S(11) vì par1 đã nhanh hơn seq. Chỉ có par1 và par11 nên chưa xác định điểm bão hòa hoặc phân định chi phí OpenMP/bộ nhớ/lõi hỗn hợp. [Đối chiếu số liệu](../../../docs/tv3/day3/updates/2026-12-18/evidence/analysis_audit.json), [CSV dẫn xuất](../../../docs/tv3/day3/updates/2026-12-18/evidence/pilot_scaling_audit.csv), [báo cáo TV2](https://github.com/lttung-ai/TTSS_20261/blob/58fb2369b9d2c043dd6e4ddc670e0f4098179f30/bai2-huffman/deliverables/report/04a_t2_12_speedup.md).

"""


def collect(root, evidence, name, required_shards):
    manifest=json.loads((evidence/f"{name}.json").read_text())
    if manifest["status"]!="PASS" or len(manifest["runs"])!=required_shards:
        raise RuntimeError("Incomplete experiment: "+name)
    all_raw,all_summary=[],[]
    for run in manifest["runs"]:
        dest=root/run["directory"]
        marker=json.loads((dest/"validation.json").read_text())
        identity=marker["identity"]
        for file,sha in marker["files"].items():
            if c.sha256(dest/file)!=sha:raise RuntimeError("Changed checkpoint artifact")
        data=read(dest/"raw.csv")
        first=data[0]
        expected={(first["file"],first["type"],first["size_bytes"],mode,str(th),str(identity["chunk"]),identity["schedule"],"pad",op)
                  for mode,th in [("seq",1)]+[("par",th) for th in identity["threads"]] for op in ("compress","decompress")}
        validate_pair(dest/"raw.csv",dest/"summary.csv","huffman",expected,5)
        env=json.loads((dest/"env.json").read_text())
        if env["git_commit"]!=identity["source_sha"] or env["git_dirty"]:
            raise RuntimeError("Wrong source in checkpoint environment")
        all_raw.extend(data);all_summary.extend(read(dest/"summary.csv"))
    return all_raw,all_summary


def write_csv(path,rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator="\n");w.writeheader();w.writerows(rows)


def param_plots(table,out,title="THỬ NGHIỆM v0.2"):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out.mkdir(parents=True,exist_ok=True)
    for filename in sorted({r["file"] for r in table}):
        data=[r for r in table if r["file"]==filename]
        for metric in ("time","speedup","efficiency","throughput","ratio"):
            ops=("compress",) if metric=="ratio" else ("compress","decompress")
            fig,axes=plt.subplots(1,len(ops),figsize=(6*len(ops),4.5),squeeze=False)
            for ax,op in zip(axes[0],ops):
                for schedule in ("static","dynamic"):
                    points=sorted((r for r in data if r["mode"]=="par" and r["op"]==op and r["schedule"]==schedule),key=lambda r:int(r["chunk"]))
                    x,y,low,high=[],[],[],[]
                    for r in points:
                        seq=next(s for s in data if s["mode"]=="seq" and all(s[k]==r[k] for k in ("op","chunk","schedule")))
                        t=float(r["median_total"]);speed=float(seq["median_total"])/t
                        value={"time":t,"speedup":speed,"efficiency":speed/int(r["threads"]),
                               "throughput":float(r["throughput_MBps"]),"ratio":float(r["compress_ratio"] or 0)}[metric]
                        x.append(int(r["chunk"])/1024);y.append(value)
                        if metric=="time":lo,hi=float(r["min_total"]),float(r["max_total"])
                        elif metric in ("speedup","efficiency"):
                            factor=1 if metric=="speedup" else int(r["threads"])
                            lo=float(seq["median_total"])/float(r["max_total"])/factor
                            hi=float(seq["median_total"])/float(r["min_total"])/factor
                        elif metric=="throughput":
                            lo=int(r["size_bytes"])/1e6/float(r["max_total"])
                            hi=int(r["size_bytes"])/1e6/float(r["min_total"])
                        else:lo=hi=value
                        low.append(value-lo);high.append(hi-value)
                    if metric=="ratio":ax.plot(x,y,"o-",label=schedule)
                    else:ax.errorbar(x,y,yerr=[low,high],fmt="o-",capsize=3,label=schedule)
                ax.set_xscale("log",base=2);ax.set_xticks([64,256,1024,4096],["64","256","1024","4096"])
                ax.set_xlabel("Chunk (KiB)")
                ax.set_ylabel({"time":"Median total (s)","speedup":"Speedup so với seq cùng cấu hình",
                               "efficiency":"Speedup / số thread","throughput":"Throughput (MB/s, thập phân)",
                               "ratio":"Kích thước nén / gốc"}[metric])
                ax.set_title(op);ax.grid(alpha=.3);ax.legend()
            fig.suptitle(f"{title} — {filename}, par 11 thread, pad")
            if metric!="ratio":fig.text(.5,.01,"Thanh sai số: min–max thời gian par quy đổi; baseline seq cố định tại median, không phải CI",ha="center",fontsize=8)
            fig.tight_layout(rect=[0,.04,1,1]);fig.savefig(out/f"{Path(filename).stem}_{metric}.png",dpi=150);plt.close(fig)


def bai1_report(root,evidence):
    table=read(root/"bai1-dot-product/results/day2/summary.csv")
    expected={(v,str(n),str(t),"4096" if v=="block_simd" else "0")
              for n in (1000000,10000000,100000000) for v in ("seq","omp","simd","block_simd")
              for t in ([1] if v=="seq" else [1,2,4,8,11])}
    validate_pair(root/"bai1-dot-product/results/day2/raw.csv",root/"bai1-dot-product/results/day2/summary.csv","dotprod",expected,5)
    lines=[];rows=[]
    for n in (1000000,10000000,100000000):
        baseline=next(r for r in table if r["variant"]=="seq" and int(r["n"])==n)
        for variant in ("seq","omp","simd","block_simd"):
            best=min((r for r in table if r["variant"]==variant and int(r["n"])==n),key=lambda r:float(r["median_compute"]))
            med=float(best["median_compute"]);speed=float(baseline["median_compute"])/med;threads=int(best["threads"])
            row={"n":n,"variant":variant,"threads":threads,"median_compute":med,"speedup":speed,"efficiency":speed/threads,
                 "bandwidth_GBps":float(best["bandwidth_GBps"]),"iqr_over_median":float(best["iqr_compute"])/med}
            rows.append(row)
            lines.append(f"| {n:,} | {variant} | {threads} | {med*1000:.4f} | {speed:.3f} | {speed/threads:.3f} | {row['bandwidth_GBps']:.2f} | {row['iqr_over_median']:.1%} |")
    data=json.loads((root/"docs/tv3/day2/evidence/findings.json").read_text())
    recheck="\n".join(f"| {r['n']:,} | simd / 4 | {r['speedup']:.3f} | {r['iqr_over_median']:.1%} |" for r in data["stability_recheck"])
    dest=root/"bai1-dot-product/deliverables/report/04_results.md"
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text("""# Bài 1 — thực nghiệm (bản thảo ngày 3)

## Môi trường, dữ liệu và phương pháp

Máy cố định: Mac M3 Pro, 11 lõi vật lý/11 luồng logic, RAM 18 GiB; Docker Debian 12 aarch64, 11 vCPU, RAM VM khoảng 7,75 GiB. GCC 12.2/libgomp, Release với cờ hiệu lực `-O3 -Wall -Wextra -Wpedantic -fopenmp -std=c++17`. Ghim luồng `OMP_DYNAMIC=FALSE`, `OMP_PROC_BIND=close`, `OMP_PLACES=cores`. Xem [môi trường đầy đủ](../../../docs/tv3/day2/ENVIRONMENT.md) và [dấu vết build](../../../docs/tv3/day2/evidence/frozen_builds.json).

Nguồn đóng băng `bai1-v1.0`, SHA `6cf2ac06bf2a8df48480d7023b6f5d71342d6d43`, checkout sạch. Dữ liệu hai vector double do chương trình sinh ở n=10⁶, 10⁷, 10⁸; n=10⁸ chiếm khoảng 1,6 GB cho hai vector. Các biến thể seq, omp, simd, block_simd (block=4096); thread 1/2/4/8/11, seq=1. Mỗi cấu hình chạy 5 tiến trình độc lập, warmup=1 và 1 mẫu tính thời gian trong mỗi tiến trình. `--verify` bật; chi phí đối chiếu đáp án nằm sau số đo compute.

Tổng 240 mẫu/48 cấu hình, giữ toàn bộ giá trị, không bỏ ngoại lai. Median là chỉ số chính; CSV kèm min–max, Q1/Q3 nội suy inclusive, IQR=Q3−Q1 và độ lệch chuẩn mẫu (mẫu số n−1). Validator độc lập tính lại các thống kê và kiểm đủ ma trận, rep và thời gian hữu hạn. Speedup S=T_seq_compute/T_variant_compute; efficiency E=S/p. GFLOPS=2n/T/10⁹; băng thông hiệu dụng=16n/T/10⁹ GB/s.

## Kiểm đúng

Trên tag trên, bộ kiểm thử ngày 1 đạt 1.241 unit test và 64/64 cấu hình CLI; mỗi lượt benchmark ngày 2 bật verify. [Log test](../../../docs/tv3/day1/evidence/bai1/tests_raw.log), [manifest ma trận chính](../../../docs/tv3/day2/evidence/bai1_combined_validation.json), [CSV thô](../../results/day2/raw.csv), [thống kê](../../results/day2/summary.csv).

## Kết quả

Bảng chọn thread nhanh nhất *trong từng biến thể và kích thước đã đo*, không khẳng định tối ưu toàn cục. Độ phân tán đi kèm giúp đánh giá các thời gian ngắn.

| n | Biến thể | Thread chọn | Median compute (ms) | S | E | Băng thông hiệu dụng GB/s | IQR/median |
|---|---|---|---|---|---|---|---|
"""+"\n".join(lines)+"""

![Thời gian theo kích thước](../../results/day2/figures/time_vs_n.png)

![Speedup block_simd, block4096](../../results/day2/figures/speedup_block_simd_B4096.png)

Các hình speedup/efficiency/băng thông của cả ba biến thể có trong [thư mục 10 hình](../../results/day2/figures/). Biểu đồ giữ ma trận 5 lần ban đầu; đọc IQR cùng median, không chỉ đường nối các điểm.

## Độ ổn định và giới hạn diễn giải

Hai cấu hình nhanh nhất toàn ma trận ở n=10⁶ và 10⁷ đều là simd/4, nhưng IQR/median lần lượt 50,7% và 40,2%. Sau khi xem số liệu, TV3 đo chẩn đoán riêng 15 tiến trình/cấu hình cho seq và simd/4 (60 mẫu), giữ warmup=1. Không thay 240 mẫu hoặc biểu đồ chính bằng đợt mới. Kết quả đợt kiểm lại:

| n | Cấu hình kiểm lại | S trong đợt kiểm lại | IQR/median par |
|---|---|---|---|
"""+recheck+"""

Độ phân tán giảm ở đợt kiểm lại, nhưng đây là kiểm tra sau đo, không chứng minh các cấu hình khác có cùng độ ổn định. [CSV chẩn đoán](../../results/day2/stability_recheck/), [quy tắc chọn](../../../docs/tv3/day2/evidence/stability_recheck.json).

Ở n=10⁸, block_simd/4 nhanh nhất trong ma trận với S≈7,59; tăng lên 8 hoặc 11 thread không giảm median thêm. Quan sát này phù hợp với chi phí OpenMP, chia việc và giới hạn truy cập bộ nhớ, nhưng chưa có bộ đếm phần cứng để phân định nguyên nhân. SIMD/reduction thay cách thực hiện baseline seq; E>1 bao gồm lợi ích vector hóa và không được diễn giải là hiệu suất mở rộng thread thuần. Băng thông hiệu dụng tính theo dữ liệu thuật toán, có thể phản ánh cache, không phải phép đo trực tiếp băng thông RAM.

M3 Pro có lõi hỗn hợp; 11 vCPU không phải 11 lõi hiệu năng bằng nhau. Không khóa governor/xung/nhiệt độ hoặc đóng tự động mọi ứng dụng nền; benchmark hai bài và sanitizer không chạy đồng thời trong quy trình TV3. Kết quả áp dụng môi trường đã ghi, không suy rộng sang Windows/x86 hoặc máy khác.

## Tái lập và tình trạng review

Từ gốc kho: `bash scripts/tv3/docker.sh day2 bai1`, sau đó `bash scripts/tv3/docker.sh day2 recheck` nếu cần chẩn đoán theo quy tắc, và `bash scripts/tv3/docker.sh day3 report` để dựng lại bản thảo. Stage benchmark sẽ chạy lại phép đo; không cần chạy lại nếu chỉ muốn dựng báo cáo từ CSV đã công bố. Cần chuẩn bị image/clone theo [README ngày 1](../../../docs/tv3/day1/README.md).

Bản thảo do TV3 chuẩn bị, còn chờ TV1/TV2 review; không tự đánh dấu nghiệm thu hoặc thay phần phân tích thuật toán của thành viên khác.
""")
    c.save(evidence/"bai1_findings.json",{"at":c.now(),"source":"day2 frozen-tag CSV; no new primary samples","rows":rows})


def report(root,evidence,results):
    pilot_raw,pilot=collect(root,evidence,"candidate_pilot",2)
    raw,params=collect(root,evidence,"rehearsal",16)
    from day3 import CANDIDATE, CHUNKS
    if {r["file"] for r in pilot}!={"text_10MiB.bin","random_100MiB.bin"} or len(pilot_raw)!=60 or len(pilot)!=12:
        raise RuntimeError("Candidate pilot differs from the two-file matrix")
    for name,sha,kind in (("candidate_pilot",CANDIDATE,"CANDIDATE_PILOT_NOT_OFFICIAL"),
                          ("rehearsal",c.PARTS["bai2"][2],"REHEARSAL_V0_2_NOT_OFFICIAL")):
        manifest=json.loads((evidence/f"{name}.json").read_text())
        if any(r["identity"]["source_sha"]!=sha or r["identity"]["kind"]!=kind for r in manifest["runs"]):
            raise RuntimeError("Mixed source versions in experiment")
    expected={(file,f.split("_")[0],str(100<<20),mode,str(t),str(ch),sch,"pad",op)
              for f in ("random_100MiB.bin","skewed_100MiB.bin") for file in [f]
              for ch in CHUNKS for sch in ("static","dynamic") for mode,t in (("seq",1),("par",11))
              for op in ("compress","decompress")}
    dest=results/"params_rehearsal_v0_2"
    write_csv(dest/"raw.csv",raw);write_csv(dest/"summary.csv",params)
    combined=validate_pair(dest/"raw.csv",dest/"summary.csv","huffman",expected,5)
    c.save(evidence/"rehearsal_combined_validation.json",combined)
    param_plots(params,dest/"figures")
    for run in json.loads((evidence/"candidate_pilot.json").read_text())["runs"]:
        directory=root/run["directory"]
        c.run(["python3",root/"bai2-huffman/scripts/plot.py","--summary",directory/"summary.csv","--out",directory/"figures"],
              evidence/"plots"/(directory.name+".log"))
    bai1_report(root,evidence)
    observations=[]
    for file in sorted({r["file"] for r in params}):
        for op in ("compress","decompress"):
            for schedule in ("static","dynamic"):
                data=[r for r in params if r["file"]==file and r["op"]==op and r["mode"]=="par" and r["schedule"]==schedule]
                best=min(data,key=lambda r:float(r["median_total"]))
                observations.append({"file":file,"op":op,"schedule":schedule,"chunk":int(best["chunk"]),
                    "median_total":float(best["median_total"]),"iqr_over_median":float(best["iqr_total"])/float(best["median_total"])})
    pilot_lines=[]
    for file in sorted({r["file"] for r in pilot}):
        for op in ("compress","decompress"):
            seq=next(r for r in pilot if r["file"]==file and r["op"]==op and r["mode"]=="seq")
            for r in (r for r in pilot if r["file"]==file and r["op"]==op and r["mode"]=="par"):
                pilot_lines.append(f"| {file} | {op} | {r['threads']} | {float(seq['median_total']):.6f} | {float(r['median_total']):.6f} | {float(seq['median_total'])/float(r['median_total']):.3f} |")
    param_lines="\n".join(f"| {r['file']} | {r['op']} | {r['schedule']} | {r['chunk']//1024} | {r['median_total']:.6f} | {r['iqr_over_median']:.1%} |" for r in observations)
    snapshot=json.loads((evidence/"github_snapshot.json").read_text())
    release=json.loads((evidence/"release.json").read_text())
    text=f"""# Huffman — thực nghiệm (bản thảo ngày 3)

{followup_notice(root,'../../../docs/tv3/day3/')}
## Phiên bản và trạng thái hiện tại

Kiểm GitHub lúc {snapshot['checked_at']}: [PR #75](https://github.com/lttung-ai/TTSS_20261/pull/75) là ứng viên mới, head `{CANDIDATE}`, chưa phải tag đóng băng. Trạng thái chính thức **{release['status']}**; chưa có bộ số liệu chính thức v1.0, chưa hoàn tất T3-10/T3-11/T3-13. [Snapshot](../../../docs/tv3/day3/evidence/github_snapshot.json), [tag remote](../../../docs/tv3/day3/evidence/release.json), [H09 ứng viên](../../../docs/tv3/day3/evidence/upstream/H09_candidate.md).

Môi trường Mac M3 Pro/Docker đã chọn như [hồ sơ ngày 2](../../../docs/tv3/day2/ENVIRONMENT.md), cùng affinity/compiler/Release, không chạy các phép đo đồng thời. Dữ liệu sinh seed 1 với SHA-256 từ ngày 1, gồm text/random/skewed/binary ở 10 MiB/100 MiB/1 GiB. Không tự chuyển số đo v0.2 hoặc ứng viên thành số liệu v1.0.

## Kiểm thử và thử công cụ trên ứng viên mới

TV3 chạy lại Release CTest 7/7 và CLI 211/211 trên head ứng viên; không chạy lại Q16 600 MiB hoặc sanitizer ngày 3. Log Q16/sanitizer của TV2 được lưu riêng, tested SHA `5ffc4fcadfbae572726493fce01d1e84f964bffe`; mã nguồn, CMake, test và script của head ứng viên được so Git diff và không thay đổi so với SHA TV2 đã kiểm. Đây là đối chiếu nguồn, không phải khai báo đã kiểm sanitizer trên commit head. [Log TV3](../../../docs/tv3/day3/evidence/candidate/), [manifest](../../../docs/tv3/day3/evidence/candidate.json).

Runner với `--require-tag v1.0` đã từ chối ứng viên trước khi ghi CSV/env. Pilot mới chỉ dùng static, chunk1MiB, seq/par1/par11, text10MiB/random100MiB, 5 lần/cấu hình: {len(pilot_raw)} lượt và {len(pilot)} nhóm. Mọi lượt giải nén khớp SHA-256. Đo tổng thời gian riêng cho nén/giải nén:

| File | Thao tác | Par thread | Seq median total (s) | Par median total (s) | S |
|---|---|---|---|---|---|
"""+"\n".join(pilot_lines)+f"""

[CSV/env/biểu đồ ứng viên](../../results/day3/candidate_pilot/). Thay đổi T2-16 nằm ở bộ đệm bit của đường giải mã par; baseline seq vẫn dùng CanonDecoder. Số đo này khác ngày 2 về phiên bản và thời điểm; không suy ra mức cải thiện nhân quả bằng cách chia hai đợt đo. TV2 có [phép đo cặp trước/sau trên Windows](https://github.com/lttung-ai/TTSS_20261/blob/feature/tv2-t2-16/bai2-huffman/docs/07_t2_16_decode_optimization.md); không trộn số liệu đó với máy Mac.

{audited_phase_analysis(root)}## Chạy thử khảo sát tham số, v0.2

Vì chưa có v1.0, ma trận khảo sát được chạy để kiểm quy trình trên v0.2: random/skewed100MiB × chunk64/256/1024/4096KiB × static/dynamic × seq/par11 × compress/decompress ×5 = {len(raw)} lượt/{len(params)} nhóm. Đây là **REHEARSAL_V0_2_NOT_OFFICIAL**, phải đo lại trên bản đóng băng sau T3-10. Không thay kết quả khảo sát v1.0 bằng bảng dưới.

| File | Thao tác | Schedule | Chunk nhanh nhất trong khảo sát (KiB) | Median total (s) | IQR/median |
|---|---|---|---|---|---|
{param_lines}

[CSV thô/tổng hợp](../../results/day3/params_rehearsal_v0_2/), [10 biểu đồ khảo sát thử](../../results/day3/params_rehearsal_v0_2/figures/). Mỗi chunk/schedule có baseline seq riêng, không ghép baseline trùng. Kết quả "nhanh nhất" chỉ là lựa chọn từ 4 chunk đã đo; cần xem IQR/min–max/std và không chọn một chunk tối ưu chung cho mọi loại dữ liệu dựa trên bảng này.

## Phương pháp đo, công thức và giới hạn

Mỗi cấu hình gồm 5 lần chạy tiến trình độc lập. Median, min–max, Q1/Q3 inclusive, IQR và độ lệch chuẩn mẫu được ghi trong summary và tính lại độc lập từ raw. S=T_seq_total/T_par_total theo cùng file/chunk/schedule/op; E=S/p. Throughput=byte dữ liệu gốc/T_total/10⁶ MB/s; ratio=byte nén/byte gốc. Throughput giải nén vẫn dùng kích thước gốc. Kích thước file/chunk ghi MiB/KiB, không nhầm với đơn vị thập phân của throughput.

Mọi lượt giải nén được runner đối chiếu SHA-256. Runner nén 5 lần rồi giải nén 5 lần từ file nén cuối; không tuyên bố đã round-trip riêng từng file của 5 lượt nén. Ngày 2 có kiểm tất định độc lập trên v0.2; ứng viên có đối chiếu seq/par trong bộ CLI ngày 3. Đầu vào được đọc để hash trước đo; không xóa cache hoặc fsync. Input bind mount, output tạm trong container; I/O tổng không đại diện SSD thuần.

Histogram production dùng local+reduction, có hàm atomic trong mã và unit test đối chiếu đúng nhưng chưa thấy CSV benchmark riêng của TV2 cho atomic/local. Vì CLI không chọn histogram, ma trận này không gắn nhãn atomic hoặc suy ra speedup atomic/local từ t_hist. CLI chỉ hỗ trợ boundary pad; pack/atomic OR không được đưa vào ma trận. Giới hạn này giữ nguyên trong khảo sát chính thức nếu chưa có bàn giao mới.

Để giải thích bão hòa, đối chiếu t_io_read/t_hist/t_tree/t_encode/t_decode/t_io_write với t_total; không tự quy toàn bộ cho RAM. Pha nối tiếp, chi phí OpenMP, số chunk và lõi hỗn hợp đều có thể ảnh hưởng; chưa đo bộ đếm cache hoặc băng thông vật lý. Không dùng số liệu pilot làm kết luận hiệu năng cuối.

## Cần bổ sung sau bàn giao

1. Nhận v1.0, review TV1 và log TV2 trên đúng SHA; kiểm lại tag/clone sạch, ghi acceptance có link minh chứng.
2. Chạy 12 file chính thức, mỗi file seq và par1/2/4/8/11, chunk1MiB, static, nén/giải nén, 5 lần: 720 lượt/144 nhóm. Có thể chia shard theo file, giữ log lỗi và chỉ chạy lại phần bị ảnh hưởng.
3. Khi T3-10 hoàn tất, chạy ma trận tham số trên đúng v1.0 (320 lượt/64 nhóm) và nhận đo histogram riêng từ TV2 nếu có.
4. Xuất biểu đồ chính thức speedup/efficiency/throughput/ratio, phân tích phiên bản cuối và đưa bảng/hình vào phần này. Review TV1/TV2 còn chờ; chưa tự nghiệm thu.
"""
    official_available = (results / "official_report/bench_summary.csv").is_file()
    c.save(evidence/"findings.json",{"at":c.now(),"candidate_source":CANDIDATE,"rehearsal":observations,
        "official_huffman":"AVAILABLE" if official_available else "NOT_MEASURED",
        "candidate_raw_rows":len(pilot_raw),"rehearsal_raw_rows":len(raw)})
    if not official_available:
        path = root / "bai2-huffman/deliverables/report/04_results.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        (evidence.parent/"STATUS.md").write_text(f"""# TV3 — tiến độ ngày 3

{followup_notice(root,'')}
Cập nhật {c.now()}, nguồn GitHub kiểm lúc {snapshot['checked_at']}. Người dùng đã chốt Mac/Docker cho cả hai bài.

| Sản phẩm | Trạng thái | Minh chứng |
|---|---|---|
| Tiến độ GitHub mới | Đã đối chiếu PR75 ứng viên, PR73/74 draft và tag remote | [Snapshot](evidence/github_snapshot.json), [tag](evidence/release.json) |
| Kiểm ứng viên trên máy TV3 | CTest7/7, CLI211/211; guard từ chối v1.0 | [Manifest](evidence/candidate.json) |
| Pilot ứng viên mới | 60 lượt/12 nhóm, 14 hình; không chính thức | [CSV/hình](../../../bai2-huffman/results/day3/candidate_pilot/) |
| Chạy thử quy trình khảo sát v0.2 | 320 lượt/64 nhóm, 10 hình; không chính thức | [CSV/hình](../../../bai2-huffman/results/day3/params_rehearsal_v0_2/) |
| Bài 1: bản thảo thực nghiệm và hình cuối | Dùng đủ 240 mẫu/48 nhóm + 60 mẫu chẩn đoán ngày 2; còn chờ review | [Bản thảo](../../../bai1-dot-product/deliverables/report/04_results.md) |
| Huffman: bản thảo môi trường/phương pháp/kiểm thử/thử nghiệm | Đã viết, số liệu chính thức và phân tích cuối còn chờ | [Bản thảo](../../../bai2-huffman/deliverables/report/04_results.md) |
| T3-10 benchmark chính thức và T3-11 khảo sát v1.0 | **{release['status']}** | Chờ TV1/TV2 review/tag/log cuối |
| T3-13 hình và phân tích Huffman cuối | BLOCKED, chưa thay bằng số liệu thử | Phụ thuộc hai hàng trên |

Chưa hoàn thành toàn bộ ngày 3. Không tạo tag, merge PR hoặc tự xác nhận review. [Bàn giao và điều kiện tiếp tục](HANDOFF.md).
""")
    source_files=[root/"scripts/tv3/day3.py",Path(__file__),root/"scripts/tv3/docker.sh",root/"scripts/tv3/validation.py",
                  root/"tests/tv3/test_day3_release.py"]
    c.save(evidence/"artifact_sources.json",{"at":c.now(),"files":{c.relative(p):c.sha256(p) for p in source_files}})
    for directory in (evidence,results):
        lines=[f"{c.sha256(p)}  {p.relative_to(directory)}" for p in sorted(directory.rglob("*")) if p.is_file() and p.name!="SHA256SUMS"]
        (directory/"SHA256SUMS").write_text("\n".join(lines)+"\n")
