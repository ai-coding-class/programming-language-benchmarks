library primekernel;
{$mode objfpc}
type
  TFlags = array[0..1000000] of byte;
  PFlags = ^TFlags;
  TAnswer = array[0..2] of qword;
procedure sieve(n: longword; flags: PFlags; var answer: TAnswer); cdecl;
var p,k: longword; count,total,last: qword;
begin
  p := 2;
  while p*p <= n do begin
    if flags^[p] = 0 then begin
      k := p*p;
      while k <= n do begin
        flags^[k] := 1;
        inc(k, p);
      end;
    end;
    inc(p);
  end;
  count := 0;
  total := 0;
  last := 0;
  for k := 2 to n do
    if flags^[k] = 0 then begin
      inc(count);
      inc(total, k);
      last := k;
    end;
  answer[0] := count;
  answer[1] := total;
  answer[2] := last;
end;
exports sieve;
begin end.
