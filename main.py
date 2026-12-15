"""Crack 128 Big Numbers: fastest pure-Python factorer.

Reads one input file (N followed by N integers, each < 2^62) from the
input directory and writes the prime factorisation of each number, in
non-decreasing order with multiplicity, to the matching .out file.

Method: one gcd against the primorial of the primes below 1000 strips
small factors, deterministic Miller-Rabin for 64-bit integers recognises
large primes, a perfect-square shortcut catches prime squares, and
Pollard-Brent rho with batched gcd splits the remaining hard composites.
"""

from math import gcd, isqrt, prod
from os import environ, listdir


def _primes_below(limit):
    """All primes below limit, via a small bytearray sieve."""
    sieve = bytearray(b"\x01") * limit
    sieve[0:2] = b"\x00\x00"
    for i in range(2, isqrt(limit) + 1):
        if sieve[i]:
            step = i
            start = i * i
            sieve[start:limit:step] = b"\x00" * len(range(start, limit, step))
    return [i for i, is_prime_flag in enumerate(sieve) if is_prime_flag]


PRIMES = _primes_below(1000)

# Product of every prime below 1000. A single gcd against this primorial
# reveals all small prime factors of a number at once, which benchmarked
# roughly ten times faster than trial-dividing by each prime in Python
# (the common case here is a large prime or hard semiprime with no small
# factor at all, where trial division does 168 fruitless divisions).
PRIMORIAL = prod(PRIMES)

# After small factors are stripped, every remaining prime factor is at
# least 1009, so a remainder below 1009**2 cannot be composite.
SMALL_REMAINDER_LIMIT = 1009 * 1009

# Base set proven deterministic for Miller-Rabin below 2**64.
MR_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def is_prime(n):
    """Deterministic primality test for n < 2**64."""
    if n < 2:
        return False
    # Write n - 1 = d * 2**s with d odd.
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    for a in MR_BASES:
        if a >= n:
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


def pollard_brent(n):
    """Return a non-trivial factor of the odd composite n."""
    attempt = 0
    while True:
        attempt += 1
        # Deterministic starting point / polynomial per attempt, so the
        # whole program produces identical output on every run.
        y = (n % 1000003) + attempt
        c = attempt
        batch = 128
        g = 1
        r = 1
        q = 1
        x = 0
        ys = 0
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                limit = batch if batch < r - k else r - k
                for _ in range(limit):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += batch
            r <<= 1
        if g == n:
            # The batch caught both factors at once; replay it slowly.
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        # Unlucky polynomial: retry with the next deterministic one.


def split(m, out):
    """Append the prime factors of m to out.

    Invariant: every prime factor of m is at least 1009 (small factors
    were stripped before this is called).
    """
    if m == 1:
        return
    if m < SMALL_REMAINDER_LIMIT:
        out.append(m)
        return
    # Cheap C-level square check before Miller-Rabin: it cracks prime
    # squares instantly and costs almost nothing for genuine primes.
    root = isqrt(m)
    if root * root == m:
        split(root, out)
        split(root, out)
        return
    if is_prime(m):
        out.append(m)
        return
    d = pollard_brent(m)
    split(d, out)
    split(m // d, out)


def factor(x):
    """Prime factors of x in non-decreasing order, with multiplicity."""
    n = x
    out = []
    # g holds each prime factor below 1000 exactly once (the primorial is
    # squarefree). Walk it only when it is non-trivial; the walk stops as
    # soon as the leftover g must itself be prime, so numbers whose only
    # small factor is large (say 997) still finish in a few divisions.
    g = gcd(n, PRIMORIAL)
    if g > 1:
        for p in PRIMES:
            if g == 1:
                break
            if p * p > g:
                while n % g == 0:
                    out.append(g)
                    n //= g
                break
            if g % p == 0:
                while n % p == 0:
                    out.append(p)
                    n //= p
                while g % p == 0:
                    g //= p
    if n > 1:
        big = []
        split(n, big)
        big.sort()
        out.extend(big)
    return out


def main():
    input_dir = environ.get("MAKEFUN_INPUT_DIR") or "/input"
    output_dir = environ.get("MAKEFUN_OUTPUT_DIR") or "/output"

    names = [name for name in listdir(input_dir) if name.endswith(".in")]
    names.sort()
    name = names[0]
    stem = name[:-3]

    with open(input_dir + "/" + name, "rb") as handle:
        data = handle.read().split()
    numbers = list(map(int, data))
    count = numbers[0]
    values = numbers[1:1 + count]

    cache = {}
    lines = []
    for value in values:
        line = cache.get(value)
        if line is None:
            line = " ".join(map(str, factor(value)))
            cache[value] = line
        lines.append(line)

    with open(output_dir + "/" + stem + ".out", "w", newline="\n") as handle:
        handle.write("\n".join(lines))
        if lines:
            handle.write("\n")


if __name__ == "__main__":
    main()
