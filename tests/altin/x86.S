/* Yalnız dört aritmetik asm örneği. G/Ç yok, dönüşü QEMU'ya bildir.
 * Bölge içeriğine dokunmazlar. Beklenmeyen kesmede geçerli sonuç verme. */
.text
.global __wrap_main
__wrap_main:
    call __real_main
    outl %eax, $0xf4
    ud2

.global kdl_global_bolge_al, kdl_bolge_olustur, kdl_bolge_serbest
.global kem_heap_kur, kdl_idt_kur
kdl_global_bolge_al:
kdl_bolge_olustur:
kdl_bolge_serbest:
kem_heap_kur:
kdl_idt_kur:
    xor %eax, %eax
    ret

.global kdl_istisna_isle, kdl_kesme_isle, kdl_syscall_isle
kdl_istisna_isle:
kdl_kesme_isle:
kdl_syscall_isle:
    cli
    hlt
    jmp kdl_istisna_isle
