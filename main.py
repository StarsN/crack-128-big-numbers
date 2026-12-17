"""Fast prime factorisation of up to 128 integers below 2**62.

Reads /input/<id>.in (the only file in /input) and writes /output/<id>.out
when run by the grader; with no /input file it reads stdin and writes stdout
(the public sample check).  One output line per input number: its prime
factors in non-decreasing order, space separated, with multiplicity.

Method, cheapest first: strip prime factors up to 97 with two gcds against
primorial chunks, perfect square/cube checks, deterministic Miller-Rabin
(base count tiered by size, seven bases below 2**64), then Pollard-Brent
rho with a gcd every 128 steps and an unrolled inner loop.  Results are
cached, so a repeated X (or a repeated square root) is factored once.
Seeds are fixed, so two runs write identical bytes.
"""

import os
import sys
from math import gcd, isqrt

# (primes, product of those primes) chunks; each product fits in 62 bits,
# so one gcd per chunk finds every factor from that chunk at once.
CHUNKS = (
    ((2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47),
     614889782588491410),
    ((53, 59, 61, 67, 71, 73, 79, 83, 89, 97),
     3749562977351496827),
)

# Deterministic Miller-Rabin bases.  The first prime bases decide n below
# the smallest strong pseudoprime to them; the seven magic bases decide
# every n < 2**64.
BASES_5 = (2, 3, 5, 7, 11)                # n < 2152302898747
BASES_6 = (2, 3, 5, 7, 11, 13)            # n < 3474749660383
BASES_7 = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def is_prime(n):
    """Deterministic primality for n coprime to the primes up to 97."""
    if n < 2152302898747:
        bases = BASES_5
    elif n < 3474749660383:
        bases = BASES_6
    else:
        bases = BASES_7
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    nm1 = n - 1
    for a in bases:
        a %= n
        if a == 0:
            continue  # n is a prime factor of this base (e.g. 193 | 28178)
        x = pow(a, d, n)
        if x == 1 or x == nm1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == nm1:
                break
        else:
            return False
    return True


def pollard_brent(n):
    """Return a non-trivial factor of composite n (deterministic seeds)."""
    y, c = 2, 1
    while True:
        g = r = q = 1
        ys = y
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                lim = 128 if r - k > 128 else r - k
                # Unrolled by 8: the loop body is the hot path of the
                # whole program on hard semiprimes.
                for _ in range(lim >> 3):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                for _ in range(lim & 7):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += 128
            r <<= 1
        if g == n:  # both factors landed in one batch: replay it slowly
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        y += 1
        c += 1


def factor(n, cache):
    """Sorted tuple of prime factors of n (n >= 2), with multiplicity."""
    hit = cache.get(n)
    if hit is not None:
        return hit
    out = []
    m = n
    for primes, primorial in CHUNKS:
        g = gcd(m, primorial)
        if g > 1:
            for p in primes:
                if g == 1:
                    break
                if g % p == 0:
                    while g % p == 0:
                        g //= p
                    while m % p == 0:
                        out.append(p)
                        m //= p
            if m == 1:
                break
    if m == 1:
        res = tuple(out)
    else:
        r = isqrt(m)
        if r * r == m:
            sub = factor(r, cache)
            out.extend(sub)
            out.extend(sub)
        elif is_prime(m):
            out.append(m)
        else:
            # Perfect cube?  The rounded float root is exact for every
            # cube root up to 2**20 (checked exhaustively); a miss would
            # only cost the rho run below, never correctness.
            r = round(m ** (1.0 / 3.0))
            if r * r * r == m:
                sub = factor(r, cache)
                out.extend(sub)
                out.extend(sub)
                out.extend(sub)
            else:
                d = pollard_brent(m)
                out.extend(factor(d, cache))
                out.extend(factor(m // d, cache))
        out.sort()
        res = tuple(out)
    cache[n] = res
    return res


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    cache = {}
    lines = [
        " ".join(map(str, factor(x, cache))) for x in nums[1:1 + nums[0]]
    ]
    return ("\n".join(lines) + "\n").encode()


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    inputs = [name for name in names if name.endswith(".in")]
    if inputs:
        name = inputs[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
        result = solve(data)
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + name[:-3] + ".out", "wb") as fh:
            fh.write(result)
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
