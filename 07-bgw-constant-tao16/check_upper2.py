# search-kind: check
# why: frozen exact-rational checker of the delta-box cover certificate for the UPPER bound of Tao row 16a
"""check_upper.py -- FROZEN gate checker (G1 upper end), exact rational + directed-rounding arithmetic.

Claim checked: L := max_{delta>=1} {4 pi Theta(delta) - ln d - ln(1+ln d)} <= T  (T from the cover json).
Certificate (BDZ2013 dual; derivation in attempts/01-upper.md):
  for any mu>0 and delta: 4 pi Theta(delta) <= S1(mu)(1+mu delta)/pi, S1(mu)=sum_{k!=0} 1/(n(1+mu n)), n=|k|^2.
  B_mu(d) = S1(1+mu d)/pi - ln d - ln(1+ln d) is convex in d, so on a box [d1,d2] sup is at an endpoint.
  Boxes cover [1,D0]; delta>=D0 is covered by the asymptotic branch g(D0) (decreasing for delta>=2.2e5).
Rigor: S1 = exact partial sum over n<=R0^2 (floor fixed point + 1 unit slack per term, upper)
  + tail <= (Z2 - P2_lo(R0))/mu  [since 1/(n(1+mu n)) <= 1/(mu n^2)], Z2 = sum' r2/n^2 = (2 pi^2/3) G,
  G = pi/8 ln(2+sqrt3) + 3/8 sum_{j>=0} 1/((2j+1)^2 C(2j,j))  (identity; mpmath-confirmed to 1e-41 in attempts/02).
pi, ln by checker_lower's integer fixed-point brackets. Usage: check_upper.py cover.json [R0=1000]. Exit 0 PASS, 1 FAIL.
"""
import json, math, sys, os
from fractions import Fraction
from math import comb, isqrt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import checker_lower as CL
D = CL.D
HIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lat2_4000.txt')

def F(u): return Fraction(u, D)
pi_lo, pi_hi = (F(x) for x in CL.pi_units())
def lnb(x):  # x Fraction >0 -> (lo,hi)
    return CL.ln_frac(x)
S3 = 10 ** 80
sqrt3_lo = Fraction(isqrt(3 * S3 * S3), S3); sqrt3_hi = sqrt3_lo + Fraction(1, S3)
sqrt2_lo = Fraction(isqrt(2 * S3 * S3), S3); sqrt2_hi = sqrt2_lo + Fraction(1, S3)

def load_hist(R0):
    M = R0 * R0
    ms, rs = [], []
    last = 0
    with open(HIST) as f:
        for line in f:
            m, r = line.split(); m = int(m); r = int(r)
            if m > M: break
            assert m > last; last = m
            ms.append(m); rs.append(r)
    assert sum(rs) == CL._disk_count(R0), 'lattice point count check failed'
    return ms, rs

