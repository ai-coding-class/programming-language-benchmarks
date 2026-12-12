proc loop_checksum(n, seed: uint32): uint32 {.exportc, cdecl.} =
  var state = seed
  for i in 0'u32 ..< n:
    state = (((state shl 5) or (state shr 27)) xor i) + 0x9e3779b9'u32
    result = result xor state

proc transaction_report(p: ptr UncheckedArray[uint8], n: int,
                        t: ptr UncheckedArray[int64]): bool {.exportc, cdecl.} =
  if n mod 11 != 0: return false
  for k in 0..<128: t[k] = 0
  for i in countup(0, n-1, 11):
    let a = int(p[i])-48
    let b = int(p[i+1])-48
    let k = 2*(10*a+b)
    if a notin 0..9 or b notin 0..9 or k>=128 or p[i+2]!=9 or
       p[i+10]!=10 or p[i+3] notin [43'u8,45'u8]: return false
    var v = 0'i64
    for j in 4..9:
      let d = int(p[i+j])-48
      if d notin 0..9: return false
      v = v*10+d
    inc t[k]
    t[k+1] += (if p[i+3]==45: -v else: v)
  return true
