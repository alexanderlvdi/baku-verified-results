# 04 — 47 T-Gates for the Vandaele GF(2^5) Multiplier (V Branch)

## Result

The 47×15 binary matrix in `claim_m5_r47.txt` defines a Clifford+T phase-polynomial matrix with **effective T-count 47** whose cubic coefficient tensor matches `init5.txt`, the Vandaele `GF(2^5)` multiplier decomposition (98 rows).

By Eq. (5) of [arXiv:2603.29894](https://arxiv.org/abs/2603.29894), two matrices implement the same Clifford+T operator (up to Clifford gates) when their `F_2` cubic tensors match:

```
S_abc(P) = sum_j P_aj P_bj P_cj   (mod 2)
```

over all ordered triples `(a, b, c) in [0, 15)^3`.

## Prior Record & Citations

- **Prior bound:** **49 T-gates**, V branch, `GF(2^5)` row of Table I in [arXiv:2603.29894](https://arxiv.org/abs/2603.29894) (`VarTODD + GigaEvo`, entry `49† ↓ 26`).
- **Benchmark source:** `github.com/DanilkaFish/VarTodd` (which also lists `71` in `gf_comparison.csv`, while `arXiv:2602.15285` reports `59` on a different tensor).

## Verification

`verify.py` (Python 3 stdlib only) checks:
1. `init5.txt` (98×15) produces the baseline tensor with 240 nonzero entries and SHA-256 `8be5a275e8c1eea30daa285ec0d0d6adba1c91baa3eb3e9ca44e0f49d6e293ba`.
2. `claim_m5_r47.txt` has 47 distinct nonzero rows, giving T-count 47.
3. Its cubic tensor matches `init5.txt` under two separate exact implementations (string-triple arithmetic and integer bitmask parity).
4. Three negative controls are rejected: `ctrl_bitflip.txt` (1 flipped bit), `ctrl_drop.txt` (1 dropped row), and `ctrl_dup.txt` (duplicate row).

## Files

| File | SHA-256 | Role |
|---|---|---|
| `claim_m5_r47.txt` | `b165a8e46b4d8ee40b25cc8cbc5bbc9cd22a42c22d44067d1adcdfe112c16485` | 47-T matrix (47 × 15) |
| `init5.txt` | `ad7a17280e5588c9bf503bb5d02d62a6979e0b8150a12139f0bc9bd4c780a3b6` | Vandaele `GF(2^5)` initial matrix (98 × 15) |
| `ctrl_bitflip.txt` | — | Negative control: 1 flipped bit |
| `ctrl_drop.txt` | — | Negative control: 1 dropped row |
| `ctrl_dup.txt` | — | Negative control: duplicate row |
| `verify.py` | — | Standalone tensor checker |

## Usage

```bash
cd 04-quantum-gf25-tcount
python3 verify.py
```

Expected tail: `VERIFY PASS: 47 T gates for the Vandaele GF(2^5) multiplier (V branch; prior 49, arXiv:2603.29894)`. Runtime is ~0.2 seconds.

## Notes

- Scoped specifically to the Vandaele V-branch benchmark tensor (`init5.txt`); K-branch and `c2t`/`AT-Q` tensors are distinct benchmarks.
- Proves an upper bound of 47 T-gates, not optimality (only the trivial rank bound `15 <= 47` applies here).
