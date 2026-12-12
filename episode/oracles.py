"""Independent small-prime reference and correctness gates."""

LIMITS = (0, 1, 2, 3, 4, 9, 10, 25, 49, 97, 98, 100, 997, 1000, 999983, 1000000)
MILLION = [78498, 37550402023, 999983]


def trial_division():
    primes = []
    answers = {}
    total = 0
    for n in range(max(LIMITS)+1):
        if n >= 2:
            is_prime = True
            for p in primes:
                if p*p > n:
                    break
                if n % p == 0:
                    is_prime = False
                    break
            if is_prime:
                primes.append(n)
                total += n
        if n in LIMITS:
            answers[n] = [len(primes), total, primes[-1] if primes else 0]
    if answers[10] != [4, 17, 7] or answers[max(LIMITS)] != MILLION:
        raise ValueError("Reference regression")
    return answers
