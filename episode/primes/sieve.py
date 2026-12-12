from math import isqrt
import sys
from time import perf_counter_ns


def sieve(n):
    flags = bytearray(n + 1)
    for p in range(2, isqrt(n) + 1):
        if not flags[p]:
            for k in range(p * p, n + 1, p):
                flags[k] = 1
    count = total = last = 0
    for k in range(2, n + 1):
        if not flags[k]:
            count += 1
            total += k
            last = k
    return count, total, last


if __name__ == "__main__":
    limit, calls = map(int, sys.argv[1:])
    for _ in range(calls):
        start = perf_counter_ns()
        result = sieve(limit)
        print(perf_counter_ns() - start, *result)
