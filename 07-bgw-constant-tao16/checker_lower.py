"""checker_lower.py — FROZEN gate checker (G1 lower end), written from the definitions.

Object checked
--------------
BDZ2013 (Proc. Roy. Soc. Edinb. 143A, 445-482) Theorem 3.7 defines
    L := max_{delta >= 1} { 4*pi*Theta(delta) - (log delta + log(1+log delta)) },
    Theta(delta) = sup{ |u(0)|^2 : ||grad u||^2 = 1, ||Delta u||^2 = delta }.
Certificate: a trial function u(x) = sum_{0<|k|<=R} c_k e^{i k.x} with
    c_k = 1/(m (1 + mu m)),  m = |k|^2,  mu = p/q rational.
For any zero-mean trig polynomial, |u(0)|^2 / ||grad u||^2 <= Theta(delta(u)) with
delta(u) = S2/S1 and S0 = sum c_k, S1 = sum |k|^2 c_k^2, S2 = sum |k|^4 c_k^2, so
    4 pi Theta(delta) >= S0^2/(pi S1)   and  L >= S0^2/(pi S1) - ln d - ln(1+ln d).
Hence: L >= V where V is that expression.  The checker decides
    V > lclaim   (VERDICT: PASS)  or  V <= lclaim (VERDICT: FAIL).

Arithmetic
----------
* r2(m) = #{(x,y) in Z^2 : x^2+y^2 = m} is computed here from scratch by an exact
  integer loop over 0<=a<=R, 0<=b<=isqrt(R^2-a^2) (math.isqrt, no floats), with the
  8-fold symmetry weights.  m <= R^2 = 1.6e7 at R=4000; the loop is 1.25e7 steps.
* All three sums are exact rationals: mu = p/q makes every term r2(m)*q^s/(...) rational.
  They are accumulated in fixed point 10^-PREC with directed rounding (floor per term)
  and a tracked slack of one unit per term, so we get rigorous [lo,hi] brackets.
* pi is bracketed by Machin's formula with alternating-series remainder bounds;
  ln by the atanh series with a geometric remainder bound.  Both in pure integer
  fixed point with a stated slack: no float ever touches a comparison.
* The final comparison is between exact Fractions.

Usage:  python checker_lower.py CERT.json
CERT.json = {"p":1211? no: "mu_p":1221,"mu_q":10000,"R":4000,"claim":"2.1562247706"}
Exit code 0 = PASS, 1 = FAIL, 2 = malformed input.
"""
import json
import math
import sys
from fractions import Fraction

PREC = 70            # working digits
D = 10 ** PREC       # fixed-point scale


# ---------- rigorous transcendental brackets (integer fixed point, units 10^-PREC)
def _atan_inv_units(n, prec=PREC):
    """[lo,hi] of atan(1/n), units 10^-prec, alternating-series remainder bound."""
    S = 10 ** prec
    lo = hi = 0
    pw, j = n, 0
    while True:
        t = S // ((2 * j + 1) * pw)          # floor of the term magnitude
        if t == 0:
            # first omitted magnitude < 1 unit, series alternates with decreasing
            # terms: |tail| < 1 unit.  Each floor contributes < 1 unit of slack.
            return lo - j - 2, hi + j + 2
        if j % 2 == 0:                        # +T  with T in [t, t+1)
            lo += t
            hi += t + 1
        else:                                 # -T  with T in [t, t+1)
            lo += -t - 1
            hi += -t
        pw *= n * n
        j += 1


def pi_units(prec=PREC):
    """[lo,hi] of pi: Machin, pi = 16 atan(1/5) - 4 atan(1/239)."""
    l5, h5 = _atan_inv_units(5, prec)
    l239, h239 = _atan_inv_units(239, prec)
    return 16 * l5 - 4 * h239, 16 * h5 - 4 * l239


