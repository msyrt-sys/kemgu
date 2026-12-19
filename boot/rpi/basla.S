.section .text.boot, "ax"
.global _start
_start:
    mov x20, x0
    mrs x21, CurrentEL
    msr daifset, #15
    cmp x21, #8
    b.ne 1f
    mov x1, #(1 << 31)
    msr hcr_el2, x1
    mov x1, #3
    msr cnthctl_el2, x1
    msr cntvoff_el2, xzr
    msr cptr_el2, xzr
    mov x1, #0x800
    movk x1, #0x30d0, lsl #16
    msr sctlr_el1, x1
    mov x1, #0x3c5
    msr spsr_el2, x1
    adr x1, 1f
    msr elr_el2, x1
    eret
1:
    msr spsel, #1
    mov x1, #(3 << 20)
    msr cpacr_el1, x1
    isb
    ldr x1, =__tepe
    mrs x19, mpidr_el1
    and x19, x19, #0xff
    sub x1, x1, x19, lsl #16
    mov sp, x1
    cbz x19, 5f
    /* Her ikincil işlemci kendi EL1 yığınından kimliğini yayımlar. */
    ldr x2, =0x200100
    str x19, [x2, x19, lsl #3]
    dsb sy
    b 4f
5:
    ldr x2, =0x200100
    stp xzr, xzr, [x2]
    stp xzr, xzr, [x2, #16]
    ldr x1, =__bss
    ldr x2, =__son
2:
    cmp x1, x2
    b.hs 3f
    stp xzr, xzr, [x1], #16
    b 2b
3:
    ldr x1, =kdl_dtb_adres
    str x20, [x1]
    mov x0, x20
    lsr x1, x21, #2
    mrs x2, CurrentEL
    lsr x2, x2, #2
    bl rpi_baslat
4:
    wfe
    b 4b

.bss
.balign 16
.global kdl_dtb_adres
kdl_dtb_adres: .skip 8
