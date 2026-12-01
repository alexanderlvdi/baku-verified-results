# 07 — BGW Remainder Constant (Tao Row 16a): Certified Bracket

## Result

For the Brezis–Gallouët–Wainger remainder constant on `T^2` (`C_16 = max_{δ>=1} [ 4π Θ(δ) - ln δ - ln(1 + ln δ) ]`, BDZ2013 Thm. 3.8), this folder certifies the 10-decimal-place bracket:

```
2.1562254808  <=  C_16  <=  2.1562255970
```

with exact certified endpoints:
- Lower: `L >= 2.15622548081671228` (`R = 16000`, `μ = 122112 / 1000000`)
- Upper: `L <= 2.15622559699999793992` (55-box dual cover, `R0 = 2000`)
- Width: `1.161833e-7`

## Status & Citations

- **Reference:** Terence Tao's optimization-constants table, row 16a (`teorth.github.io/optimizationproblems/constants/16a.html`), constant from **BDZ2013**, *Proc. Roy. Soc. Edinb.* **143A**, 445–482.
- **Historical comparison:** Against the 2026-11-28 published row (`[2.1562247706*, 2.1562256466*]`, width `8.76e-7`), this pair tightened the lower end by `+7.10e-7`, the upper end by `-4.96e-8` (`-2.30e-8` relative), and reduced the interval width by `7.54×`.
- **Current status:** Superseded on the live 16a page by tighter 18-digit determinations (~`2.156225528154212`), which lie inside this bracket. The files here remain a valid, self-contained certified pair, not the current world-best bound.

## Method & Verification

- **Lower bound:** Evaluates the trial function `c_k = 1 / (m (1 + μ m))` (`m = |k|^2`, `|k| <= 16000`) via `lower_sums.c` using directed `10^-22` fixed-point arithmetic with tracked truncation slack (`4.6e-15`), cross-checked against the exact Python implementation `checker_lower.py` at `R = 400` (agreement to `3.6e-18`).
- **Upper bound:** Regenerates the `R = 4000` `r_2(m)` histogram in a temporary directory via `lattice2.c` (0.4 s) and checks the 55-box BDZ2013 Cauchy–Schwarz dual cover in exact rational arithmetic (`check_upper2.py`) at `T = 2.1562255970` and `R0 = 2000`.
- **Negative controls:** Verifies rejection of an unsupported higher lower-bound claim and of lowering `R0` to `1000` on the upper cover.

Total runtime of `python3 verify.py` is ~38 seconds (peak RSS ~490 MB; avoids storing a 559 MB histogram file).

## Files

| File | Contents |
|---|---|
| `checker_lower.py` | 70-digit exact Python lower-bound checker |
| `check_upper2.py` | Exact-rational 55-box dual cover checker |
| `lower_sums.c` | Fast C fixed-point orbit sum evaluator |
| `lattice2.c` | Exact `r_2(m)` lattice orbit histogram generator |
| `cert_lower_R16000.json` | Lower-bound parameters (`R = 16000`) |
| `cert_lower_neg.json` | Lower negative control |
| `cover3_2.1562256.json` | 55-box upper cover |
| `cover3_2.15622562.json` | Upper negative control cover |
| `verify.py` | Standalone verifier |

## Usage

```bash
cd 07-bgw-constant-tao16
python3 verify.py
```

Requires Python 3 and `gcc`.
