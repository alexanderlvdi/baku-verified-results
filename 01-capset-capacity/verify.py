#!/usr/bin/env python3
"""Exact verification of the chained cap-set capacity certificates.

Confirms  Lambda > 2.2296357841  (published prior bound: Lu, arXiv:2611.30110v1,
Lambda > 2.229206468135675727981404).

Three exact certificates form a chain; each link proves target > seed, with
seed = the previous link's target, and the first link is seeded at Lu's bound.
Every decision is integer / Fraction arithmetic (no float in any comparison).

  check_cert.py  L17c1.json   seed = Lu's bound               -> target 2.2296351755
  check_cert2.py L17c2.json   prior = L17c1 (sha256 pinned)   -> target 2.2296357832
  check_cert2.py L17c3.json   prior = L17c2 (sha256 pinned)   -> target 2.2296357841

Exit 0 iff all three links pass and the certified 1e-14 grid value is at least
2.2296357841.  usage:  python3 verify.py
"""

import contextlib
import io
import os
import re
import runpy
import sys

sys.dont_write_bytecode = True  # keep the folder free of __pycache__

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET_GRID = 222963578411157  # 222963578411157/10^14 = 2.22963578411157 > 2.2296357841
CASES = (
    ("check_cert.py", "L17c1.json"),
    ("check_cert2.py", "L17c2.json"),
    ("check_cert2.py", "L17c3.json"),
)


def run(script, cert):
    """Run one checker in-process; return (exit code, captured stdout)."""
    sys.argv = [script, os.path.join(HERE, cert)]
    buf = io.StringIO()
    code = 0
    with contextlib.redirect_stdout(buf):
        try:
            runpy.run_path(os.path.join(HERE, script), run_name="__main__")
        except SystemExit as e:
            code = e.code
    return code, buf.getvalue()


ok = True
grid = None
for script, cert in CASES:
    code, out = run(script, cert)
    passed = code == 0 and "RESULT PASS" in out
    print(("PASS " if passed else "FAIL ") + f"{script} {cert} (exit {code})")
    if not passed:
        ok = False
        print(out)
    m = re.search(r"INFO max certified u/1e14 grid value: (\d+)/10\^14", out)
    if m:
        grid = int(m.group(1))

if grid is None:
    print("certified grid value MISSING")
    ok = False
else:
    print(f"certified grid value {grid}/10^14 = {grid / 10**14:.14f}")
    if grid < TARGET_GRID:
        ok = False

if ok:
    print(
        "VERIFY PASS: Lambda > 2.2296357841 (exact chain of 3 certificates; no floats in decisions)"
    )
else:
    print("VERIFY FAIL")
sys.exit(0 if ok else 1)
