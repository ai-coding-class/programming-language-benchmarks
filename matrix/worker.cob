       >>source format free
identification division.
program-id. bench.
environment division.
input-output section.
file-control.
    select records-file assign to dynamic file-name
        organization is sequential.
data division.
file section.
fd records-file.
01 row-text pic x(11).
working-storage section.
01 file-name pic x(512).
01 mode-name pic x(16).
01 arg-text pic x(24).
01 n binary-long unsigned.
01 seed-value binary-long unsigned.
01 state-value binary-long unsigned.
01 idx binary-long unsigned.
01 chk binary-long unsigned.
01 temp-value binary-double unsigned.
01 k binary-long.
01 j binary-long.
01 v binary-long.
01 totals.
  02 bucket occurs 64 times.
    03 cnt binary-double.
    03 cents binary-double.
01 done-flag pic 9 value 0.
01 signed-out pic -(17)9.
01 result-value pic 9(10).
procedure division.
    accept mode-name from argument-value
    if mode-name = "loop"
        accept arg-text from argument-value
        compute n = function numval(arg-text)
        accept arg-text from argument-value
        compute seed-value = function numval(arg-text)
        move seed-value to state-value
        move 0 to chk
        perform varying idx from 0 by 1 until idx >= n
            compute temp-value = state-value * 32 + function integer(state-value / 134217728)
            compute state-value = function mod(temp-value,4294967296)
            call "CBL_XOR" using idx state-value by value 4
            compute temp-value = state-value + 2654435769
            compute state-value = function mod(temp-value,4294967296)
            call "CBL_XOR" using state-value chk by value 4
        end-perform
        move chk to result-value
        display "0 " result-value
    else
        accept file-name from argument-value
        initialize totals
        open input records-file
        perform until done-flag = 1
            read records-file
            at end move 1 to done-flag
            not at end
                if row-text(1:2) is not numeric or row-text(3:1) not = x"09"
                  or row-text(11:1) not = x"0a" or row-text(5:6) is not numeric
                  or (row-text(4:1) not = "-" and row-text(4:1) not = "+")
                    move 1 to return-code stop run
                end-if
                compute k = function numval(row-text(1:2)) + 1
                if k > 64 move 1 to return-code stop run end-if
                compute v = function numval(row-text(4:7))
                add 1 to cnt(k)
                add v to cents(k)
            end-read
        end-perform
        close records-file
        display "0 " with no advancing
        perform varying j from 1 by 1 until j > 64
            move cnt(j) to signed-out
            display signed-out " " with no advancing
            move cents(j) to signed-out
            display signed-out " " with no advancing
        end-perform
        display space
    end-if
    move 0 to return-code
    stop run.
