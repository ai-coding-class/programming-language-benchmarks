"""CPython implementation of the two pilot workloads."""
import json
from pathlib import Path
import sys
from time import perf_counter_ns


def loop_checksum(steps, state):
    checksum = 0
    for index in range(steps):
        rotated = ((state << 5) | (state >> 27)) & 0xFFFFFFFF
        state = ((rotated ^ index) + 0x9E3779B9) & 0xFFFFFFFF
        checksum ^= state
    return checksum


def transaction_report(data):
    buckets = [[0, 0] for _ in range(64)]
    if len(data) % 11:
        raise ValueError('Invalid transaction fixture')

    for offset in range(0, len(data), 11):
        tens = data[offset] - 48
        ones = data[offset + 1] - 48
        category = tens * 10 + ones
        sign = data[offset + 3]
        if (tens < 0 or tens > 9 or ones < 0 or ones > 9 or category >= 64
                or data[offset + 2] != 9 or data[offset + 10] != 10 or sign not in (43, 45)):
            raise ValueError('Invalid transaction fixture')
        cents = 0
        for column in range(offset + 4, offset + 10):
            digit = data[column] - 48
            if digit < 0 or digit > 9:
                raise ValueError('Invalid amount')
            cents = cents * 10 + digit
        buckets[category][0] += 1
        buckets[category][1] += -cents if sign == 45 else cents
    return buckets


def read_number(text, maximum=0xFFFFFFFF):
    if not text.isascii() or not text.isdecimal() or int(text) > maximum:
        raise ValueError('Expected a bounded unsigned integer')
    return int(text)


def main():
    workload, *args = sys.argv[1:]
    if workload == 'loop' and len(args) == 3:
        steps, seed = map(read_number, args[:2])

        def work():
            return loop_checksum(steps, seed)
    elif workload == 'report' and len(args) == 2:
        data = Path(args[0]).read_bytes()

        def work():
            return transaction_report(data)
    else:
        raise ValueError('Usage: worker loop STEPS SEED SAMPLES | report TSV SAMPLES')

    count = read_number(args[-1], 32)
    if count < 1:
        raise ValueError('Expected at least one sample')
    samples = []
    for _ in range(count):
        start = perf_counter_ns()
        result = work()
        duration = perf_counter_ns() - start
        samples.append([duration, result])
    print('\n'.join(json.dumps(sample, separators=(',', ':')) for sample in samples))


if __name__ == '__main__':
    main()
