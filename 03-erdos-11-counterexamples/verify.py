#!/usr/bin/env python3
"""Verify 27 prime counterexamples to Conjecture 2 of Harman & Paquin,
arXiv:2610.07214 (bounded exponent a <= 5).

Each line of primes_27_cert.txt is:  p q0 q1 q2 q3 q4 q5
and certifies that for every a in 0..5, q_a is prime and q_a^2 divides p - 2^a.
So p has no "good" exponent a <= 5: every p - 2^a is non-squarefree.

Checks (stdlib only):
  * exactly 27 non-empty lines, 7 integer fields each;
  * p is prime, 10^8 <= p < 10^10, p == 7 (mod 36), all 27 p distinct;
  * smallest p is 189954151;
  * each q_a is prime and q_a^2 | (p - 2^a), with p - 2^a > 0.

Primality: deterministic Miller-Rabin (bases valid for all n < 2^64).

This refutes the bounded-exponent Conjecture 2 (a <= 5) only. It is NOT a
counterexample to Erdos Problem #11, which allows any exponent a.

usage: python3 verify.py
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CERT = os.path.join(HERE, "primes_27_cert.txt")
N = 27
P_MIN, P_MAX = 10**8, 10**10
SMALLEST = 189954151

# Deterministic for n < 2^64 (Sinclair / known 7-base set).
MR_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in MR_BASES:
        x = pow(a % n, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def main():
    rows = [ln.split() for ln in open(CERT) if ln.strip()]
    if len(rows) != N:
        print(f"FAIL line count {len(rows)} != {N}")
        return 1
    fails = 0
    ps = []
    for i, f in enumerate(rows, 1):
        errs = []
        if len(f) != 7:
            print(f"line {i}: FAIL field count {len(f)}")
            fails += 1
            continue
        p = int(f[0])
        qs = [int(x) for x in f[1:]]
        ps.append(p)
        if not (P_MIN <= p < P_MAX):
            errs.append("p out of range")
        if p % 36 != 7:
            errs.append("p % 36 != 7")
        if not is_prime(p):
            errs.append("p not prime")
        for a, q in enumerate(qs):
            n = p - (1 << a)
            if not is_prime(q):
                errs.append(f"q{a} not prime")
            if n <= 0 or n % (q * q):
                errs.append(f"q{a}^2 does not divide p-2^{a}")
        if errs:
            print(f"line {i}: FAIL {errs}")
            fails += 1
    if len(set(ps)) != len(ps):
        print("FAIL duplicate p")
        fails += 1
    if min(ps) != SMALLEST:
        print(f"FAIL min p {min(ps)} != {SMALLEST}")
        fails += 1
    print(
        f"lines={len(rows)} distinct_p={len(set(ps))} min_p={min(ps)} max_p={max(ps)}"
    )
    print(f"all p prime, p==7 mod 36, all q_a prime with q_a^2 | p-2^a for a=0..5")
    ok = fails == 0
    print(
        "VERIFY PASS: 27 counterexamples to arXiv:2610.07214 Conjecture 2"
        if ok
        else "VERIFY FAIL"
    )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
