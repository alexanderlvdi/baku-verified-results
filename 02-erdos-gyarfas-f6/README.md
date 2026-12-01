# 02 — Erdős–Gyárfás f(6) <= 8,692

## Result

There is a simple 3-regular (cubic) graph on **N = 8,692** vertices with **no cycle of length 4, 8, 16, 32, or 64**. In the notation of Garcia ([arXiv:2609.04686](https://arxiv.org/abs/2609.04686)):

```
f(6) <= 8692
```

where `f(k)` is the smallest order of a cubic graph with no cycle of length `2^m` for all `m <= k`.

This is an upper bound on `f(6)` and **not** a counterexample to the Erdős–Gyárfás conjecture; cycles of length 128 and longer are not excluded.

## Prior Bounds & Citations

- **Garcia, arXiv:2609.04686, Theorem 5.1:** `f(6) <= 32,640` (gadget construction). `8,692` is **3.76× smaller**.
- **Henry, Zenodo `10.5281/zenodo.23886385`:** `f(6) <= 10,522` (not reconstructed in that note). `8,692` is also smaller than this bound.

## Verification

The graph (`8,692` vertices, `13,038` edges) is partitioned into `620` 3-port blocks (`544` blocks of 15 vertices and `76` blocks of 7 vertices). Because each block connects to the rest of the graph through exactly 3 distinct port vertices, any cycle either stays within a single block or projects onto a cycle of the quotient graph with total length `l + sum(s_i)`, where `s_i` is an allowed simple path length across block `i` (the window lemma).

`verify.py` uses Python 3 stdlib only to:
1. Verify both data files against their pinned SHA-256 hashes.
2. Check that the graph is simple and 3-regular.
3. Verify each block has 3 ports and contains no internal cycle of length `{4, 8, 16, 32, 64}`.
4. Enumerate all quotient cycles short enough to sum to `<= 64` and confirm none can form `{4, 8, 16, 32, 64}`.

## Files

| File | SHA-256 |
|---|---|
| `cand_8692.edges` | `3fa71d9189d4d5a59b653ba02e5ed8d792c38af99240423211d9980255e379b5` |
| `cand_8692.blocks` | `16e68af795f666d70f6c7ec6d379cb841322c0b6adb0600f6edd70d81e9241df` |
| `verify.py` | — |

## Usage

```bash
cd 02-erdos-gyarfas-f6
python3 verify.py
```

Expected tail: `N=8692 blocks=620 smin=2 quotient cycles checked (len<=21)=100037` followed by `VERDICT: PASS`. Runtime is ~20–25 seconds.

## Notes

- Lengths 32 and 64 are verified via the window lemma (`100,037` quotient cycles), since naive DFS to depth 64 is infeasible at this size.
- Non-power-of-two cycles (such as triangles and lengths 5, 6, 7, 9..15) occur inside the blocks and do not affect the `2^m` claim.
- `f(6)` is bounded from above, not determined exactly.
