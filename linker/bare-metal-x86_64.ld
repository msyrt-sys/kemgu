/*
 * KEMGU Bare-Metal Linker Script — x86_64 (PVH boot)
 * ==================================================
 *
 * Yük adresi 0x100000 (1 MB) — PVH/multiboot geleneği. QEMU `-kernel` 64-bit
 * ELF'i PVH note ile yükler, pvh_entry (32-bit) çalışır → long mode → main.
 *
 * Bölümler: .note.Xen (PVH note, başta) / .text / .rodata / .data / .bss
 * (sayfa tabloları dahil) / 64KB stack / 28MB heap (frame allocator backing).
 * aarch64 muadili linker/bare-metal-aarch64.ld.
 */

ENTRY(pvh_entry)

SECTIONS
{
    . = 0x100000;            /* 1 MB */

    .note.Xen : ALIGN(4) {
        *(.note.Xen)         /* PVH boot note — yüklü imajın başında olmalı */
    }

    .text : ALIGN(16) {
        *(.text._start)
        *(.text*)
        *(.text.*)
    }

    .rodata : ALIGN(16) {
        __rodata_start = .;      /* D-151: syscall okuma-pointer doğrulama sınırı (arch paritesi) */
        *(.rodata*)
        *(.rodata.*)
        __rodata_end = .;
    }

    .data : ALIGN(16) {
        *(.data*)
        *(.data.*)
    }

    .bss : ALIGN(16) {
        __bss_start = .;
        *(.bss*)
        *(.bss.*)
        *(COMMON)
        __bss_end = .;
    }

    . = ALIGN(16);
    /* [D-1137] 16 KB idi: kabukta 21 KB kullanılıyor, taşan kısım .bss'in sonuna yazıyordu. */
    __stack_alt = .;
    . = . + 0x10000;
    __stack_top = .;

    /* Heap (C1: bölge/dizi tahsisleri) — frame allocator backing. */
    . = ALIGN(4096);
    __heap_start = .;
    /* [D-751] 16 -> 28 MB: kabuk v0 tuş başına ~3 KB'ı küresel bölgede tutuyor (E4k);
     * 16 MB ~5000 tuşta bitiyordu. 28 MB, virtio yedek DMA tabanının (0x02000000,
     * kem_platform.kem) ALTINDA kalan en büyük yuvarlak değer — Makefile Kanıt 7
     * (__heap_end < 0x02000000) bunu her derlemede ölçer. Daha büyüğü DMA haritasını
     * taşımayı ister (ayrı iş). */
    . = . + 0x1BF4000;       /* 28 MB - 48 KB (yığına verildi; __heap_end yerinde kaldı) */
    __heap_end = .;

    /DISCARD/ : {
        *(.comment*)
        *(.eh_frame*)
        *(.note.GNU-stack)
    }
}
