/* SysV işlev girişinde dönüş adresi dahil hizalama 16 bayt. */
.section .text._start,"ax"
.global _start
_start:
    leaq 8(%rsp), %rax
    test $15, %rax
    jnz hizasiz
    sub $280, %rsp
    xor %r12d, %r12d
    mov $0x1f80, %r13d
    mov $0x37f, %r14d
    mov $31, %ebp
    jmp kontrol
kur:
    lea desen(%rip), %r12
    @YUKLE@
    mov $(0x1f80 + (KIM << 13) + KIM), %r13d
    mov $(0x37f + (KIM << 10)), %r14d
    mov %r13d, 256(%rsp)
    mov %r14w, 260(%rsp)
    ldmxcsr 256(%rsp)
    fldcw 260(%rsp)
    mov $32, %ebp
    mov $10, %eax
    int $0x80
    mov %rax, %r15
    mov $11, %eax
    int $0x80
    mov %rax, %rbx
    test %rax, %rax
    jz kimlik
    xor %edi, %edi
    movl $0, 264(%rsp)
tur:
    mov $524288, %ecx
1:  dec %ecx
    jnz 1b
    mov $11, %eax
    int $0x80
    cmp %rbx, %rax
    jne kimlik
    /* İki vCPU arasında zorunlu göç ve gerçek kaynak numarası. */
    xor $1, %edi
    mov $93, %eax
    int $0x80
    test %rax, %rax
    jnz kimlik
    mov $92, %eax
    int $0x80
    cmp %rdi, %rax
    jne kimlik
    incl 264(%rsp)
kontrol:
    @SAKLA@
    xor %ecx, %ecx
2:  mov (%rsp,%rcx), %rax
    test %r12, %r12
    jz 3f
    xor (%r12,%rcx), %rax
3:  test %rax, %rax
    jnz hata
    add $8, %ecx
    cmp $256, %ecx
    jne 2b
    stmxcsr 256(%rsp)
    fnstcw 260(%rsp)
    cmp %r13d, 256(%rsp)
    jne denetim
    cmp %r14w, 260(%rsp)
    jne denetim
    test %r12, %r12
    jz kur
    mov $10, %eax
    int $0x80
    cmpl $4, 264(%rsp)
    jb tur
    sub %r15, %rax
    cmp $8, %rax
    jb tur
    xor %ebp, %ebp
    jmp hata
denetim:
    mov $33, %ebp
    jmp hata
hizasiz:
    mov $34, %ebp
    jmp hata
kimlik:
    mov $35, %ebp
hata:
    mov %ebp, %edi
    mov $13, %eax
    int $0x80
    ud2
.balign 16
desen:
    @DESEN@
