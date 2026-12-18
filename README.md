# Crack 128 Big Numbers: Fastest Python Factorer

[![make.fun bounty](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/Humaedi95/crack-128-big-numbers-7c7273eb/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/Humaedi95/crack-128-big-numbers-7c7273eb/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

A pure-Python (standard library only) factorer built for speed: it takes a
batch of up to 128 integers below 2^62 and writes out the prime factorisation
of each one, factors in non-decreasing order with multiplicity. Lowest CPU
time wins, so the implementation keeps the hot paths lean while staying
readable and fully deterministic.

## How it works

1. **Primorial gcd** — one `gcd` against the product of every prime below
   1000 reveals all small prime factors at once (about ten times faster
   than trial-dividing by each prime in Python, since most inputs have no
   small factor at all). Smooth numbers and small prime powers are stripped
   here; any remainder below 1009² after this step is necessarily prime.
2. **Perfect-square shortcut** via `math.isqrt` cracks prime squares
   instantly instead of leaving them to rho.
3. **Deterministic Miller-Rabin** with the 7-base set proven correct below
   2^64 recognises large primes — including strong pseudoprimes to small
   base sets and Carmichael numbers, which a weaker test would misjudge —
   so rho never runs on a prime.
4. **Pollard-Brent rho** with batched gcd (one gcd per 128 steps) splits
   the remaining hard composites, such as semiprimes with both factors
   above 2^28. Starting points are derived deterministically from the
   number being factored, so output is identical across runs.
5. Duplicate inputs are answered from a cache, input is parsed in one
   `bytes.split` pass, and the whole output is written in a single write.

## How to run

The program reads the single `.in` file in the input directory and writes
the answers to the output directory with the same stem and a `.out`
extension. The directories default to `/input` and `/output`, and can be
overridden with the `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` environment
variables:

```sh
mkdir -p in out
printf '3\n360\n999999937\n1000000016000000063\n' > in/demo.in
MAKEFUN_INPUT_DIR=in MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py
cat out/demo.out
# 2 2 2 3 3 5
# 999999937
# 1000000007 1000000009
```

Input format: the first line is `N` (1–128), followed by `N` lines each
holding one integer `X` with `2 <= X <= 2^62 - 1`. Output is `N` lines,
line *i* listing the prime factors of `X_i` separated by single spaces.

## License

MIT — see [LICENSE](LICENSE).
