# 06 — Hales–Jewett Lower Bounds: HJ(16,2), HJ(17,2), HJ(18,2)

## Result

Three explicit generalised Rabung difference-set certificates proving the 2-colour Hales–Jewett lower bounds:

| Cell | Certificate `(r, p, g, S)` | Lower Bound |
|---|---|---|
| `(16,2)` | `witness_16_2.txt` (`p = 5,652,649, g = 11, |S| = 16`) | `HJ(16,2) >= 5,652,650` |
| `(17,2)` | `witness_17_2.txt` (`p = 11,766,217, g = 5, |S| = 17`) | `HJ(17,2) >= 11,766,218` |
| `(18,2)` | `witness_18_2.txt` (`p = 23,646,673, g = 5, |S| = 18`) | `HJ(18,2) >= 23,646,674` |

## Prior Bounds & Upstream Status

By Proposition 3 of Mouhib ([arXiv:2611.22205](https://arxiv.org/abs/2611.22205)), if `p` is prime, `g` is a primitive root mod `p`, and `S ⊂ Z_p` has size `t`, mixed parity, and every translate `y + S` meets at least two cosets of the index-`r` subgroup, then `HJ(t, r) >= p + 1`.

Comparison against the pre-merge `certificates/algebraic.json` table in `ysmouhib/hj-vdw-reproducibility`:

| Cell | Prior Value | New Certificate | Ratio |
|---|---|---|---|
| `(16,2)` | `2,079,072` | `5,652,650` | `2.72×` |
| `(17,2)` | `4,363,244` | `11,766,218` | `2.70×` |
| `(18,2)` | `8,525,262` | `23,646,674` | `2.77×` |

All three certificates (along with 7 additional cells) are **merged upstream** in `ysmouhib/hj-vdw-reproducibility` (commit `bd4fcce6`, *"Add 10 Rabung certificates by Alexander LaVerdi"*).

## Verification

`verify.py` compiles `checker.c` with `gcc -O3` in a temporary directory and checks primality of `p`, primitive root `g`, distinctness and mixed parity of `S`, and the translate condition across every `y in Z_p`, along with one positive and one negative control:

```
witness_16_2.txt   PASS HJ(t=16,r=2)>=5652650         OK  (0.59 s)
witness_17_2.txt   PASS HJ(t=17,r=2)>=11766218        OK  (1.35 s)
witness_18_2.txt   PASS HJ(t=18,r=2)>=23646674        OK  (2.75 s)
control 2 13       FAIL (R) at y=5                    OK
control 3 163      PASS HJ(t=4,r=3)>=164              OK
OVERALL: PASS  (total 4.8 s)
```

Peak memory is ~94 MB for `p = 23,646,673`.

## Files

| File | Contents |
|---|---|
| `witness_16_2.txt` | `r p g S` for `HJ(16,2)` |
| `witness_17_2.txt` | `r p g S` for `HJ(17,2)` |
| `witness_18_2.txt` | `r p g S` for `HJ(18,2)` |
| `checker.c` | Exact C coset-label checker |
| `verify.py` | Standalone compiler and runner |

## Usage

```bash
cd 06-hales-jewett
python3 verify.py
```

## Notes

- Certifies lower bounds `HJ(t, 2) >= p + 1` only; upper bounds are unchanged.
- Self-contained: requires only Python 3 and `gcc`.
