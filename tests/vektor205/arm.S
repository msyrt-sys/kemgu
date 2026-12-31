/* Başlangıç kitaplığından önce bütün bitleri genel yazmaçlarla denetle. */
.section .text._start,"ax"
.global _start
_start:
    mov x9, sp
    tst x9, #15
    b.ne hizasiz
    sub sp, sp, #512
    mov x19, #0
    mov x20, #0
    mov x21, #0
    mov x22, #31
    b kontrol
kur:
    adr x19, desen
    @YUKLE@
    mov x20, #(KIM << 22)
    mov x21, #KIM
    msr fpcr, x20
    msr fpsr, x21
    mov x22, #32
    mov x8, #10
    svc #0
    mov x23, x0
    mov x8, #11
    svc #0
    mov x24, x0
    cbz x24, kimlik
tur:
    mov x9, #0x80000
1:  subs x9, x9, #1
    b.ne 1b
    mov x8, #11
    svc #0
    cmp x0, x24
    b.ne kimlik
kontrol:
    @SAKLA@
    mov x9, #0
2:  ldr x10, [sp, x9]
    mov x11, #0
    cbz x19, 3f
    ldr x11, [x19, x9]
3:  cmp x10, x11
    b.ne hata
    add x9, x9, #8
    cmp x9, #512
    b.ne 2b
    mrs x9, fpcr
    cmp x9, x20
    b.ne denetim
    mrs x9, fpsr
    cmp x9, x21
    b.ne denetim
    cbz x19, kur
    mov x8, #10
    svc #0
    sub x9, x0, x23
    cmp x9, #8
    b.lo tur
    mov x22, #0
    b hata
denetim:
    mov x22, #33
    b hata
hizasiz:
    mov x22, #34
    b hata
kimlik:
    mov x22, #35
hata:
    mov x0, x22
    mov x8, #13
    svc #0
    brk #0
.balign 16
desen:
    @DESEN@
