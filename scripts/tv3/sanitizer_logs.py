"""Check raw sanitizer output even when a negative CLI test exits successfully."""

import re


DIAGNOSTIC = re.compile(
    r"(?:ERROR|WARNING|SUMMARY|FATAL):\s*(?:AddressSanitizer|LeakSanitizer|ThreadSanitizer|UndefinedBehaviorSanitizer)"
    r"|\bruntime error:|\bAddressSanitizer:DEADLYSIGNAL", re.IGNORECASE,
)
ARCHER_LOADED = "Archer detected OpenMP application with TSan"


def verify_output(text, *, require_archer=False):
    match = DIAGNOSTIC.search(text)
    if match:
        raise RuntimeError(f"Sanitizer diagnostic: {match.group()}")
    if require_archer and ARCHER_LOADED not in text:
        raise RuntimeError("Missing proof that Archer detected an OpenMP application")
