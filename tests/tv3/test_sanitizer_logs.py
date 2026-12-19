import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts/tv3"))

from sanitizer_logs import ARCHER_LOADED, verify_output


class SanitizerOutputTest(unittest.TestCase):
    def test_diagnostic_takes_precedence_over_q13_pass(self):
        for diagnostic in ("WARNING: ThreadSanitizer: data race", "ERROR: AddressSanitizer: test fixture",
                           "example.cpp:1:1: runtime error: test fixture"):
            with self.subTest(diagnostic=diagnostic), self.assertRaisesRegex(RuntimeError, "Sanitizer diagnostic"):
                verify_output(f"{diagnostic}\nPASS  Q13\n== KẾT QUẢ: PASS=201 FAIL=0")

    def test_archer_needs_positive_activation(self):
        with self.assertRaisesRegex(RuntimeError, "Missing proof"):
            verify_output("PASS=201 FAIL=0", require_archer=True)
        verify_output(ARCHER_LOADED + "\nPASS=201 FAIL=0", require_archer=True)
