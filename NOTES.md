# Notes

Design choices, in the order the code applies them:

- Trial division is deliberately shallow (primes to 97, via primorial
  gcd). Deeper trial division taxes every easy number to help a few;
  Pollard-Brent finds a factor near 2^12–2^20 in at most ~1,000 steps
  anyway, and the rules' own timing table shows trial division to
  8,192 losing to a shallow strip plus rho.
- The Miller-Rabin base set is the deterministic seven-base set for
  n < 2^64, not the first primes: the hidden pack contains strong
  pseudoprimes to the first 11 prime bases, so prime-base sets are a
  correctness trap, and seven `pow()` calls beat twelve.
- Rho batch size 256 was picked by timing 64/128/256/512 on ten
  products of two primes near 2^31 (256 marginally fastest, all within
  noise of each other); the backtrack path handles a batch that
  captures both factors.
- No randomness anywhere: fixed start value and polynomial sequence
  (c = 1, 2, … on the rare failure), so the two graded runs agree
  byte for byte.
- Duplicate inputs hit a dict cache; the pack may repeat a number.
