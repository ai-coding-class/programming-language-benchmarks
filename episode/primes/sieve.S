# Linux x86-64 System V: edi = limit, rsi = flags, rdx = answer.
.text
.globl sieve
.type sieve, @function
sieve:
    mov $2, %ecx
.Lfactor:
    mov %ecx, %eax
    imul %ecx, %eax
    cmp %edi, %eax
    ja .Lscan
    cmpb $0, (%rsi,%rcx)
    jne .Lnext
.Lmark:
    movb $1, (%rsi,%rax)
    add %ecx, %eax
    cmp %edi, %eax
    jbe .Lmark
.Lnext:
    inc %ecx
    jmp .Lfactor
.Lscan:
    xor %r8d, %r8d
    xor %r9d, %r9d
    xor %r10d, %r10d
    mov $2, %ecx
.Ltest:
    cmp %edi, %ecx
    ja .Ldone
    cmpb $0, (%rsi,%rcx)
    jne .Lskip
    inc %r8
    add %rcx, %r9
    mov %rcx, %r10
.Lskip:
    inc %ecx
    jmp .Ltest
.Ldone:
    mov %r8, (%rdx)
    mov %r9, 8(%rdx)
    mov %r10, 16(%rdx)
    ret
.size sieve, .-sieve
.section .note.GNU-stack,"",@progbits
