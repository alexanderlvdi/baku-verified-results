# 05 — Schur Number: S(8) >= 5,382

## Result

`S8_5382_partition.txt` is an explicit 8-colouring of `[1, 5382]` with no monochromatic solution to `x + y = z` (`x = y` allowed), proving:

```
S(8) >= 5382
```

It is constructed by applying the width-10 shifted template of [arXiv:2607.15034](https://arxiv.org/abs/2607.15034) (Table II) to McKenna's 538-word 6-colouring of `[1, 538]` (`schur6-538.word`), which also witnesses `S(6) >= 538`.

## Prior Record & Citations

- **Prior record:** `S(8) >= 5372`, [arXiv:2610.31362](https://arxiv.org/abs/2610.31362), Corollary 2.
- **Template:** [arXiv:2607.15034](https://arxiv.org/abs/2607.15034), Table II (width-10 template):
  ```
  row 1:  B  A  P0 P0 B  A  A  B  P0 P0
  row >1: P-1 B P0 P0 B  A  A  B  P0 P0
  ```
- **Base 6-colouring:** McKenna's 538-word 6-colouring of `[1, 538]` (Zenodo `10.5281/zenodo.24178815`).

## Verification

`verify.py` (Python 3 stdlib only) checks:
1. `S8_5382_partition.txt` has length 5,382 over `{1..8}` and all 8 colour classes are sum-free (`{1:654, 2:425, 3:290, 4:335, 5:315, 6:670, 7:1078, 8:1615}`).
2. `schur6-538.word` has length 538 over `{1..6}` and all 6 colour classes are sum-free.
3. Applying the Table II width-10 template to `schur6-538.word` reproduces `S8_5382_partition.txt` byte-for-byte.
4. Negative control: confirms the monochromatic all-1 colouring fails the sum-free check.

## Files

| File | SHA-256 | Role |
|---|---|---|
| `S8_5382_partition.txt` | `f49994ba6fdca16e98284d06cfaffe4250d30adbeac252f063aebe07086bdc79` | 8-colouring of `[1, 5382]` |
| `schur6-538.word` | `9e149c007b778655afd199685ebcc76260604a44f4c322d8aa9a1d96afb71d20` | Base 6-colouring of `[1, 538]` |
| `verify.py` | — | Standalone checker |

## Usage

```bash
cd 05-schur-S8
python3 verify.py
```

Expected tail: `VERIFY PASS: S(8) >= 5382 (8-colouring of [1,5382]) and S(6) >= 538 (6-colouring of [1,538])`. Runtime is ~0.03 seconds.

## Notes

- The `S(8) >= 5382` bound stands directly on the explicit 5,382-digit partition verified here, independent of any external template proof.
- Uses the published width-10 template with the updated 538-word base (replacing the earlier 537-word base).
