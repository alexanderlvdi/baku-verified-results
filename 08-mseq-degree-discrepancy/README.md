# 08 — Binary m-Sequence Degree Discrepancy Exceeding 2^(k/2)

## Result

Explicit primitive polynomials and window lengths `r` exhibit normalized degree discrepancy `d_k = Delta(r) / 2^(k/2) > 1` for binary m-sequences under the LFSR convention of Pääkkönen ([arXiv:2611.15635v1](https://arxiv.org/abs/2611.15635)):

| Witness | `k` | Primitive Polynomial | `r` | Exact `Delta(r)` | `Delta(r)` | `d_k = Delta(r) / 2^(k/2)` |
|---|---|---|---|---|---|---|
| `k13_exhaustive_max` | `13` | `0x259f` (`9631`) | `4007` | `747562/8191` | `91.266267855` | **`1.008359`** (`> 1`) |
| `k15_peak_0x8423` | `15` | `0x8423` (`33827`) | `10736` | `6360139/32767` | `194.101962340` | **`1.072272`** (`> 1`) |
| `k15_paper_poly_0x8003` | `15` | `0x8003` (`32771`) | `2687` | `6154944/32767` | `187.839716788` | **`1.037678`** (`> 1`) |

- For `k = 13`, `0x259f` (and its reciprocal polynomial `0x3e69 = 15977`) attains the exhaustive maximum over all `630` primitive degree-13 polynomials and all window lengths `r in [1, 2^13 - 2]`.
- At `k = 15`, `0x8003` is the paper's own polynomial (`Table 1`, which evaluated only a 28-point `r` grid and missed `r = 2687`).

## Honest Scope

- This refutes the paper's empirical envelope `d_k <= 1` for computed finite `k` ("the absence of any overshoot on `R_k`").
- It does **not** claim to refute the asymptotic conjecture `lim sup_{k -> infinity} d_k <= 1`, which cannot be decided by finite-`k` witnesses.

## Verification

`verify.py` (Python 3 stdlib only, exact integer and `Fraction` arithmetic) checks:
1. Prefix-sum evaluator matches naive brute force on all 7 small primitive polynomials (`k = 2..7`).
2. Each witness polynomial is primitive over `F_2` (`ord(x) = 2^k - 1`).
3. `Delta(r)` equals the exact fraction in `witnesses.json`, and satisfies the exact integer-rational inequality `Delta(r)^2 > 2^k` (no floating-point rounding).
4. Both negative controls (a non-primitive degree-13 polynomial `0x25a1` and a perturbed numerator `747560/8191`) are rejected.

## Files

| File | Role |
|---|---|
| `witnesses.json` | Exact rational witnesses (`k=13`, `k=15`) and negative controls |
| `verify.py` | Standalone exact stdlib verifier |
| `README.md` | Problem statement, witness table, and scope |

## Usage

```bash
cd 08-mseq-degree-discrepancy
python3 verify.py
```

Runtime is ~1 second.
