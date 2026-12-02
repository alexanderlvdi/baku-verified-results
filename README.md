# Verified Math & Quantum Compilation Results

Eight self-contained folders of explicit constructions, counterexamples, and certificates with standalone exact verifiers. Every verifier runs locally with Python 3 (standard library only) plus `gcc` for folders `06` and `07`.

## Results

| # | Problem | Prior Published Bound | Result | Status | Folder |
|---|---|---|---|---|---|
| 1 | Cap-set capacity (`Λ`) | `2.2292064681` (Lu, arXiv:2611.30110v1) | `Λ > 2.2296357841` | Merged on Tao's table (`teorth/optimizationproblems` PR #406, `*`) | `01-capset-capacity/` |
| 2 | Erdős–Gyárfás `f(6)` | `32,640` (Garcia, arXiv:2609.04686 Thm 5.1) | `f(6) <= 8,692` (3.76× smaller) | Standalone certificate | `02-erdos-gyarfas-f6/` |
| 3 | Erdős #11 / Harman–Paquin Conj. 2 (`p ≡ 7 mod 36`, `a <= 5`) | Open conjecture (arXiv:2610.07214) | 27 prime counterexamples in `[10^8, 10^10)`, min `189,954,151` | Standalone certificate | `03-erdos-11-counterexamples/` |
| 4 | Vandaele `GF(2^5)` multiplier T-count | `49` T-gates (arXiv:2603.29894, V branch) | `47` T-gates | Standalone certificate | `04-quantum-gf25-tcount/` |
| 5 | Schur number `S(8)` | `5,372` (arXiv:2610.31362, Cor. 2) | `S(8) >= 5,382` (and `S(6) >= 538`) | Standalone certificate | `05-schur-S8/` |
| 6 | Hales–Jewett `HJ(t,2)` | `2,079,072` / `4,363,244` / `8,525,262` (`t=16,17,18`) | `HJ(16,2) >= 5,652,650`, `HJ(17,2) >= 11,766,218`, `HJ(18,2) >= 23,646,674` | Merged upstream (`ysmouhib/hj-vdw-reproducibility`, `bd4fcce6`) | `06-hales-jewett/` |
| 7 | BGW remainder constant `C_16` (Tao row 16a) | `[2.1562247706, 2.1562256466]` (2026-11-28 snapshot) | `2.1562254808 <= C_16 <= 2.1562255970` (7.54× narrower) | Superseded by newer 18-digit bounds | `07-bgw-constant-tao16/` |
| 8 | Binary m-sequence degree discrepancy (`d_k`) | `d_k <= 1` on tested `k` (Pääkkönen, arXiv:2611.15635v1) | `d_13 = 1.008359` (`747562/8191`), `d_15 = 1.072272` (`6360139/32767`) | Refutes finite-`k` `d_k <= 1` envelope | `08-mseq-degree-discrepancy/` |

## Usage

Run all eight verifiers from the repository root:

```bash
bash verify_all.sh
```

Prerequisites: Python 3.8+ (no `pip` packages) and `gcc` (for folders `06` and `07`). Total runtime is about 6 minutes, dominated by `01-capset-capacity` (~5 min) and `07-bgw-constant-tao16` (~40 s).

To verify a single result or check file integrity:

```bash
cd 02-erdos-gyarfas-f6 && python3 verify.py
sha256sum -c SHA256.txt
```

## Verification Notes

- All verifiers use relative paths, integer or `Fraction` exact arithmetic (or tracked-slack fixed-point arithmetic in `07`), and require no network access.
- Folders `04`, `05`, `06`, `07`, and `08` include negative controls (corrupted witnesses that must be rejected).
- The scripts verify each explicit mathematical object against its checker specification; where a bound relies on a published theorem (such as Lu's cap-set framework, the window lemma, or Mouhib's Prop. 3), that theorem is cited from the literature.

## Folder Index

| Folder | Claim | Approx. Runtime |
|---|---|---|
| `01-capset-capacity/` | `Λ > 2.2296357841` via 3-link exact certificate chain | ~5 min |
| `02-erdos-gyarfas-f6/` | Cubic graph on 8,692 vertices with no 4/8/16/32/64-cycle | ~20 s |
| `03-erdos-11-counterexamples/` | 27 primes refuting bounded-exponent Conjecture 2 (`a <= 5`) | < 0.1 s |
| `04-quantum-gf25-tcount/` | 47-T phase-polynomial matrix matching Vandaele `GF(2^5)` tensor | < 1 s |
| `05-schur-S8/` | 8-colouring of `[1, 5382]` with no monochromatic `x + y = z` | < 0.1 s |
| `06-hales-jewett/` | Three Rabung coset certificates for `HJ(16,2)`, `HJ(17,2)`, `HJ(18,2)` | ~4 s |
| `07-bgw-constant-tao16/` | Certified bracket for `C_16` (lower sums + 55-box dual cover) | ~40 s |
| `08-mseq-degree-discrepancy/` | Exact `k=13, 15` binary m-sequence witnesses with `Delta(r) > 2^(k/2)` | ~1 s |
