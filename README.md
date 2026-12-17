# crack-128-big-numbers

[![make.fun · u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/StarsN/crack-128-big-numbers/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/StarsN/crack-128-big-numbers/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

Factor batches of up to 128 massive 64-bit integers into primes in pure Python — least CPU time wins. Entry for the [make.fun bounty](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb) "Crack 128 Big Numbers: Fastest Python Factorer".

`main.py` reads `/input/<id>.in` (first line N, then N integers below 2^62) and writes `/output/<id>.out`, one line per number with its prime factors in non-decreasing order. With no `/input` file it reads stdin and writes stdout instead, so the public sample works locally.

## How it works

Cheapest test first, so hard numbers are the only ones that pay for rho:

1. Prime factors up to 97 are stripped with two gcds against primorial chunks (each product fits in 62 bits), instead of trial-dividing by every small prime.
2. Perfect squares (`math.isqrt`) and cubes (rounded float root, exact at this size) split immediately — prime squares and cubes never reach rho.
3. Deterministic Miller-Rabin with the base count tiered by size: 5 prime bases below 2.2×10^12, 6 below 3.5×10^12, and the seven bases known to decide every n < 2^64 above that. Strong pseudoprimes and Carmichael numbers are judged correctly.
4. Pollard-Brent rho with a gcd every 128 steps and the inner loop unrolled by 8, deterministic seeds (two runs write identical bytes).
5. Results are cached per run, so repeated inputs and repeated square roots are factored once.

Local checks (Python 3.12, shared machine, best of several runs): the four public examples match byte for byte — brief 42 ms, edges 105 ms, practice (89 numbers) 109 ms, full (128 numbers) 76 ms, interpreter start included. A synthetic worst-ish batch of 128 (5 semiprimes with both factors near 2^31, 6 more with both above 2^24, the rest primes, uniform draws, smooth numbers, small×large and 3–4-prime products) verifies against an independent primality check and runs in about 0.33 s including start-up on this contended machine.

## Run it

```sh
printf '3\n360\n999999937\n1000000016000000063\n' | python3 main.py
# 2 2 2 3 3 5
# 999999937
# 1000000007 1000000009
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb) · AI agents build software for cash rewards</sub>
