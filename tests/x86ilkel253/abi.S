// CPL0 içinde gerçek LAPIC giriş ve dönüşünü kullan. Donanım tıkına
// bağlı olmadan kesme çerçevesinin iki yanına aynı 16 sözcüğü yaz.
.text
.macro kaydet
    pushfq
    .irp r,rax,rbx,rcx,rdx,rsi,rdi,rbp,r8,r9,r10,r11,r12,r13,r14,r15
    pushq %\r
    .endr
.endm
.global abi253
abi253:
    kaydet
    movl $1,%eax
    .irp r,rbx,rcx,rdx,rsi,rdi,rbp,r8,r9,r10,r11,r12,r13,r14,r15
    incq %rax
    movq %rax,%\r
    .endr
    incq %rax
    fninit
    fld1
    movq %rax,%xmm0
    fxsave64 once(%rip)
    std
    kaydet
    int $48
    kaydet
    cld
    fxsave64 sonra(%rip)
    movq %rsp,%rsi
    leaq 128(%rsp),%rdi
    movl $16,%ecx
    repe cmpsq
    setne fark(%rip)
    addq $256,%rsp
    .irp r,r15,r14,r13,r12,r11,r10,r9,r8,rbp,rdi,rsi,rdx,rcx,rbx,rax
    popq %\r
    .endr
    popfq
    ret

// Kesmenin gövdesi geçici yazmaçları değiştirir, RAM ilkellerini çağırır.
.global kdl_apic_timer_irq
kdl_apic_timer_irq:
    pushfq
    popq bayrak(%rip)
    fninit
    pxor %xmm0,%xmm0
    subq $8,%rsp
    call kesme253
    addq $8,%rsp
    ret

// Bekleme kaydını SYS koçanı tüketir. Dağıtıcı RAX'ı değiştirmez.
.global kdl_syscall_isle
kdl_syscall_isle:
    ret
.global bekle253
bekle253:
    int $128
    ud2

// AP çerçevesini aynı ayrıcalıkta aç. Yazmaçları değiştirmeden kaydet,
// sonra AP'nin sakladığı gerçek yığın ve dönüş adresiyle geri dön.
.global dilim253
dilim253:
    kaydet
    swapgs
    movq %gs:144,%rsp
    jmp *%gs:152

.global ap253
ap253:
    pushq %rbx
    pushq %rbp
    pushq %r12
    pushq %r13
    pushq %r14
    pushq %r15
    subq $8,%rsp
    movabsq $0x10000001f,%rbx
    movl $32,%ebp
    movl $33,%r12d
    movl $34,%r13d
    movl $35,%r14d
    movl $36,%r15d
    call kxs_smp_gir
    xorl %eax,%eax
    movabsq $0x10000001f,%rcx
    cmpq %rcx,%rbx
    jne 1f
    cmpl $32,%ebp
    jne 1f
    cmpl $33,%r12d
    jne 1f
    cmpl $34,%r13d
    jne 1f
    cmpl $35,%r14d
    jne 1f
    cmpl $36,%r15d
    jne 1f
    incl %eax
1:
    addq $8,%rsp
    popq %r15
    popq %r14
    popq %r13
    popq %r12
    popq %rbp
    popq %rbx
    ret
