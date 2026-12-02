#!/usr/bin/env python3
"""Verify exact binary m-sequence degree discrepancies exceeding 2^(k/2).

Reference: J. Paakkonen, "An Empirical Square-Root Law for the Degree Discrepancy
of Binary m-Sequences", arXiv:2611.15635v1 (2026-11-11).

Definition (Algorithm 1):
  M = 2^k - 1
  deg(t) = floor(log2(s_t)), where s_0 = 1 and s_{t+1} = (s_t << 1) ^ (poly if bit k set)
  c_j(t, r) = #{0 <= i < r : deg(t + i mod M) = j}
  S(t, r) = sum_{j=0}^{k-1} |M * c_j(t, r) - r * 2^j|
  Delta(r) = (max_t S(t, r) - min_t S(t, r)) / (2 * M)
  d_k = Delta(r) / 2^(k/2)

Checks (Python 3 stdlib only, exact Fraction and integer arithmetic):
  1. Brute-force vs prefix-sum self-check on k in 2..7.
  2. Each positive witness has a primitive polynomial over F_2 of degree k,
     exact Fraction match for Delta(r), and Delta(r)^2 > 2^k (d_k > 1).
  3. Negative controls fail as required: a non-primitive polynomial (0x25a1) and
     a perturbed discrepancy value are both rejected.

usage: python3 verify.py
"""

from fractions import Fraction
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
WITNESSES = HERE / "witnesses.json"


def deg_seq(k: int, poly: int) -> list[int]:
    """Build the degree sequence using the paper's Algorithm 1 LFSR rule."""
    m = (1 << k) - 1
    deg = [0] * m
    s = 1
    for t in range(m):
        deg[t] = s.bit_length() - 1
        s <<= 1
        if (s >> k) & 1:
            s ^= poly
    return deg


def is_primitive(k: int, poly: int) -> bool:
    """Return True iff x has multiplicative order exactly 2^k - 1 in F_2[x]/(poly)."""
    if poly.bit_length() - 1 != k or not (poly & 1):
        return False
    m = (1 << k) - 1
    mask = m

    def mulmod(a: int, b: int) -> int:
        res = 0
        for i in range(k):
            if (b >> i) & 1:
                res ^= a
            a = (a << 1) ^ (poly if (a >> (k - 1)) & 1 else 0)
            a &= mask
        return res

    def powmod(a: int, e: int) -> int:
        res = 1
        while e:
            if e & 1:
                res = mulmod(res, a)
            a = mulmod(a, a)
            e >>= 1
        return res

    if powmod(2, m) != 1:
        return False

    rem = m
    primes: list[int] = []
    d = 2
    while d * d <= rem:
        if rem % d == 0:
            primes.append(d)
            while rem % d == 0:
                rem //= d
        d += 1
    if rem > 1:
        primes.append(rem)
    return all(powmod(2, m // q) != 1 for q in primes)


def delta_prefix(k: int, poly: int, r: int) -> Fraction:
    """Exact Delta(r) via per-degree prefix sums as a Fraction."""
    m = (1 << k) - 1
    if r < 1 or r >= m:
        return Fraction(0)
    deg = deg_seq(k, poly)
    s_vals = [0] * m
    for j in range(k):
        pref = [0] * (m + 1)
        c = 0
        for t in range(m):
            if deg[t] == j:
                c += 1
            pref[t + 1] = c
        tot = pref[m]
        w = r << j
        for t in range(m):
            e = t + r
            cj = pref[e] - pref[t] if e <= m else tot - pref[t] + pref[e - m]
            diff = m * cj - w
            s_vals[t] += -diff if diff < 0 else diff
    return Fraction(max(s_vals) - min(s_vals), 2 * m)


def delta_bruteforce(k: int, poly: int, r: int) -> Fraction:
    """Naive O(M * r) reference implementation for small k self-checks."""
    m = (1 << k) - 1
    deg = deg_seq(k, poly)
    vals: list[int] = []
    for t in range(m):
        cnt = [0] * k
        for i in range(r):
            cnt[deg[(t + i) % m]] += 1
        vals.append(sum(abs(m * cnt[j] - r * (1 << j)) for j in range(k)))
    return Fraction(max(vals) - min(vals), 2 * m)


def run_selfcheck() -> bool:
    cases = [
        (2, 0b111),
        (3, 0b1011),
        (3, 0b1101),
        (4, 0b10011),
        (5, 0b100101),
        (6, 0b1000011),
        (7, 0b10000011),
    ]
    for k, poly in cases:
        if not is_primitive(k, poly):
            print(f"FAIL selfcheck: {poly} not primitive for k={k}")
            return False
        m = (1 << k) - 1
        for r in sorted({1, 2, 3, m // 3, m // 2, m - 1}):
            a = delta_prefix(k, poly, r)
            b = delta_bruteforce(k, poly, r)
            if a != b:
                print(f"FAIL selfcheck: k={k} poly={poly} r={r} prefix={a} != brute={b}")
                return False
    print("selfcheck: PASS (7 small primitive polynomials, prefix == brute force)")
    return True


def main() -> int:
    data = json.loads(WITNESSES.read_text(encoding="utf-8"))

    if not run_selfcheck():
        return 1

    positives = data["positive"]
    for item in positives:
        k = int(item["k"])
        poly = int(item["poly"], 0)
        r = int(item["r"])
        expected = Fraction(int(item["exact_num"]), int(item["exact_den"]))

        if not is_primitive(k, poly):
            print(f"FAIL {item['id']}: poly {item['poly']} is not primitive for k={k}")
            return 1

        val = delta_prefix(k, poly, r)
        if val != expected:
            print(f"FAIL {item['id']}: exact Delta({r}) = {val} != {expected}")
            return 1

        # Exact proof that Delta(r) > 2^(k/2), free of floating-point rounding.
        threshold_sq = Fraction(1 << k, 1)
        if not (val * val > threshold_sq):
            print(f"FAIL {item['id']}: {val}^2 <= 2^{k}")
            return 1

        d_k = float(val) / (2.0 ** (k / 2.0))
        print(
            f"PASS {item['id']}: k={k} poly={item['poly']} ({poly}) r={r} "
            f"Delta={val} ({float(val):.9f}) > 2^({k}/2) ({math.sqrt(1 << k):.6f}), "
            f"d_{k}={d_k:.6f}"
        )

    controls = data["negative_controls"]
    for idx, ctrl in enumerate(controls, 1):
        kind = ctrl["kind"]
        k = int(ctrl["k"])
        poly = int(ctrl["poly"], 0)
        r = int(ctrl["r"])
        if kind == "non_primitive":
            if is_primitive(k, poly):
                print(f"FAIL negative_control[{idx}]: non-primitive {ctrl['poly']} accepted")
                return 1
            print(f"PASS negative_control[{idx}] (non_primitive {ctrl['poly']} rejected)")
        elif kind == "wrong_value":
            claimed = Fraction(int(ctrl["claim_num"]), int(ctrl["claim_den"]))
            val = delta_prefix(k, poly, r)
            if val == claimed:
                print(f"FAIL negative_control[{idx}]: wrong claim {claimed} accepted")
                return 1
            print(f"PASS negative_control[{idx}] (wrong claim {claimed} != {val} rejected)")
        else:
            print(f"FAIL negative_control[{idx}]: unknown kind {kind!r}")
            return 1

    print(
        f"VERIFY PASS: {len(positives)} witnesses exceed 2^(k/2), "
        f"{len(controls)} negative controls rejected"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
