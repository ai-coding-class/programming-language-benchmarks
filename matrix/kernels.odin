package kernels

@(export)
loop_checksum :: proc "c" (n, seed: u32) -> u32 {
    s := seed
    check: u32
    for i: u32 = 0; i < n; i += 1 {
        s = (((s << 5) | (s >> 27)) ~ i) + 0x9e3779b9
        check = check ~ s
    }
    return check
}

@(export)
transaction_report :: proc "c" (p: [^]u8, n: int, t: [^]i64) -> bool {
    if n % 11 != 0 { return false }
    for i in 0..<128 { t[i] = 0 }
    for i := 0; i < n; i += 11 {
        a := int(p[i])-48
        b := int(p[i+1])-48
        k := 2*(10*a+b)
        if a<0 || a>9 || b<0 || b>9 || k>=128 || p[i+2]!=9 || p[i+10]!=10 ||
            (p[i+3]!=43 && p[i+3]!=45) { return false }
        v: i64
        for j in 4..<10 {
            d := i64(p[i+j])-48
            if d<0 || d>9 { return false }
            v = v*10+d
        }
        t[k] += 1
        if p[i+3]==45 { v = -v }
        t[k+1] += v
    }
    return true
}
