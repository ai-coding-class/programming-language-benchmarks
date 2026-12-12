\ Gforth, 64-bit cells. Stack effect of kernel is ( -- checksum ).
variable steps
variable seed
variable addr
variable bytes
variable looping
variable samples
create totals 128 cells allot
: number ( -- u ) next-arg s>number? 0= abort" number" drop ;
: setup
  next-arg s" loop" compare 0= dup looping !
  if number steps ! number seed !
  else next-arg slurp-file bytes ! addr ! then
  number samples ! ;
: kernel
  0 seed @ steps @ 0 ?do
    dup 5 lshift swap 27 rshift or i xor $9e3779b9 + $ffffffff and
    tuck xor swap
  loop drop ;
: decdigit ( addr -- n ) c@ 48 - dup 10 u< 0= abort" digit" ;
: row { p -- }
  p decdigit 10 * p 1+ decdigit + dup 64 >= abort" category"
  2* cells totals + { bucket }
  p 2 + c@ 9 <> p 10 + c@ 10 <> or abort" format"
  0 10 4 do 10 * p i + decdigit + loop
  p 3 + c@ dup 45 = if drop negate else 43 <> abort" sign" then
  1 bucket +! bucket cell+ +! ;
: report
  totals 128 cells erase
  bytes @ 11 mod abort" size"
  bytes @ 0 ?do addr @ i + row 11 +loop ;
: now utime drop ;
: measure
  now >r
  looping @ if kernel else report then
  now r> - 1000 * .
  looping @ if . else 128 0 do totals i cells + @ . loop then cr ;
: main setup samples @ 0 ?do measure loop ;
main bye
