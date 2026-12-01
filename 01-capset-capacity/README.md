# 01 — Cap-set capacity: Λ > 2.2296357841

## Result

The cap-set capacity constant `Λ = lim_{d -> inf} r_3(d)^(1/d)` satisfies:

```
Λ > 2.2296357841
```

Specifically, the third certificate proves `Λ` exceeds the exact grid value `222963578411157 / 10^14 = 2.22963578411157`.

## Prior Bound & Status

- **Prior bound:** Lu, [arXiv:2611.30110v1](https://arxiv.org/abs/2611.30110v1) (23 Nov 2026), `Λ > 2.229206468135675727981404` (`+4.2932e-7` absolute improvement).
- **External status:** Merged into Terence Tao's optimization-constants table (`teorth/optimizationproblems` PR #406, 2026-11-29). The entry carries an asterisk (`*`) pending independent external replay; this folder provides the standalone Python standard-library certificate chain and checkers to reproduce it.
- **Construction:** Lu's synchronizer framework with a 372-row synchronizer family (vs. 352 in Lu), re-optimized integer head thresholds, walk length `L = 17`, and embedding step `te = 8` (`DD = 17 * 72 - 8 = 1216`).

## Verification

`verify.py` executes a 3-link exact certificate chain (`L17c1.json` -> `L17c2.json` -> `L17c3.json`) where each link's seed is pinned by `sha256` to the previous link's output (and link 1 starts at Lu's bound). All checks use integer and `Fraction` arithmetic only.

| Link | Certificate | Checker | Seed | Certified Target |
|---|---|---|---|---|
| 1 | `L17c1.json` | `check_cert.py` | Lu's bound | `2.2296351755` |
| 2 | `L17c2.json` | `check_cert2.py` | `L17c1.json` | `2.2296357832` |
| 3 | `L17c3.json` | `check_cert2.py` | `L17c2.json` | `2.2296357841` |

The checkers recompute Lu's §§3.1–3.2, 4.2, 5.3, and Appendix A.1–A.4 conditions: threshold inequalities (3.2), (A.1) witness inequalities, integer spectral bounds on `P0/P1/P2`, node rates from Lu's Appendix C tables, and `Λ >= f * (J/S)^(1/DD) > target`.

## Files

| File | SHA-256 | Role |
|---|---|---|
| `L17c1.json` | `80280b47…93dba3` | Link 1 certificate |
| `L17c2.json` | `3b590703…5e1625` | Link 2 certificate |
| `L17c3.json` | `5d1fbc0f…f00c66b` | Link 3 certificate (`Λ > 2.2296357841`) |
| `check_cert.py` | — | Base-link exact checker |
| `check_cert2.py` | — | Chained-link exact checker |
| `rates.py` | — | Exact Appendix C node-rate calculator |
| `appendix_c_data/` | — | Lu Appendix C source tables (`matching.tsv`, `reader_rows.tsv`) |
| `verify.py` | — | Standalone runner |

## Usage

```bash
cd 01-capset-capacity
python3 verify.py
```

Expected output ends with `VERIFY PASS: Lambda > 2.2296357841 (exact chain of 3 certificates; no floats in decisions)`. Runtime is ~4.5–5 minutes using only the Python 3 standard library.

## Notes

- Lu's underlying theorems (Thm 1.1, Thm 5.2, Prop 5.2 / App. A) are taken as published; the scripts verify the numerical certificate chain inside that framework.
- This is a lower bound only; the best known upper bound (`2.7551`, Ellenberg–Gijswijt) is unchanged.
- Link 1 is seeded at Lu's published bound, so the chain depends on that baseline remaining valid.
