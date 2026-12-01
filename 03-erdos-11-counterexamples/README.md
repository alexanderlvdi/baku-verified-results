# 03 — Erdős #11: 27 Counterexamples to Bounded-Exponent Conjecture 2

## Result

There are **27 primes `p ≡ 7 (mod 36)`** in `[10^8, 10^10)`, starting at **`p = 189,954,151`**, for which `p - 2^a` is **not squarefree** for every `a` in `{0, 1, 2, 3, 4, 5}` (each has an explicit prime `q_a` with `q_a^2 | (p - 2^a)`).

This refutes **Conjecture 2 of Harman & Paquin** ([arXiv:2610.07214](https://arxiv.org/abs/2610.07214)), which conjectured that every prime `p ≡ 7 (mod 36)` admits some `a <= 5` with `p - 2^a` squarefree.

This refutes only the bounded-exponent (`a <= 5`) conjecture; **Erdős Problem #11 itself remains open** (larger exponents `a >= 6` are not excluded).

## Certificate Format

Each of the 27 lines in `primes_27_cert.txt` contains 7 integers:

```
p q0 q1 q2 q3 q4 q5
```

satisfying `q_a` prime and `q_a^2 | (p - 2^a)` for `a = 0..5`.

## Verification

`verify.py` (Python 3 stdlib only) checks:
- 27 distinct primes `p` in `[10^8, 10^10)` with `p ≡ 7 (mod 36)` and `min(p) = 189,954,151`.
- Primality of every `p` and `q_a` using deterministic 7-base Miller–Rabin (`{2, 325, 9375, 28178, 450775, 9780504, 1795265022}`, exact for all `n < 2^64`).
- Exact divisibility `(p - 2^a) % (q_a * q_a) == 0` for all `a in 0..5`.

## Files

| File | SHA-256 |
|---|---|
| `primes_27_cert.txt` | `0e57f5ef0bd5e85923a4fd435ec1fa146cbcbca5dacb50b3eba67edb861baad0` |
| `verify.py` | — |

## Usage

```bash
cd 03-erdos-11-counterexamples
python3 verify.py
```

Expected output:

```
lines=27 distinct_p=27 min_p=189954151 max_p=8882363851
all p prime, p==7 mod 36, all q_a prime with q_a^2 | p-2^a for a=0..5
VERIFY PASS: 27 counterexamples to arXiv:2610.07214 Conjecture 2
```

Runtime is under 0.1 seconds.

## Notes

- Because `p ≡ 7 (mod 36)` implies `p ≡ 7 (mod 9)` and `16 ≡ 7 (mod 9)`, `9` divides `p - 16` for every such prime, so `q_4 = 3` throughout; the remaining five exponents `a != 4` carry the constraint.
- `verify.py` certifies each of the 27 counterexamples individually; it does not re-run the full range sieve to prove no smaller example exists in `[10^8, 10^10)`.