def main():
    cov = json.load(open(sys.argv[1])); R0 = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
    T = Fraction(cov['T']); DEN = cov['den']
    ms, rs = load_hist(R0); n = len(ms)
    # P2 lower, G upper -> Z2 upper
    P2_lo = F(sum((r * D) // (m * m) for m, r in zip(ms, rs)))
    Gs = sum(Fraction(1, (2 * j + 1) ** 2 * comb(2 * j, j)) for j in range(160))
    Gs_hi = Gs + 2 * Fraction(1, (2 * 160 + 1) ** 2 * comb(320, 160))
    G_hi = pi_hi / 8 * lnb(2 + sqrt3_hi)[1] + Fraction(3, 8) * Gs_hi
    Z2_hi = Fraction(2, 3) * pi_hi * pi_hi * G_hi
    tail_num = Z2_hi - P2_lo
    print('Z2_hi=%.15f P2_lo(R0=%d)=%.15f tail_num=%.4e' % (float(Z2_hi), R0, float(P2_lo), float(tail_num)))
    boxes = cov['boxes']; worst = Fraction(0)
    assert boxes[0]['d1_j'] == DEN, 'first box must start at delta=1'
    for i, b in enumerate(boxes):
        if i: assert b['d1_j'] == boxes[i - 1]['d2_j'], 'gap between boxes %d' % i
        assert b['d2_j'] > b['d1_j']
        p, q = b['mu_p'], b['mu_q']; assert p > 0 and q > 0
        # term = r/(m(1+mu m)) = r q/(m (q+p m)); computed with q (not q^2):
        s = sum((r * q * D) // (m * (q + p * m)) for m, r in zip(ms, rs))
        mu = Fraction(p, q)
        tail_c = tail_num * Fraction(q, p)
        # VARIANT: Abel-summation tail (rigorous). N'(t) <= pi t + a sqrt t + c, a=pi sqrt2, c=pi/2
        # (unit squares centred on lattice points in disk radius sqrt t lie in disk radius sqrt t+sqrt2/2).
        # sum_{n>M} r f(n) = -N'(M) f(M) + int_M^inf N'(t)(-f'(t)) dt, f=1/(t(1+mu t)); int_M^inf f = ln(1+1/(mu M));
        # int a sqrt t (-f') = a sqrt M f(M) + a int f/(2 sqrt t) <= a sqrt M f(M) + a/sqrt M.
        Mm = R0 * R0; fM = Fraction(1, Mm) / (1 + mu * Mm)
        a_hi = pi_hi * sqrt2_hi; c_hi = pi_hi / 2
        NM = sum(rs)
        tail_a = fM * (pi_hi * Mm - NM + a_hi * R0 + c_hi) + pi_hi * lnb(1 + 1 / (mu * Mm))[1] + a_hi / R0
        tail_b = min(tail_c, tail_a)
        print('  box %d tail crude %.4e abel %.4e' % (i, float(tail_c), float(tail_a)), flush=True) if i >= 40 else None
        S1_hi = F(s + n) + tail_b
        for dj in (b['d1_j'], b['d2_j']):
            d = Fraction(dj, DEN)
            ld_lo = lnb(d)[0]
            lld_lo = lnb(1 + ld_lo)[0]
            B = S1_hi * (1 + mu * d) / pi_lo - ld_lo - lld_lo
            worst = max(worst, B)
            if B > T:
                print('FAIL box %d end %.9f B=%.13f > T' % (i, float(d), float(B))); print('VERDICT: FAIL'); return 1
        if i % 10 == 0: print('box', i, 'ok worst so far %.13f' % float(worst), flush=True)
    D0 = Fraction(boxes[-1]['d2_j'], DEN); assert D0 == Fraction(cov['D0_j'], DEN)
    # asymptotic branch
    R0g = 100
    sel = [(m, r) for m, r in zip(ms, rs) if m <= R0g * R0g]
    H_hi = F(sum((r * D) // m for m, r in sel) + len(sel))
    T0g = 100 - sqrt2_hi                          # lower bound of R0g - sqrt2
    K = H_hi / pi_lo - 2 * lnb(T0g)[0] + sqrt2_hi / T0g
    LD_lo = lnb(D0)[0]; LD_hi = lnb(D0)[1]
    lnLD_hi = lnb(LD_hi)[1]
    g = 1 + K + (K + lnLD_hi) / LD_lo + 2 * T0g * T0g / (D0 * LD_lo)
    print('K=%.12f g(D0)=%.12f D0=%.4g' % (float(K), float(g), float(D0)))
    worst = max(worst, g)
    print('boxes=%d  certified UPPER bound U_v = %.13f  (T = %s)' % (len(boxes), float(worst), cov['T']))
    ok = worst <= T
    print('U_v exact rational max: %d/%d' % (worst.numerator, worst.denominator) if False else 'U_v 20dp: %.20f' % float(worst))
    print('VERDICT: PASS' if ok else 'VERDICT: FAIL')
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