def _atanh_units(tn, td, prec=PREC):
    """[lo,hi] of 2*atanh(tn/td) = ln((1+t)/(1-t)) for 0<=tn<td, units 10^-prec."""
    S = 10 ** prec
    num, den = tn, td            # t^(2j+1) as num/den
    acc = 0
    j = 0
    while True:
        t = (num * S) // (den * (2 * j + 1))
        if t == 0:
            break
        acc += t
        num *= tn * tn
        den *= td * td
        j += 1
    tail = Fraction(num, den) / ((2 * j + 1) * (1 - Fraction(tn, td) ** 2))
    tb = -((-tail.numerator * S) // tail.denominator)      # ceil
    return 2 * acc, 2 * (acc + j + tb)                     # j units of floor slack


def ln_units(a, b, prec=PREC):
    """[lo,hi] of ln(a/b) for integers a,b>0, units 10^-prec.

    2026-11-24 lead fix: the first version took t=(a-b)/(a+b) directly, which needs
    O(1/|ln t|) terms.  For a/b ~ 1e9 that is ~4e7 bignum terms -- the selftest's own
    case ln(10^9/7) hung for the full 600 s timeout.  Reduce a/b = 2^k * s with
    s in [1,2) first, so t=(s-1)/(s+1) <= 1/3 and ~70 terms suffice at 1e-70.
    """
    if a == b:
        return 0, 0
    if a < b:
        l, h = ln_units(b, a, prec)
        return -h, -l
    k, B = 0, b
    while a >= 2 * B:            # a/B in [1,2)
        B *= 2
        k += 1
    lo, hi = _atanh_units(a - B, a + B, prec)      # ln(a/B), t <= 1/3
    if k:                                           # + k*ln 2 = k * 2*atanh(1/3)
        l2, h2 = _atanh_units(1, 3, prec)
        lo += k * l2
        hi += k * h2
    return lo, hi


def ln_frac(x):
    """[lo,hi] Fractions bracketing ln(x), x a positive Fraction."""
    u = ln_units(x.numerator, x.denominator)
    return Fraction(u[0], D), Fraction(u[1], D)


# ---------- the trial-function sums, exact rationals with rigorous brackets
def lattice_sums(R):
    """[(m, r2(m))] for 0 < |k| <= R, exact integer counts.

    2026-11-24 lead fix: the first version enumerated the whole quarter disk
    (0<=b<=isqrt(M-a*a)) and gave every off-axis point weight 8.  But the quarter
    disk holds BOTH (a,b) and (b,a) of a generic orbit, so generic orbits were
    counted twice and the count assertion fired for every R (found at R=64).
    Enumerate the triangle 0<=b<=a instead: one representative per orbit.
      a>b>0  -> orbit 8 ; a==b>0 -> orbit 4 ; b==0 -> orbit 4.
    """
    M = R * R
    h = {}
    for a in range(0, R + 1):
        bmax = min(a, math.isqrt(M - a * a))
        for b in range(0, bmax + 1):
            m = a * a + b * b
            if m == 0:
                continue
            w = 8 if (a > 0 and b > 0 and a != b) else 4
            h[m] = h.get(m, 0) + w
    # independent count of the closed disk, from the four-quadrant decomposition:
    # #{(x,y): x^2+y^2<=R^2} = 2*sum_{x=1..R}(2*isqrt(M-x^2)+1) + (2R+1)
    expect = 2 * sum(2 * math.isqrt(M - x * x) + 1 for x in range(1, R + 1)) + 2 * R
    assert sum(h.values()) == expect, "lattice-point count check failed"
    return sorted(h.items())


def _disk_count(R):
    """#{0 < |k| <= R}: 2*sum_{x=1..R}(2*isqrt(R^2-x^2)+1) + 2R.  (same formula as
    the assertion in lattice_sums; origin excluded)"""
    M = R * R
    return 2 * sum(2 * math.isqrt(M - x * x) + 1 for x in range(1, R + 1)) + 2 * R


def sums_bracket(R, p, q, hist_path=None):
    """[lo,hi] of (S0,S1,S2) in units 10^-PREC, with per-term floor rounding.
    c_k = 1/(m(1+mu m)) = q/(m(q+p m));  S0=sum c, S1=sum m c^2, S2=sum m^2 c^2.

    Streaming addition: hist_path streams a precomputed "m r2(m)"
    histogram (lattice2.c output) instead of enumerating the disk in Python, so
    R=8000/16000 do not need the 1.2e7/4.5e8-entry dict.  The stream is exact
    integer data; it is validated by (i) the same point-count formula as
    lattice_sums, (ii) strictly ascending m, (iii) m <= R^2, and (iv) an exact
    equality test against lattice_sums at R=400 (check_lattice2.py) and at R=64
    in selftest_checker.py.  Default None keeps the old code path bit-for-bit.
    """
    if hist_path is None:
        hist = lattice_sums(R)
    else:
        hist = []
        total = 0
        last = 0
        with open(hist_path) as f:
            for line in f:
                m, r2 = line.split()
                m = int(m)
                if m <= last:
                    raise ValueError(f"histogram not strictly ascending at m={m}")
                if m > R * R:
                    raise ValueError(f"histogram has m={m} > R^2={R * R}")
                last = m
                total += int(r2)
                hist.append((m, int(r2)))
        expect = _disk_count(R)
        if total != expect:
            raise ValueError(f"histogram point count {total} != disk count {expect}")
    n = 0
    s0 = s1 = s2 = 0
    for m, r2 in hist:
        den0 = m * (q + p * m)                 # S0 term = r2*q/den0
        den1 = m * (q + p * m) ** 2            # S1 term = r2*q^2/den1
        den2 = (q + p * m) ** 2                # S2 term = r2*q^2/den2
        s0 += (r2 * q * D) // den0
        s1 += (r2 * q * q * D) // den1
        s2 += (r2 * q * q * D) // den2
        n += 1
    slack = n                                   # < 1 unit of 10^-PREC per term
    return (Fraction(s0, D), Fraction(s0 + slack, D),
            Fraction(s1, D), Fraction(s1 + slack, D),
            Fraction(s2, D), Fraction(s2 + slack, D))


def lower_value_bracket(R, p, q, hist_path=None):
    s0lo, s0hi, s1lo, s1hi, s2lo, s2hi = sums_bracket(R, p, q, hist_path)
    if s0lo <= 0 or s1lo <= 0 or s2lo <= 0:
        raise ValueError("empty trial function")
    plo, phi = pi_units()
    PI_LO, PI_HI = Fraction(plo, D), Fraction(phi, D)
    # first term: lower bound uses S0_lo^2 / (pi_hi S1_hi)
    t_lo = s0lo * s0lo / (PI_HI * s1hi)
    t_hi = s0hi * s0hi / (PI_LO * s1lo)
    # -ln d - ln(1+ln d) is decreasing in d, so a LOWER bound on V needs d_hi
    d_hi = s2hi / s1lo
    d_lo = s2lo / s1hi
    ld_hi = ln_frac(d_hi)[1]
    ld_lo = ln_frac(d_lo)[0]
    inner_hi = ln_frac(1 + ld_hi)[1]            # ln(1+ln d) upper
    inner_lo = ln_frac(1 + ld_lo)[0]
    return t_lo - ld_hi - inner_hi, t_hi - ld_lo - inner_lo


def main():
    if len(sys.argv) != 2:
        print("usage: checker_lower.py CERT.json"); return 2
    with open(sys.argv[1]) as f:
        cert = json.load(f)
    R, p, q = int(cert["R"]), int(cert["mu_p"]), int(cert["mu_q"])
    claim = Fraction(cert["claim"])             # parsed from the printed decimal, exact
    hist = cert.get("hist")                     # optional precomputed r2 histogram
    if hist is not None:
        import os
        hist = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), hist)
    vlo, vhi = lower_value_bracket(R, p, q, hist)
    ok = vlo > claim
    print(f"R={R} mu={p}/{q} claim={cert['claim']}")
    print(f"V in [{float(vlo):.17f}, {float(vhi):.17f}]   width {float(vhi-vlo):.2e}")
    print(f"V_lo - claim = {float(vlo - claim):+.6e}")
    print("VERDICT: PASS" if ok else "VERDICT: FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
