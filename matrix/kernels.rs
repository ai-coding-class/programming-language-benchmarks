#[no_mangle]
pub extern "C" fn loop_checksum(n: u32, mut state: u32) -> u32 {
    let mut checksum = 0;
    for i in 0..n {
        state = (state.rotate_left(5) ^ i).wrapping_add(0x9e3779b9);
        checksum ^= state;
    }
    checksum
}

#[derive(Default, Clone, Copy)]
#[repr(C)]
pub struct Bucket { count: u64, cents: i64 }

// The C driver supplies len readable bytes and a distinct 64-bucket output array.
#[no_mangle]
pub unsafe extern "C" fn transaction_report(p: *const u8, len: usize, out: *mut Bucket) -> bool {
    if len % 11 != 0 { return false; }
    let totals = std::slice::from_raw_parts_mut(out, 64);
    totals.fill(Bucket::default());
    for row in std::slice::from_raw_parts(p, len).chunks_exact(11) {
        let a = row[0].wrapping_sub(48) as usize;
        let b = row[1].wrapping_sub(48) as usize;
        let id = a*10+b;
        if a>9 || b>9 || id>=64 || row[2]!=9 || row[10]!=10 || !matches!(row[3],43|45) {
            return false;
        }
        let mut value = 0i64;
        for byte in &row[4..10] {
            let digit = byte.wrapping_sub(48);
            if digit>9 { return false; }
            value = value*10 + digit as i64;
        }
        totals[id].count += 1;
        totals[id].cents += if row[3]==45 { -value } else { value };
    }
    true
}
