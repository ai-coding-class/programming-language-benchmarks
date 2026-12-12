import os
import time

fn kernel(n int, seed u32) []i64 {
    mut s := seed
    mut check := u32(0)
    for i in 0 .. n {
        s = (((s << 5) | (s >> 27)) ^ u32(i)) + u32(0x9e3779b9)
        check ^= s
    }
    return [i64(check)]
}

fn report(p []u8) []i64 {
    mut t := []i64{len: 128}
    for i := 0; i < p.len; i += 11 {
        a := int(p[i])-48
        b := int(p[i+1])-48
        k := 2*(10*a+b)
        if a < 0 || a > 9 || b < 0 || b > 9 || k >= 128 || p[i+2] != 9 || p[i+10] != 10 || (p[i+3] != 43 && p[i+3] != 45) {
            panic('row')
        }
        mut v := i64(0)
        for j in 4 .. 10 {
            d := int(p[i+j])-48
            if d < 0 || d > 9 { panic('digit') }
            v = v*10 + d
        }
        t[k]++
        t[k+1] += if p[i+3] == 45 { -v } else { v }
    }
    return t
}

fn main() {
    a := os.args
    is_loop := a[1] == 'loop'
    n := if is_loop { a[2].int() } else { 0 }
    seed := if is_loop { a[3].u32() } else { u32(0) }
    p := if is_loop { []u8{} } else { os.read_bytes(a[2]) or { panic(err) } }
    for _ in 0 .. a.last().int() {
        clock := time.new_stopwatch()
        value := if is_loop { kernel(n,seed) } else { report(p) }
        elapsed := clock.elapsed().nanoseconds()
        println(elapsed.str() + ' ' + value.map(it.str()).join(' '))
    }
}
