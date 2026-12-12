# Linux x86-64 System V. Each bucket occupies two consecutive 64-bit words.
.text
.globl loop_checksum
loop_checksum:
    xor %eax, %eax
    xor %ecx, %ecx
    test %edi, %edi
    jz .Ldone
.Lnext:
    rol $5, %esi
    xor %ecx, %esi
    add $0x9e3779b9, %esi
    xor %esi, %eax
    inc %ecx
    cmp %edi, %ecx
    jb .Lnext
.Ldone:
    ret

.globl transaction_report
transaction_report:
    mov %rdi, %r8
    mov %rdx, %rdi
    xor %eax, %eax
    mov $128, %ecx
    rep stosq
.Lrow:
    test %rsi, %rsi
    jz .Lok
    cmp $11, %rsi
    jb .Lbad
    movzbl (%r8), %r9d
    sub $48, %r9d
    cmp $9, %r9d
    ja .Lbad
    imul $10, %r9d
    movzbl 1(%r8), %eax
    sub $48, %eax
    cmp $9, %eax
    ja .Lbad
    add %eax, %r9d
    cmp $63, %r9d
    ja .Lbad
    shl $4, %r9d
    cmpb $9, 2(%r8)
    jne .Lbad
    cmpb $10, 10(%r8)
    jne .Lbad
    xor %edi, %edi
    mov $4, %ecx
.Ldigit:
    movzbl (%r8,%rcx), %eax
    sub $48, %eax
    cmp $9, %eax
    ja .Lbad
    imul $10, %edi
    add %eax, %edi
    inc %ecx
    cmp $10, %ecx
    jb .Ldigit
    cmpb $43, 3(%r8)
    je .Ladd
    cmpb $45, 3(%r8)
    jne .Lbad
    neg %rdi
.Ladd:
    incq (%rdx,%r9)
    add %rdi, 8(%rdx,%r9)
    add $11, %r8
    sub $11, %rsi
    jmp .Lrow
.Lbad:
    xor %eax, %eax
    ret
.Lok:
    mov $1, %eax
    ret
.section .note.GNU-stack,"",@progbits
