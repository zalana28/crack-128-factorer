"""Factor up to 128 integers below 2^62 into primes, fast.

Pipeline per number:
  1. Strip prime factors up to 97 with two gcd() calls against primorial
     chunks (each chunk product fits in 62 bits, so gcd runs in C and a
     miss costs one call instead of fifteen Python-level trial divisions).
  2. A perfect-square check (math.isqrt, also C) splits prime squares
     without a rho run.
  3. Deterministic Miller-Rabin for n < 2^64 using the known seven-base
     set {2, 325, 9375, 28178, 450775, 9780504, 1795265022}; this decides
     every 62-bit input, including the strong pseudoprimes that fool
     small-prime base sets.
  4. Pollard's rho with Brent's cycle search and a gcd every 256 steps
     splits the remaining composites. The polynomial constant and start
     value are fixed, so both graded runs write identical bytes.

Identical inputs are factored once and cached. Reads the single file in
/input and writes the matching file in /output; with no /input file it
falls back to stdin/stdout so the brief's sample can be piped locally.
"""

from math import gcd, isqrt
from os import listdir, makedirs
from sys import stdin, stdout

# Primes up to 97, grouped so each group's product stays below 2^62.
_SMALL_GROUPS = (
    (614889782588491410, (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47)),
    (3749562977351496827, (53, 59, 61, 67, 71, 73, 79, 83, 89, 97)),
)

# Deterministic Miller-Rabin bases for n < 2^64.
_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def is_prime(n):
    """Exact primality for n < 2^64 (n is odd and free of factors <= 97,
    or small enough for the direct check below)."""
    if n < 1000:
        if n < 2:
            return False
        for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
            if n % p == 0:
                return n == p
        return True
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    for a in _BASES:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _rho(n):
    """Return a nontrivial factor of composite n (Brent's rho)."""
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3
    c = 1
    while True:
        y = 2
        r = 1
        q = 1
        g = 1
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(256 if r - k > 256 else r - k):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += 256
            r <<= 1
        if g == n:
            # The batch caught both factors at once; replay it step by
            # step to isolate one of them.
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 1


def _factor_into(n, out):
    """Append the prime factors of n (no factor <= 97) to out."""
    if n == 1:
        return
    if n < 9409:
        # No factor <= 97 and below 97^2, so n itself is prime; this
        # skips the square check and Miller-Rabin for small leftovers.
        out.append(n)
        return
    root = isqrt(n)
    if root * root == n:
        _factor_into(root, out)
        _factor_into(root, out)
        return
    if is_prime(n):
        out.append(n)
        return
    d = _rho(n)
    _factor_into(d, out)
    _factor_into(n // d, out)


def factor(n):
    """Sorted prime factors of n, with multiplicity."""
    out = []
    for product, primes in _SMALL_GROUPS:
        if n == 1:
            break
        if gcd(n, product) != 1:
            for p in primes:
                while n % p == 0:
                    out.append(p)
                    n //= p
                if n == 1:
                    break
    _factor_into(n, out)
    out.sort()
    return out


def solve(values):
    cache = {}
    lines = []
    for n in values:
        line = cache.get(n)
        if line is None:
            line = " ".join(map(str, factor(n)))
            cache[n] = line
        lines.append(line)
    return "\n".join(lines) + "\n"


def main():
    try:
        names = [name for name in listdir("/input") if name.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as handle:
            data = handle.read()
        values = list(map(int, data.split()))
        result = solve(values[1:1 + values[0]])
        try:
            out = open("/output/" + name[:-3] + ".out", "w")
        except OSError:
            makedirs("/output", exist_ok=True)
            out = open("/output/" + name[:-3] + ".out", "w")
        with out:
            out.write(result)
    else:
        values = list(map(int, stdin.buffer.read().split()))
        if values:
            stdout.write(solve(values[1:1 + values[0]]))


if __name__ == "__main__":
    main()
