// Safety: driver supplies n+1 zero bytes and three distinct output words, n <= 1M.
#[no_mangle]
pub unsafe extern "C" fn sieve(n: u32, flags: *mut u8, out: *mut u64) {
    let n = n as usize;
    let flags = std::slice::from_raw_parts_mut(flags, n + 1);
    let out = std::slice::from_raw_parts_mut(out, 3);
    let mut p = 2;
    while p * p <= n {
        if flags[p] == 0 {
            for k in (p * p..=n).step_by(p) {
                flags[k] = 1;
            }
        }
        p += 1;
    }
    let (mut count, mut sum, mut last) = (0u64, 0u64, 0u64);
    for k in 2..=n {
        if flags[k] == 0 {
            count += 1;
            sum += k as u64;
            last = k as u64;
        }
    }
    out.copy_from_slice(&[count, sum, last]);
}
