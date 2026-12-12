extern "C"
function loop_checksum cdecl alias "loop_checksum" (byval n as ulong, byval s as ulong) as ulong
  dim as ulong i=0, checksum=0
  while i<n
    s = (((s shl 5) or (s shr 27)) xor i) + &h9e3779b9
    checksum xor= s
    i+=1
  wend
  return checksum
end function
function transaction_report cdecl alias "transaction_report" (byval p as ubyte ptr, byval n as longint, byval t as longint ptr) as ubyte
  if n mod 11 <> 0 then return 0
  for i as longint=0 to 127
    t[i]=0
  next
  for i as longint=0 to n-1 step 11
    dim as integer a=cint(p[i])-48,b=cint(p[i+1])-48,k=2*(10*a+b),v=0
    if a<0 or a>9 or b<0 or b>9 or k>=128 or p[i+2]<>9 or p[i+10]<>10 or (p[i+3]<>43 and p[i+3]<>45) then return 0
    for j as integer=4 to 9
      dim as integer d=cint(p[i+j])-48
      if d<0 or d>9 then return 0
      v=10*v+d
    next
    t[k]+=1
    if p[i+3]=45 then v=-v
    t[k+1]+=v
  next
  return 1
end function
end extern
