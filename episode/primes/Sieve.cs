using System;
using System.Diagnostics;

static long[] Sieve(int n) {
    var flags = new byte[n + 1];
    for (int p = 2; p * p <= n; p++) {
        if (flags[p] != 0) continue;
        for (int k = p * p; k <= n; k += p) flags[k] = 1;
    }
    long count = 0, sum = 0, last = 0;
    for (int k = 2; k <= n; k++) {
        if (flags[k] != 0) continue;
        count++;
        sum += k;
        last = k;
    }
    return new long[]{count, sum, last};
}

int limit = int.Parse(args[0]), calls = int.Parse(args[1]);
for (int i = 0; i < calls; i++) {
    long start = Stopwatch.GetTimestamp();
    long[] answer = Sieve(limit);
    long ticks = Stopwatch.GetTimestamp() - start;
    Console.WriteLine((long)(ticks * (1e9 / Stopwatch.Frequency)) + " " + string.Join(" ", answer));
}
