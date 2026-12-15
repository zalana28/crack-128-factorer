# Crack 128 Big Numbers — Fastest Python Factorer

[![make.fun](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/zalana28/crack-128-factorer/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/zalana28/crack-128-factorer/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

Entry for make.fun's
[Crack 128 Big Numbers: Fastest Python Factorer](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb):
factor up to 128 integers below 2^62 into primes, one line per number,
factors in non-decreasing order with multiplicity. Least CPU time wins.

## How it works

`main.py` (Python 3.13, standard library only) runs each number through
four stages, cheapest first:

1. **Small-factor strip** — two `gcd()` calls against primorial chunks
   covering the primes up to 97. Each chunk product fits in 62 bits, so
   the check runs in C; a miss costs one call instead of fifteen
   Python-level trial divisions, and a hit tells us exactly which group
   to extract from.
2. **Perfect-square split** — `math.isqrt` catches prime squares (and
   any square) without a rho run.
3. **Deterministic Miller-Rabin** — the seven-base set
   {2, 325, 9375, 28178, 450775, 9780504, 1795265022}, proven exact for
   every n < 2^64. This matters: the test pack plants strong
   pseudoprimes that fool small-prime base sets (first 7, first 11
   primes, {2, 7, 61}, …), and this set decides all of them correctly.
4. **Pollard-Brent rho** — Brent's cycle search with the product of
   differences batched 256 steps between gcds, fixed polynomial and
   start value, so both graded runs produce byte-identical output. If a
   batch catches both factors at once it replays step by step to
   isolate one.

Repeated inputs are factored once and cached. The program reads the
single `.in` file in `/input` and writes the matching `.out` in
`/output`; with no `/input` file it falls back to stdin/stdout, so the
brief's sample pipes straight through:

```sh
printf '3\n360\n999999937\n1000000016000000063\n' | python3 main.py
# 2 2 2 3 3 5
# 999999937
# 1000000007 1000000009
```

## Local check

All four public examples from the competition kit (brief, edges,
89-number practice, 128-number full) match the reference outputs byte
for byte. In-process on this machine the practice and full examples
take roughly 55–65 ms each, far inside the 0.75 s per-test cap; a
single product of two primes near 2^31 — the hardest shape in the
pack — factors in about 40 ms. Correctness was also checked on the
named pseudoprimes (561, 2047, 3215031751, 3825123056546413051),
2^62 − 1, 2^61 − 1, prime squares/cubes, 2^61, 3^39, and 300 random
numbers below 10^12 (factor product and primality of every factor
asserted).

## License

MIT — see [LICENSE](LICENSE).
