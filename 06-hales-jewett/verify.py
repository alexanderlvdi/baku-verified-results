#!/usr/bin/env python3
"""Standalone verifier for folder 06: HJ(t,2) Rabung difference-set certificates.

Compiles checker.c into a fresh temporary directory with gcc -O3, then runs the
exact coset-label check on the three witnesses:
    HJ(16,2) >= 5,652,650   (p=5,652,649,  g=11)
    HJ(17,2) >= 11,766,218  (p=11,766,217, g=5)
    HJ(18,2) >= 23,646,674  (p=23,646,673, g=5)
and on two controls:
    r=2, p=13,  S=0,1,2,3       -> must FAIL (R) at y=5
    r=3, p=163, S=0,1,20,21     -> must PASS (Table-1 control)
The temporary binary is deleted on exit.  Relative paths only.
"""

import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent

CASES = [
    ("witness_16_2.txt", "PASS HJ(t=16,r=2)>=5652650"),
    ("witness_17_2.txt", "PASS HJ(t=17,r=2)>=11766218"),
    ("witness_18_2.txt", "PASS HJ(t=18,r=2)>=23646674"),
]
CONTROLS = [
    (("2", "13", "2", "0,1,2,3"), "FAIL (R) at y=5"),
    (("3", "163", "2", "0,1,20,21"), "PASS HJ(t=4,r=3)>=164"),
]


def main():
    t0 = time.time()
    ok = True
    with tempfile.TemporaryDirectory(prefix="hjverify_") as tmp:
        exe = Path(tmp) / "checker"
        r = subprocess.run(
            ["gcc", "-O3", "-o", str(exe), str(HERE / "checker.c")],
            capture_output=True,
            text=True,
        )
        if r.returncode:
            print(r.stderr)
            return 1

        for fname, expect in CASES:
            r, p, g, S = (HERE / fname).read_text().split()
            t = time.time()
            out = subprocess.run(
                [str(exe), r, p, g, S], capture_output=True, text=True
            ).stdout.strip()
            passed = out == expect
            print(
                "%-18s %-34s %s  (%.2f s)"
                % (
                    fname,
                    out,
                    "OK" if passed else "MISMATCH, expected " + expect,
                    time.time() - t,
                )
            )
            ok &= passed

        for args, expect in CONTROLS:
            out = subprocess.run(
                [str(exe), *args], capture_output=True, text=True
            ).stdout.strip()
            passed = out == expect
            print(
                "%-18s %-34s %s"
                % (
                    "control " + " ".join(args[:2]),
                    out,
                    "OK" if passed else "MISMATCH, expected " + expect,
                )
            )
            ok &= passed

    print(
        "\nOVERALL: %s  (total %.1f s)" % ("PASS" if ok else "FAIL", time.time() - t0)
    )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
