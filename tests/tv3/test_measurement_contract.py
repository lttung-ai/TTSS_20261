"""Independent checks of upstream statistics and timing telemetry. No fabricated benchmark files."""
import csv
import importlib.util
import math
from pathlib import Path
import statistics
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class MeasurementContract(unittest.TestCase):
    def test_quartiles_for_both_runners(self):
        # In-memory unit fixture, not an experiment or a results CSV.
        for folder in ("bai1-dot-product", "bai2-huffman"):
            runner = load(f"{folder}/scripts/run_bench.py", folder)
            self.assertEqual(runner.quartiles([1.0, 2.0, 3.0, 8.0, 11.0]), (2.0, 8.0))
            self.assertEqual(runner.quartiles([7.0]), (7.0, 7.0))

    def test_dotprod_summary_against_independent_statistics(self):
        runner = load("bai1-dot-product/scripts/run_bench.py", "dot_stats")
        xs = [8.0, 3.0, 1.0, 11.0, 2.0]
        got = runner.stats("compute", xs)
        self.assertEqual(got["median_compute"], statistics.median(xs))
        self.assertEqual(got["min_compute"], 1.0)
        self.assertEqual(got["max_compute"], 11.0)
        self.assertEqual(got["iqr_compute"], 6.0)
        self.assertAlmostEqual(got["std_compute"], math.sqrt(sum((x-5.0)**2 for x in xs)/4))

    def test_huffman_csv_columns_match_timer_header(self):
        runner = load("bai2-huffman/scripts/run_bench.py", "huf_cols")
        header = (ROOT / "bai2-huffman/src/timer.hpp").read_text()
        for name in runner.TIME_COLS:
            self.assertIn(name, header)

    def test_timing_validator_rejects_bad_telemetry(self):
        day1 = load("scripts/tv3/day1.py", "day1")
        base = {"mode": "seq", "threads": "1", "op": "compress", "input_bytes": "20", "output_bytes": "30",
                **{k: "0" for k in day1.TIME_COLS}}
        base["t_total"] = "1"
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "unit_fixture.csv"
            def write(row, repeat=1):
                with path.open("w", newline="") as f:
                    w = csv.DictWriter(f, fieldnames=list(row)); w.writeheader()
                    w.writerows([row]*repeat)
            write(base)
            day1.check_timing(path, "compress", 20, 30)
            for changes in ({"t_encode": "nan"}, {"t_total": "inf"}, {"t_hist": "-1"},
                            {"t_encode": "2"}, {"input_bytes": "19"}, {"mode": "par"}, {"threads": "2"}):
                with self.subTest(changes=changes):
                    write({**base, **changes})
                    with self.assertRaises(ValueError):
                        day1.check_timing(path, "compress", 20, 30)
            write(base, repeat=2)
            with self.assertRaises(ValueError):
                day1.check_timing(path, "compress", 20, 30)


if __name__ == "__main__":
    unittest.main()
