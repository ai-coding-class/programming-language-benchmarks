export fn sieve(n: u32, flags: [*]u8, out: [*]u64) void {
    var p: u32 = 2;
    while (p * p <= n) : (p += 1) {
        if (flags[p] != 0) continue;
        var k = p * p;
        while (k <= n) : (k += p) flags[k] = 1;
    }
    var count: u64 = 0;
    var sum: u64 = 0;
    var last: u64 = 0;
    var k: u32 = 2;
    while (k <= n) : (k += 1) {
        if (flags[k] != 0) continue;
        count += 1;
        sum += k;
        last = k;
    }
    out[0] = count;
    out[1] = sum;
    out[2] = last;
}
