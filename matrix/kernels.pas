library kernels;
{$mode objfpc}
type
  PByteArray = ^TBytesRaw;
  TBytesRaw = array[0..2147483646] of byte;
  TTotals = array[0..127] of int64;
function loop_checksum(n, state: longword): longword; cdecl;
var i: longword;
begin
  result := 0;
  i := 0;
  while i<n do begin
    state := longword((((state shl 5) or (state shr 27)) xor i)+$9e3779b9);
    result := result xor state;
    inc(i);
  end;
end;
function transaction_report(p: PByteArray; n: int64; var t: TTotals): boolean; cdecl;
var i,j: int64; a,b,k,v,d: longint;
begin
  result := false;
  if n mod 11 <> 0 then exit;
  fillchar(t,sizeof(t),0);
  i := 0;
  while i<n do begin
    a := p^[i]-48; b := p^[i+1]-48; k := 2*(10*a+b);
    if (a<0) or (a>9) or (b<0) or (b>9) or (k>=128) or (p^[i+2]<>9)
      or (p^[i+10]<>10) or not (p^[i+3] in [43,45]) then exit;
    v := 0;
    for j:=4 to 9 do begin
      d := p^[i+j]-48;
      if (d<0) or (d>9) then exit;
      v := v*10+d;
    end;
    inc(t[k]);
    if p^[i+3]=45 then dec(t[k+1],v) else inc(t[k+1],v);
    inc(i,11);
  end;
  result := true;
end;
exports loop_checksum,transaction_report;
begin end.
