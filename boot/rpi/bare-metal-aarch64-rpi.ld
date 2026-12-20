/* Pi ürün yazılımı ham kernel8.img dosyasını bu adrese kopyalar. */
ENTRY(_start)
SECTIONS {
    . = 0x80000;
    .text : { KEEP(*(.text.boot)) *(.text .text.*) }
    .rodata : { *(.rodata .rodata.*) }
    .data : { *(.data .data.*) }
    .bss (NOLOAD) : ALIGN(16) {
        __bss = .;
        *(.bss .bss.*) *(COMMON)
        . = ALIGN(16);
        __son = .;
    }
    . = ALIGN(4096);
    __yigin = .;
    . += 4 * 0x10000;
    __tepe = .;
    ASSERT(__tepe < 0x200000, "Pi yığınları çalışma alanına taşıyor")
    /DISCARD/ : { *(.comment .eh_frame* .note*) }
}
