@_cdecl("loop_checksum")
public func loop(_ n: UInt32, _ seed: UInt32) -> UInt32 {
    var state = seed, checksum: UInt32 = 0
    for i in 0..<n {
        state = ((state << 5 | state >> 27) ^ i) &+ 0x9e3779b9
        checksum ^= state
    }
    return checksum
}

@_cdecl("transaction_report")
public func report(_ p: UnsafePointer<UInt8>, _ n: Int, _ t: UnsafeMutablePointer<Int64>) -> Bool {
    if n % 11 != 0 { return false }
    t.update(repeating: 0, count: 128)
    for i in stride(from: 0, to: n, by: 11) {
        let a = Int(p[i])-48, b = Int(p[i+1])-48
        let k = 2*(10*a+b)
        guard (0...9).contains(a), (0...9).contains(b), k<128,
              p[i+2]==9, p[i+10]==10, p[i+3]==43 || p[i+3]==45 else { return false }
        var value: Int64 = 0
        for j in 4..<10 {
            let d = Int64(p[i+j])-48
            if d<0 || d>9 { return false }
            value = value*10+d
        }
        t[k] += 1
        t[k+1] += p[i+3]==45 ? -value : value
    }
    return true
}
