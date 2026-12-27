"""Independent valid/corrupt HUFP probes; require exit 1 and intact old output."""
import subprocess
import day1 as c


def probe(exe,src,fixtures):
    fixtures.mkdir(parents=True,exist_ok=True)
    rows=[]
    for name,data in (("nonzero_tail_padding",b"BAACA"),("empty_with_payload",b"")):
        inp=fixtures/(name+".bin");inp.write_bytes(data)
        good=fixtures/(name+".good.huf")
        c.capture([exe,"compress","--in",inp,"--out",good,"--mode","seq","--chunk",2],src)
        blob=good.read_bytes()
        if name=="nonzero_tail_padding":
            if blob[-1]&1:raise RuntimeError("Fixture tail bit must initially be zero")
            broken=blob[:-1]+bytes([blob[-1]|1])
        else:broken=blob+b"\0"
        bad=fixtures/(name+".bad.huf");bad.write_bytes(broken)
        for mode,schedule,threads in (("seq","static",1),("par","static",4),("par","dynamic",4)):
            for valid,archive_path in ((True,good),(False,bad)):
                out=fixtures/"out.bin";sentinel=b"existing output must survive\n";out.write_bytes(sentinel)
                cmd=[str(exe),"decompress","--in",str(archive_path),"--out",str(out),"--mode",mode,
                     "--threads",str(threads),"--schedule",schedule]
                p=subprocess.run(cmd,cwd=src,capture_output=True,text=True,preexec_fn=c.restore_affinity)
                unchanged=out.read_bytes()==sentinel
                ok=(p.returncode==0 and out.read_bytes()==data) if valid else (p.returncode==1 and unchanged)
                rows.append({"case":name,"valid_control":valid,"mode":mode,"schedule":schedule,"threads":threads,
                    "returncode":p.returncode,"output_unchanged":unchanged,"output_bytes":out.stat().st_size,
                    "output_sha256":c.sha256(out),"archive_sha256":c.sha256(archive_path),"input_sha256":c.sha256(inp),
                    "stderr":p.stderr.strip(),"requirement_met":ok})
    return rows


def enforce(exe,src,fixtures,evidence):
    rows=probe(exe,src,fixtures)
    failures=[r for r in rows if not r["requirement_met"]]
    c.save(evidence,{"at":c.now(),"source_sha":c.capture(["git","rev-parse","HEAD"],src),
        "status":"FAIL" if failures else "PASS","cases":rows})
    if failures:
        raise RuntimeError(f"BLOCKED_Q13_CORRECTNESS: {len(failures)} format/output-preservation checks failed")
