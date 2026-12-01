#!/usr/bin/env python3
"""Standalone verification of the 47-T Clifford+T compilation of the
Vandaele GF(2^5) multiplier (V branch).

Claim: claim_m5_r47.txt is a 47-row, 15-column binary phase-polynomial
matrix whose effective T-count is exactly 47 and whose cubic coefficient
tensor equals that of init5.txt, the Vandaele initial decomposition
(98 rows).  Equal tensors mean the same phase polynomial, hence the same
Clifford+T operator up to Clifford gates: a 47-T implementation of the
same GF(2^5) multiplier.  Prior published V-branch value: 49 T gates
(arXiv:2603.29894, Table I, GF(2^5) row).

Tensor definition (Eq. (5) of arXiv:2603.29894):

    S_abc(P) = sum_j P_aj P_bj P_cj  (mod 2)

over all ordered triples (a,b,c) in [0,15)^3, diagonals included.

Two independent implementations are run and must agree:
  * character-string arithmetic (no bit tricks), and
  * per-row integer bitmasks with XOR parity.

Negative controls in this folder must all FAIL the claim audit:
  ctrl_bitflip.txt   one flipped bit      -> tensor mismatch
  ctrl_drop.txt      first row dropped    -> 46 rows, tensor mismatch
  ctrl_dup.txt       first row repeated   -> 49 rows, duplicate row

usage: python3 verify.py   (exit 0 iff every check passes)
"""

import hashlib
import os
import sys

sys.dont_write_bytecode = True  # keep this folder free of __pycache__

HERE = os.path.dirname(os.path.abspath(__file__))
N = 15  # GF(2^5) multiplier: 15 variables
EXPECT_TCOUNT = 47
EXPECT_NONZERO = 240
EXPECT_TENSOR_SHA = "8be5a275e8c1eea30daa285ec0d0d6adba1c91baa3eb3e9ca44e0f49d6e293ba"
EXPECT_INIT_ROWS = 98
EXPECT_CLAIM_ROWS = 47


def load(path):
    rows = []
    for line in open(path):
        s = line.strip()
        if not s:
            continue
        if len(s) != N or any(ch not in "01" for ch in s):
            raise SystemExit("bad row %r in %s" % (s, path))
        rows.append(s)
    return rows


def tensor_chars(rows):
    """S_abc via arithmetic products of characters, reduced mod 2."""
    out = bytearray()
    for a in range(N):
        for b in range(N):
            for c in range(N):
                acc = 0
                for r in rows:
                    acc += (ord(r[a]) - 48) * (ord(r[b]) - 48) * (ord(r[c]) - 48)
                out.append(acc & 1)
    return bytes(out)


def tensor_bits(rows):
    """S_abc via per-row integer bitmasks and XOR parity (independent method)."""
    ints = [int(r[::-1], 2) for r in rows]  # bit i = character i
    out = bytearray()
    for a in range(N):
        for b in range(N):
            mab = (1 << a) | (1 << b)
            for c in range(N):
                m = mab | (1 << c)
                parity = 0
                for r in ints:
                    if r & m == m:
                        parity ^= 1
                out.append(parity)
    return bytes(out)


def tensor_sha(t):
    return hashlib.sha256(t).hexdigest()


def effective_tcount(rows):
    counts = {}
    for r in rows:
        counts[r] = counts.get(r, 0) + 1
    return sum(1 for r, k in counts.items() if k % 2 and r != "0" * N)


def audit(path, expected_rows, t_init):
    """Return (failures, info) for one candidate matrix."""
    rows = load(path)
    fails = []
    if len(rows) != expected_rows:
        fails.append("row count %d != %d" % (len(rows), expected_rows))
    if len(set(rows)) != len(rows):
        fails.append("duplicate rows present")
    if any(r == "0" * N for r in rows):
        fails.append("zero row present")
    eff = effective_tcount(rows)
    if eff != EXPECT_TCOUNT:
        fails.append("effective T-count %d != %d" % (eff, EXPECT_TCOUNT))
    t = tensor_chars(rows)
    if tensor_bits(rows) != t:
        fails.append("bitmask tensor disagrees with character tensor")
    if t != t_init:
        fails.append("tensor differs from init5.txt")
    if sum(t) != EXPECT_NONZERO:
        fails.append("tensor has %d nonzero entries != %d" % (sum(t), EXPECT_NONZERO))
    if tensor_sha(t) != EXPECT_TENSOR_SHA:
        fails.append("tensor sha256 mismatch")
    return fails, {"rows": len(rows), "eff": eff, "tensor": t}


def main():
    init_path = os.path.join(HERE, "init5.txt")
    claim_path = os.path.join(HERE, "claim_m5_r47.txt")

    init_rows = load(init_path)
    if len(init_rows) != EXPECT_INIT_ROWS:
        print(
            "FAIL init5.txt has %d rows, expected %d"
            % (len(init_rows), EXPECT_INIT_ROWS)
        )
        return 1
    t_init = tensor_chars(init_rows)
    if tensor_bits(init_rows) != t_init:
        print("FAIL init5.txt: the two tensor implementations disagree")
        return 1
    if sum(t_init) != EXPECT_NONZERO:
        print(
            "FAIL init5.txt: %d nonzero tensor entries, expected %d"
            % (sum(t_init), EXPECT_NONZERO)
        )
        return 1
    if tensor_sha(t_init) != EXPECT_TENSOR_SHA:
        print(
            "FAIL init5.txt: tensor sha256 %s != %s"
            % (tensor_sha(t_init), EXPECT_TENSOR_SHA)
        )
        return 1

    print("=== 47-T compilation of the Vandaele GF(2^5) multiplier ===")
    print(
        "init5.txt: %d rows x %d cols; tensor nonzero=%d sha256=%s"
        % (len(init_rows), N, sum(t_init), tensor_sha(t_init))
    )

    fails, info = audit(claim_path, EXPECT_CLAIM_ROWS, t_init)
    print(
        "claim_m5_r47.txt: %d rows x %d cols; effective T-count=%d; "
        "tensor nonzero=%d sha256=%s"
        % (
            info["rows"],
            N,
            info["eff"],
            sum(info["tensor"]),
            tensor_sha(info["tensor"]),
        )
    )
    print(
        "claim tensor == init5 tensor: %s (two independent implementations agree)"
        % (info["tensor"] == t_init)
    )
    if fails:
        for f in fails:
            print("  CLAIM FAILURE: " + f)
        print("VERIFY FAIL")
        return 1

    controls = ["ctrl_bitflip.txt", "ctrl_drop.txt", "ctrl_dup.txt"]
    print("negative controls (each must FAIL the claim audit):")
    controls_ok = True
    for name in controls:
        cfails, cinfo = audit(os.path.join(HERE, name), EXPECT_CLAIM_ROWS, t_init)
        if cfails:
            print("  %-16s FAIL as expected: %s" % (name, "; ".join(cfails)))
        else:
            print("  %-16s UNEXPECTED PASS" % name)
            controls_ok = False

    ok = controls_ok
    if ok:
        print(
            "VERIFY PASS: 47 T gates for the Vandaele GF(2^5) multiplier "
            "(V branch; prior 49, arXiv:2603.29894)"
        )
    else:
        print("VERIFY FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
