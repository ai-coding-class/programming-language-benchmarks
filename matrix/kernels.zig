const Bucket = extern struct { count: u64, cents: i64 };

export fn loop_checksum(n: u32, seed: u32) u32 {
    var state = seed;
    var checksum: u32 = 0;
    var i: u32 = 0;
    while (i < n) : (i += 1) {
        state = (((state << 5) | (state >> 27)) ^ i) +% 0x9e3779b9;
        checksum ^= state;
    }
    return checksum;
}

export fn transaction_report(data: [*]const u8, n: usize, totals: [*]Bucket) bool {
    if (n % 11 != 0) return false;
    @memset(totals[0..64], Bucket{ .count = 0, .cents = 0 });
    var i: usize = 0;
    while (i < n) : (i += 11) {
        const row = data[i..][0..11];
        const a = row[0] -% 48;
        const b = row[1] -% 48;
        if (a > 9 or b > 9 or row[2] != 9 or row[10] != 10 or (row[3] != 43 and row[3] != 45)) return false;
        const id = 10*a+b;
        if (id >= 64) return false;
        var v: i64 = 0;
        for (row[4..10]) |c| {
            if (c < 48 or c > 57) return false;
            v = v*10 + (c-48);
        }
        totals[id].count += 1;
        totals[id].cents += if (row[3] == 45) -v else v;
    }
    return true;
}
