"""CSV validation failures must not silently become successful experiment evidence."""
import csv
import importlib.util
import math
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("validation", ROOT/"scripts/tv3/validation.py")
v = importlib.util.module_from_spec(spec); spec.loader.exec_module(v)


class CSVValidation(unittest.TestCase):
    def fixture(self, folder):
        raw = [{"variant": "seq", "n": "1000", "threads": "1", "block": "0", "proc_rep": str(i), "rep": "1",
                "t_compute": str(i), "t_total": str(2*i)} for i in range(1, 6)]
        summary = {"variant": "seq", "n": "1000", "threads": "1", "block": "0", "samples": "5",
                   "gflops": str(2000/3/1e9), "bandwidth_GBps": str(16000/3/1e9)}
        for label, factor in (("compute", 1), ("total", 2)):
            for metric, number in {"median": 3, "min": 1, "max": 5, "q1": 2, "q3": 4, "iqr": 2, "std": math.sqrt(2.5)}.items():
                summary[f"{metric}_{label}"] = str(number*factor)
        return raw, [summary]

    def check(self, mutate=None, reps=5):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp); raw, summary = self.fixture(folder)
            if mutate: mutate(raw, summary)
            for name, rows in (("raw.csv", raw), ("summary.csv", summary)):
                with (folder/name).open("w", newline="") as f:
                    writer = csv.DictWriter(f, fieldnames=rows[0].keys()); writer.writeheader(); writer.writerows(rows)
            return v.validate_pair(folder/"raw.csv", folder/"summary.csv", "dotprod", {("seq", "1000", "1", "0")}, reps)

    def test_valid_independent_fixture(self):
        self.assertEqual(self.check()["raw_rows"], 5)

    def test_bad_statistics_rejected(self):
        with self.assertRaises(v.InvalidMeasurement): self.check(lambda r,s: s[0].update(median_compute="4"))

    def test_nonfinite_or_negative_rejected(self):
        for invalid in ("nan", "inf", "-1", "0"):
            with self.subTest(value=invalid), self.assertRaises(v.InvalidMeasurement):
                self.check(lambda r,s: r[0].update(t_compute=invalid))

    def test_duplicate_process_repetition_rejected(self):
        with self.assertRaises(v.InvalidMeasurement): self.check(lambda r,s: r[0].update(proc_rep="2"))

    def test_missing_configuration_rejected(self):
        with self.assertRaises(v.InvalidMeasurement): self.check(lambda r,s: r[0].update(variant="omp"))

    def test_duplicate_summary_rejected(self):
        with self.assertRaises(v.InvalidMeasurement): self.check(lambda r,s: s.append(s[0].copy()))

    def test_low_repetition_count_rejected(self):
        with self.assertRaises(v.InvalidMeasurement): self.check(reps=4)

    def test_inclusive_quantile_even_sample(self):
        stats = v.describe([9., 1., 7., 3.])
        self.assertEqual((stats["median"], stats["q1"], stats["q3"]), (5., 2.5, 7.5))

    def test_unverified_huffman_decompression_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            raw = [{"file": "random.bin", "type": "random", "size_bytes": "1000", "mode": "seq", "threads": "1",
                    "chunk": "1024", "schedule": "static", "boundary": "pad", "op": "decompress", "rep": str(i),
                    "t_total": str(i), "t_decode": str(i), "verified": "yes"} for i in range(1,6)]
            summary = {k:raw[0][k] for k in ("file","type","size_bytes","mode","threads","chunk","schedule","boundary","op")}
            summary.update(n="5", median_compute="3", throughput_MBps=str(.001/3), compress_ratio="")
            for metric, value in {"median":3,"min":1,"max":5,"q1":2,"q3":4,"iqr":2,"std":math.sqrt(2.5)}.items():
                summary[f"{metric}_total"] = str(value)
            key = ("random.bin","random","1000","seq","1","1024","static","pad","decompress")
            def write():
                for name, records in (("raw.csv",raw),("summary.csv",[summary])):
                    with (folder/name).open("w",newline="") as f:
                        writer=csv.DictWriter(f,fieldnames=records[0]);writer.writeheader();writer.writerows(records)
            write()
            v.validate_pair(folder/"raw.csv",folder/"summary.csv","huffman",{key})
            raw[0]["verified"] = "NO"; write()
            with self.assertRaises(v.InvalidMeasurement):
                v.validate_pair(folder/"raw.csv",folder/"summary.csv","huffman",{key})


if __name__ == "__main__": unittest.main()
