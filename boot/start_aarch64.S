/*
 * KEMGU Bare-Metal Boot — ARM64 _start
 * =====================================
 *
 * Linker script (linker/bare-metal-aarch64.ld) ile birlikte kullanılır.
 * Görevler:
 *   1. Yığın işaretçisini (SP) kur — __stack_top sembolü
 *   2. .bss bölümünü sıfırla — __bss_start, __bss_end sembolleri
 *   3. main() çağır
 *   4. main dönerse sonsuz halt döngüsü
 *
 * Tek-çekirdek varsayımı: SMP başlatma yapılmaz; ikinci ve sonraki CPU
 * çekirdekleri (varsa) firmware tarafından henüz uyandırılmamış kabul
 * edilir. (QEMU virt -smp 1 ile çalıştırılır.)
 *
 * Kayıt kullanımı: x0-x3 geçici. x29/x30 ABI gereği prologue/epilogue
 * korur ama _start kalıcı değil; basit JSR + halt yeter.
 */

.section .text._start, "ax"
.global _start
.type _start, %function

/* BSS ve yığın hazır olmadan da kullanılabilen 128 baytlık günlük. */
.macro ARM_ERKEN_KAYIT metin
    adrp    x3, kdl_arm_erken_halka
    add     x3, x3, :lo12:kdl_arm_erken_halka
    ldr     w5, [x3]
    adrp    x4, \metin
    add     x4, x4, :lo12:\metin
.Larm_erken_bayt\@:
    ldrb    w6, [x4], #1
    cbz     w6, .Larm_erken_son\@
    and     w7, w5, #127
    add     x7, x3, x7
    strb    w6, [x7, #8]
    add     w5, w5, #1
    b       .Larm_erken_bayt\@
.Larm_erken_son\@:
    str     w5, [x3]
.endm

_start:
    /* EFI, FDT'ye ek olarak doğrulanmış ESP yuvasını ve sürümünü taşır. */
    adrp    x4, kdl_arm_efi_yuva
    add     x4, x4, :lo12:kdl_arm_efi_yuva
    stp     xzr, xzr, [x4]
    movz    x5, #0x4159
    movk    x5, #0x3142, lsl #16
    cmp     x1, x5
    b.ne    .Larm_fdt
    stp     x2, x3, [x4]
.Larm_fdt:
    /* 0. AH-1: firmware'in X0'da geçirdiği device-tree (FDT) adresini SAKLA.
     * ARM64 Linux boot protokolü (ve QEMU -kernel, ve RPi firmware) çekirdeğe
     * DTB fiziksel adresini X0'da verir. Bu satır eklenene kadar X0 bir sonraki
     * komutta yığın tepesiyle EZİLİYORDU — yani donanımı çalışma zamanında
     * keşfetmek için gereken TEK bilgi geliyor ve çöpe atılıyordu; tüm cihaz
     * adresleri QEMU virt'e sabit-kodlu kalmak zorundaydı.
     * kdl_dtb_adres .data'da (bss DEĞİL) → aşağıdaki .bss temizliği silmez;
     * bu yüzden burada, her şeyden önce yazılabilir. X1 bu noktada serbest. */
    adrp    x1, kdl_dtb_adres
    add     x1, x1, :lo12:kdl_dtb_adres
    str     x0, [x1]
    adrp    x3, kdl_arm_erken_halka
    str     wzr, [x3, :lo12:kdl_arm_erken_halka]
    ARM_ERKEN_KAYIT .Larm_erken_giris

    /* 1. Stack pointer — linker'ın hesapladığı __stack_top */
    adrp    x0, __stack_top
    add     x0, x0, :lo12:__stack_top
    mov     sp, x0

    /* 1b. FP/SIMD trap'ini kapat — clang -O2 C runtime'da 128-bit q-register
     * (örn. 16-baytlık struct move → `ldr q0`) emit eder; trap'liyse senkron
     * exception → vektör tablosu yok → çöküş. Başladığımız EL'e göre doğru
     * register: QEMU virt EL2'de başlatır (CPTR_EL2.TFP); ham EL1 board ise
     * CPACR_EL1.FPEN. İkisini de uygun şekilde ayarla. (Zorunlu bring-up.) */
    mrs     x1, CurrentEL           /* CurrentEL[3:2] = EL; EL2 → 0b1000 = 8 */
    cmp     x1, #8
    b.ne    3f
    mrs     x0, cptr_el2            /* EL2: CPTR_EL2.TFP (bit10) = 0 → trap kapalı */
    bic     x0, x0, #(1 << 10)
    msr     cptr_el2, x0

    /* Tam çekirdek EL1 sayfa tablolarını, VBAR_EL1 ve EL1 zamanlayıcısını
     * kullanır. EL2'de kalırsak SCTLR_EL1 bu çekirdeğin erişimlerini yönetmez. */
    mov     x0, #(1 << 31)         /* HCR.RW: EL1 AArch64, aşama 2 kapalı */
    msr     hcr_el2, x0
    msr     vttbr_el2, xzr
    mov     x0, #3                  /* EL1 fiziksel sayaç ve zamanlayıcı erişimi */
    msr     cnthctl_el2, x0
    msr     cntvoff_el2, xzr
    movz    x0, #0x0800
    movk    x0, #0x30d0, lsl #16    /* EL1 RES1 başlangıcı; M, C, I kapalı */
    msr     sctlr_el1, x0
    mrs     x0, id_aa64pfr0_el1
    ubfx    x0, x0, #24, #4
    cbz     x0, 2f
    mrs     x0, S3_4_C12_C9_5       /* ICC_SRE_EL2, GIC sistem arayüzü varsa */
    orr     x0, x0, #1              /* SRE */
    orr     x0, x0, #8              /* Enable */
    msr     S3_4_C12_C9_5, x0
2:
    mov     x0, sp
    msr     sp_el1, x0
    mov     x0, #0x3c5              /* EL1h, DAIF maskeli */
    msr     spsr_el2, x0
    adr     x0, 3f
    msr     elr_el2, x0
    isb
    eret
3:
    mov     x0, #(3 << 20)          /* EL1: CPACR_EL1.FPEN = 0b11 (bit[21:20]) */
    msr     cpacr_el1, x0
    isb

    /* 1c. Exception vektör tablosu kur (VBAR) — C3a. Aksi halde fault → 0x0
     * (vektör yok) → sessiz çöküş; kurulduğunda kdl_istisna_isle "ISTISNA" basar.
     * EL'e göre VBAR_EL2 (QEMU virt) veya VBAR_EL1 (ham board). */
    adrp    x0, kdl_vektor_tablosu
    add     x0, x0, :lo12:kdl_vektor_tablosu
    mrs     x1, CurrentEL
    cmp     x1, #8
    b.ne    4f
    msr     vbar_el2, x0
    b       5f
4:
    msr     vbar_el1, x0
5:
    isb

    /* 2. .bss bölümünü sıfırla */
    adrp    x0, __bss_start
    add     x0, x0, :lo12:__bss_start
    adrp    x1, __bss_end
    add     x1, x1, :lo12:__bss_end
1:
    cmp     x0, x1
    b.hs    2f                  /* x0 >= x1 ise bitir */
    str     xzr, [x0], #8       /* *x0 = 0; x0 += 8 */
    b       1b
2:
    ARM_ERKEN_KAYIT .Larm_erken_bellek

    /* 2b. MMU'yu aç (C8a) — identity map, RAM Normal-WB cacheable. SIMD + cache
     * + sanal-bellek/process-izolasyon temeli. main MMU-on koşar. */
    bl      kdl_mmu_kur
    ARM_ERKEN_KAYIT .Larm_erken_mmu

    /* 2c. K1 (D-260): allocator heap penceresini kur — main'in İLK malloc'undan
     * ÖNCE (her .kem fn prologue'u kdl_bolge_olustur→malloc çağırır). kem_heap_kur
     * çıplak (region-prologue'suz) → malloc TETİKLEMEZ, taban-öncesi çağrı güvenli.
     * C-malloc kernel'lerinde weak no-op (lazy kdl_heap_init yeterli); kem_os'ta
     * kem_heap.o'daki saf-.kem STRONG @kem_heap_kur override eder → kem_bump=__heap_start. */
    adrp    x0, __heap_start
    add     x0, x0, :lo12:__heap_start
    adrp    x1, __heap_end
    add     x1, x1, :lo12:__heap_end
    bl      kem_heap_kur
    ARM_ERKEN_KAYIT .Larm_erken_heap

    /* 3. main() çağır — ABI gereği X0 dönüşü */
    bl      main

    /* 4. main dönerse halt — interrupt + restart olmadan sonsuz dön */
.global _halt
_halt:
    wfe                         /* event bekle, low-power spin */
    b       _halt

.size _start, . - _start

.pushsection .rodata.kdl_arm_erken, "a"
.Larm_erken_giris:  .asciz "ERKEN_ASAMA ARM GIRIS\n"
.Larm_erken_bellek: .asciz "ERKEN_ASAMA ARM BELLEK\n"
.Larm_erken_mmu:    .asciz "ERKEN_ASAMA ARM MMU\n"
.Larm_erken_heap:   .asciz "ERKEN_ASAMA ARM HEAP\n"
.popsection
.pushsection .data.kdl_arm_erken, "aw"
.balign 8
.global kdl_arm_erken_halka
.type kdl_arm_erken_halka, %object
kdl_arm_erken_halka:
    .long 0, 0
    .space 128
.size kdl_arm_erken_halka, . - kdl_arm_erken_halka
.popsection

/* === Exception vektör tablosu (C3a) ===
 * ARMv8: 16 giriş × 0x80 bayt, 2KB-hizalı (VBAR gereği). 4 grup (Cur-SP0,
 * Cur-SPx, Lower-a64, Lower-a32) × 4 tip (sync/IRQ/FIQ/SError). Her giriş tipi
 * x0'a koyup ortak işleyiciye dallanır. IRQ (tip 5/9/...) C3b'de ayrılacak;
 * şimdilik hepsi istisna-işleyiciye (yazdır+halt) gider. */
.section .text
.balign 0x800
.global kdl_vektor_tablosu
kdl_vektor_tablosu:
/* D-121/D-122: EXC vektör stub'u da x0'ı bozmamalı. SVC'de x0 = syscall arg0;
 * eski `mov x0,#\tip` onu (vektör-indeksiyle) yok ediyordu → userspace syscall
 * argümanları kaybolurdu. Doğrudan dallan; kdl_exc_ortak fault-yolu için "tip"i
 * ESR.EC'den türetir (kdl_istisna_isle'a x9=EC geçer), SVC-yolu x0'ı korur. */
.macro VEKTOR_EXC tip
    .balign 0x80
    b       kdl_exc_ortak
.endm
/* C7b/D-121 KRİTİK: IRQ vektör stub'u x0'ı KESİNLİKLE bozmamalı. kdl_irq_ortak
 * trap-frame'i kaydetmeden ÖNCE çalışır ve kesilen görevin x0'ı henüz kaydedilmedi.
 * Eski `mov x0,#\tip` (tip = vektör indeksi, ör. Cur-EL-SPx IRQ=5) preempt edilen
 * görevin canlı x0'ını yok ediyordu → görev x0=5 ile sürüyor → ham-pointer'lı kod
 * (ör. kanal `gonder` spin'i) çöküyordu. kdl_irq_ortak tip'i KULLANMAZ (IRQ id'yi
 * GICC_IAR'dan okur, x0'ı `mov x0,sp` ile ezer) → tip gereksiz. Doğrudan dallan. */
.macro VEKTOR_IRQ tip
    .balign 0x80
    b       kdl_irq_ortak
.endm
    VEKTOR_EXC 0    /* 0x000 Cur EL SP0   : sync   */
    VEKTOR_IRQ 1    /* 0x080              : IRQ    */
    VEKTOR_EXC 2    /* 0x100              : FIQ    */
    VEKTOR_EXC 3    /* 0x180              : SError */
    VEKTOR_EXC 4    /* 0x200 Cur EL SPx   : sync   */
    VEKTOR_IRQ 5    /* 0x280              : IRQ  ← timer buraya */
    VEKTOR_EXC 6    /* 0x300              : FIQ    */
    VEKTOR_EXC 7    /* 0x380              : SError */
    VEKTOR_EXC 8    /* 0x400 Lower EL a64 : sync   */
    VEKTOR_IRQ 9    /* 0x480              : IRQ    */
    VEKTOR_EXC 10   /* 0x500              : FIQ    */
    VEKTOR_EXC 11   /* 0x580              : SError */
    VEKTOR_EXC 12   /* 0x600 Lower EL a32 : sync   */
    VEKTOR_IRQ 13   /* 0x680              : IRQ    */
    VEKTOR_EXC 14   /* 0x700              : FIQ    */
    VEKTOR_EXC 15   /* 0x780              : SError */

/* Ortak istisna işleyici: ESR/ELR oku (current EL'e göre — QEMU virt EL1'de
 * koşar; ham board EL2 olabilir), C işleyiciye geç (yazdır + halt).
 * KRİTİK: yanlış-EL sistem register'ı (esr_el2 @ EL1) UNDEF → işleyici kendini
 * sonsuz fault'lar. Bu yüzden EL-duyarlı. */
/* D-126 KRİTİK: FRAME'İ ÖNCE KAYDET, SONRA ESR oku/dispatch et. Eski sıra (önce
 * ESR oku → x1/x2/x3/x9 klobber → sonra kdl_svc_ortak frame kaydet) SVC çağıranın
 * x1/x2/x3/x9'unu YOK EDİYORDU: kdl_exc_ortak EC'yi x9'a yazıyor (`lsr x9,x1,#26`;
 * SVC için EC=0x15), kaydetmeden önce → syscall ABI register-şeffaf DEĞİLDİ (canlı
 * pointer x9'da hayatta kalamaz; çok-argümanlı syscall x1'i kaybederdi). Şimdi frame
 * PRISTINE kaydedilir → tüm çağıran register'ları korunur (yalnız x0=dönüş değişir). */
/* Genel çerçevenin altındaki 528 bayt aynı göreve aittir. x9 ve x10
 * çağrı öncesinde genel çerçevede saklıdır. x0 dönüş değerini koru. */
.macro FP_SAKLA
    sub sp, sp, #528
    stp q0, q1, [sp, #0]
    stp q2, q3, [sp, #32]
    stp q4, q5, [sp, #64]
    stp q6, q7, [sp, #96]
    stp q8, q9, [sp, #128]
    stp q10, q11, [sp, #160]
    stp q12, q13, [sp, #192]
    stp q14, q15, [sp, #224]
    stp q16, q17, [sp, #256]
    stp q18, q19, [sp, #288]
    stp q20, q21, [sp, #320]
    stp q22, q23, [sp, #352]
    stp q24, q25, [sp, #384]
    stp q26, q27, [sp, #416]
    stp q28, q29, [sp, #448]
    stp q30, q31, [sp, #480]
    mrs x9, fpsr
    mrs x10, fpcr
    str x9, [sp, #512]
    str x10, [sp, #520]
    msr fpcr, xzr
    msr fpsr, xzr
.endm
.macro FP_GERI
    ldr x9, [sp, #512]
    ldr x10, [sp, #520]
    msr fpsr, x9
    msr fpcr, x10
    ldp q0, q1, [sp, #0]
    ldp q2, q3, [sp, #32]
    ldp q4, q5, [sp, #64]
    ldp q6, q7, [sp, #96]
    ldp q8, q9, [sp, #128]
    ldp q10, q11, [sp, #160]
    ldp q12, q13, [sp, #192]
    ldp q14, q15, [sp, #224]
    ldp q16, q17, [sp, #256]
    ldp q18, q19, [sp, #288]
    ldp q20, q21, [sp, #320]
    ldp q22, q23, [sp, #352]
    ldp q24, q25, [sp, #384]
    ldp q26, q27, [sp, #416]
    ldp q28, q29, [sp, #448]
    ldp q30, q31, [sp, #480]
    add sp, sp, #528
.endm

kdl_exc_ortak:
    sub     sp, sp, #(16*10)
    stp     x0, x1,   [sp, #16*0]
    stp     x2, x3,   [sp, #16*1]
    stp     x4, x5,   [sp, #16*2]
    stp     x6, x7,   [sp, #16*3]
    stp     x8, x9,   [sp, #16*4]
    stp     x10, x11, [sp, #16*5]
    stp     x12, x13, [sp, #16*6]
    stp     x14, x15, [sp, #16*7]
    stp     x16, x17, [sp, #16*8]
    stp     x18, x30, [sp, #16*9]

    /* ESR/ELR oku (EL-duyarlı — QEMU virt EL1; ham board EL2). Frame kaydedildi →
     * x1/x2/x3/x9 klobber artık güvenli (orijinaller yığında). */
    mrs     x3, CurrentEL
    cmp     x3, #8
    b.ne    7f
    mrs     x1, esr_el2         /* EL2 */
    mrs     x2, elr_el2
    b       8f
7:
    mrs     x1, esr_el1         /* EL1 (QEMU virt) */
    mrs     x2, elr_el1
8:
    lsr     x9, x1, #26         /* EC = ESR[31:26] */
    cmp     x9, #0x15           /* SVC (aarch64 same-EL) → sistem çağrısı (C6) */
    b.eq    9f
    /* --- Fault (PART 1b / C8c): KONTROLLÜ KURTARMA. kdl_fault_bekleniyor set ise
     * FAR yakala + faulting instr'ı ATLA (ELR+4) + frame restore + eret → OS DEVAM.
     * Bayrak yoksa → yazdır + halt (eski davranış). x1=ESR, x2=ELR(EL-correct), x9=EC.
     * Saf asm (bl YOK) → EL-correct x1/x2 klobber edilmez. --- */
    adrp    x3, kdl_fault_bekleniyor
    add     x3, x3, :lo12:kdl_fault_bekleniyor
    ldr     x4, [x3]
    cbz     x4, 6f              /* beklenmiyor → normal fault (halt) */
    /* Kurtar: FAR yakala (EL-duyarlı) → kdl_fault_yakalanan. */
    mrs     x5, CurrentEL
    cmp     x5, #8
    b.ne    16f
    mrs     x7, far_el2
    b       17f
16:
    mrs     x7, far_el1
17:
    adrp    x6, kdl_fault_yakalanan
    add     x6, x6, :lo12:kdl_fault_yakalanan
    str     x7, [x6]            /* kdl_fault_yakalanan = FAR */
    str     xzr, [x3]           /* kdl_fault_bekleniyor = 0 */
    add     x2, x2, #4          /* faulting instr'ı atla (ELR += 4) */
    mrs     x5, CurrentEL
    cmp     x5, #8
    b.ne    18f
    msr     elr_el2, x2
    b       19f
18:
    msr     elr_el1, x2
19:
    /* frame restore (SVC yolu ile aynı) + eret → kesilen kod bir-sonraki instr'dan sürer */
    ldp     x0, x1,   [sp, #16*0]
    ldp     x2, x3,   [sp, #16*1]
    ldp     x4, x5,   [sp, #16*2]
    ldp     x6, x7,   [sp, #16*3]
    ldp     x8, x9,   [sp, #16*4]
    ldp     x10, x11, [sp, #16*5]
    ldp     x12, x13, [sp, #16*6]
    ldp     x14, x15, [sp, #16*7]
    ldp     x16, x17, [sp, #16*8]
    ldp     x18, x30, [sp, #16*9]
    add     sp, sp, #(16*10)
    eret
6:
    /* --- PART 3(c): EL0 izolasyon-ihlali mi? Fault EL0'dan geldiyse (SPSR.M[3:2]=0)
     * → ihlal eden SÜRECİ ÖLDÜR + OS DEVAM (gerçek process izolasyonu). EL1 fault ise
     * → teşhis + halt (eski). Kernel EL1'de → spsr/far/elr_el1. --- */
    mrs     x5, spsr_el1
    ubfx    x6, x5, #2, #2      /* SPSR.M[3:2] = kaynak istisna-öncesi EL */
    cbnz    x6, 21f             /* kaynak EL != 0 → EL1 fault → halt (normal) */
    /* EL0 fault. OPT-IN: kdl_el0_kill_aktif set DEĞİLSE eski davranış (halt/ISTISNA) —
     * mevcut EL0 demoları REGRESSION YAŞAMAZ. Set ise → süreç-öldürme (entegre çekirdek). */
    adrp    x5, kdl_el0_kill_aktif
    add     x5, x5, :lo12:kdl_el0_kill_aktif
    ldr     x6, [x5]
    cbz     x6, 21f             /* kill kapalı → halt (eski ISTISNA davranışı) */
    /* EL0 fault + kill AÇIK = izolasyon ihlali: FAR'ı arg0'a al, öldür-işleyiciyi çağır. */
    mrs     x0, far_el1
    FP_SAKLA
    bl      kdl_el0_izolasyon_isle   /* rapor + kdl_gorev_bitir (görevi ölü işaretle) */
    FP_GERI
    /* Faulting instr'ı atla + frame restore + eret → ölü EL0 görev kısa sürer,
     * sonraki timer-IRQ'da scheduler onu ATLAR → OS (kabuk + diğer görevler) devam. */
    mrs     x2, elr_el1
    add     x2, x2, #4
    msr     elr_el1, x2
    ldp     x0, x1,   [sp, #16*0]
    ldp     x2, x3,   [sp, #16*1]
    ldp     x4, x5,   [sp, #16*2]
    ldp     x6, x7,   [sp, #16*3]
    ldp     x8, x9,   [sp, #16*4]
    ldp     x10, x11, [sp, #16*5]
    ldp     x12, x13, [sp, #16*6]
    ldp     x14, x15, [sp, #16*7]
    ldp     x16, x17, [sp, #16*8]
    ldp     x18, x30, [sp, #16*9]
    add     sp, sp, #(16*10)
    eret
21:
    /* --- EL1 fault (kaynak EL != 0): kurtarma yok → teşhis + halt. tip=EC(x9→x0). --- */
    mov     x0, x9
    bl      kdl_istisna_isle    /* noreturn (yazdır + halt) */
    b       21b                 /* güvenlik: noreturn ihlal edilirse geri dön */
9:
    /* --- SVC: frame kaydedildi; dispatch. num/arg SAKLANANDAN oku (canlı reg
     * ESR-okuma sırasında klobber edilmiş olabilir → yığından pristine al). --- */
    ldr     x1, [sp, #16*0]     /* arg0 = saklanan x0 (2. C param) */
    ldr     x2, [sp, #8]        /* arg1 = saklanan x1 (3. C param) — D-131 2-arg syscall */
    ldr     x0, [sp, #16*4]     /* num  = saklanan x8 (offset 16*4 = x8 slotu; 1. C param) */
    FP_SAKLA
    bl      kdl_syscall_isle    /* (num, arg0, arg1) → dönüş x0 */
    FP_GERI
    str     x0, [sp, #16*0]     /* dönüş değeri → saklanan x0 slotu (EL0 x0'da alır) */

    ldp     x0, x1,   [sp, #16*0]
    ldp     x2, x3,   [sp, #16*1]
    ldp     x4, x5,   [sp, #16*2]
    ldp     x6, x7,   [sp, #16*3]
    ldp     x8, x9,   [sp, #16*4]
    ldp     x10, x11, [sp, #16*5]
    ldp     x12, x13, [sp, #16*6]
    ldp     x14, x15, [sp, #16*7]
    ldp     x16, x17, [sp, #16*8]
    ldp     x18, x30, [sp, #16*9]
    add     sp, sp, #(16*10)
    eret

/* === IRQ işleyici (C3b) — bağlamı kaydet, GICC_IAR oku, dispatch, EOIR, eret ===
 * İstisnadan farkı: KURTARILIR (eret) → kesilen koda dönülür, caller-saved
 * register'lar korunur. C kdl_kesme_isle x0-x18,x30 clobber eder; x19-x29
 * callee-saved (C korur), kaydetmeye gerek yok. */
/* C7b: FULL trap frame (x0-x30 + ELR + SPSR = 272 bayt) kaydet → kdl_irq_isle
 * (IAR/tik/EOI + preempt) DEVAM SP'sini döner → SP swap (preempt'te sonraki
 * görevin trap-frame'i) → restore → eret. Preempt kapalıysa SP aynı → eski
 * davranış (timer testi nötr). Görev trap-frame'i: x30@240, ELR@248, SPSR@256. */
kdl_irq_ortak:
    sub     sp, sp, #272
    stp     x0, x1,   [sp, #16*0]
    stp     x2, x3,   [sp, #16*1]
    stp     x4, x5,   [sp, #16*2]
    stp     x6, x7,   [sp, #16*3]
    stp     x8, x9,   [sp, #16*4]
    stp     x10, x11, [sp, #16*5]
    stp     x12, x13, [sp, #16*6]
    stp     x14, x15, [sp, #16*7]
    stp     x16, x17, [sp, #16*8]
    stp     x18, x19, [sp, #16*9]
    stp     x20, x21, [sp, #16*10]
    stp     x22, x23, [sp, #16*11]
    stp     x24, x25, [sp, #16*12]
    stp     x26, x27, [sp, #16*13]
    stp     x28, x29, [sp, #16*14]
    mrs     x9, elr_el1
    mrs     x10, spsr_el1
    stp     x30, x9,  [sp, #16*15]    /* x30 @240, ELR @248 */
    str     x10,      [sp, #256]      /* SPSR @256 */
    mrs     x11, sp_el0              /* D-125: EL0 görev banked user-SP'si */
    str     x11,      [sp, #264]      /* SP_EL0 @264 (EL1 görevde kullanılmaz — zararsız) */

    mov     x0, sp                   /* arg0 = trap-frame ptr */
    FP_SAKLA
    bl      kdl_irq_isle             /* devam SP'si → x0 (preempt veya aynı) */
    sub     sp, x0, #528
    FP_GERI

    ldr     x10,      [sp, #256]      /* SPSR */
    ldp     x30, x9,  [sp, #16*15]    /* x30, ELR */
    msr     spsr_el1, x10
    msr     elr_el1,  x9
    ldr     x9,       [sp, #264]      /* D-125: SP_EL0 (EL0 görev user-SP restore) */
    msr     sp_el0,   x9             /* x9 aşağıda ldp ile yeniden yüklenir — scratch */
    ldp     x0, x1,   [sp, #16*0]
    ldp     x2, x3,   [sp, #16*1]
    ldp     x4, x5,   [sp, #16*2]
    ldp     x6, x7,   [sp, #16*3]
    ldp     x8, x9,   [sp, #16*4]
    ldp     x10, x11, [sp, #16*5]
    ldp     x12, x13, [sp, #16*6]
    ldp     x14, x15, [sp, #16*7]
    ldp     x16, x17, [sp, #16*8]
    ldp     x18, x19, [sp, #16*9]
    ldp     x20, x21, [sp, #16*10]
    ldp     x22, x23, [sp, #16*11]
    ldp     x24, x25, [sp, #16*12]
    ldp     x26, x27, [sp, #16*13]
    ldp     x28, x29, [sp, #16*14]
    add     sp, sp, #272
    eret

/* === Cooperative bağlam-değiştirme (C7a) — kdl_baglam_degis(x0=eski, x1=yeni) ===
 * Callee-saved (x19-x28, x29, x30) + sp kaydet/yükle. ret → yeni görev kaldığı
 * yerden sürer. TCB: [0..9]=x19-x28, [10]=x29, [11]=x30, [12]=sp (×8 bayt). */
.global kdl_baglam_degis
kdl_baglam_degis:
    stp     x19, x20, [x0, #0]
    stp     x21, x22, [x0, #16]
    stp     x23, x24, [x0, #32]
    stp     x25, x26, [x0, #48]
    stp     x27, x28, [x0, #64]
    stp     x29, x30, [x0, #80]
    mov     x2, sp
    str     x2, [x0, #96]

    ldp     x19, x20, [x1, #0]
    ldp     x21, x22, [x1, #16]
    ldp     x23, x24, [x1, #32]
    ldp     x25, x26, [x1, #48]
    ldp     x27, x28, [x1, #64]
    ldp     x29, x30, [x1, #80]
    ldr     x2, [x1, #96]
    mov     sp, x2
    ret

/* === EL0'a düş + kullanıcı kodu çalıştır (D2) — kdl_el0_calistir(x0=fn, x1=sp) ===
 * SP_EL0 = EL0 yığını, ELR_EL1 = fn, SPSR_EL1 = EL0t (M[3:0]=0; DAIF maskeli).
 * eret → EL0. fn yalnız SVC ile EL1'e geçebilir (device + kernel sayfaları
 * EL1-only → doğrudan erişim permission-fault). Privilege sınırı. */
.global kdl_el0_calistir
kdl_el0_calistir:
    msr     sp_el0, x1
    msr     elr_el1, x0
    mov     x2, #0x3C0          /* SPSR: M=EL0t, DAIF=1111 (IRQ maskeli) */
    msr     spsr_el1, x2
    eret

/* === ZERO-C B3 (D-285): fault-recovery + izolasyon scratch (.S-data) ===
 * Öncesinde C kdl_kesme.c'de (volatile uint64_t) tanımlıydı. kem_os artık kesme.c'yi
 * HİÇ link'lemiyor (B1/B2 tüm fonksiyonları .kem'e taşıdı) → bu 3 global de indirgenemez
 * .S substrat'ına taşındı (Law-4: asm-data, C-DEĞİL). Diğer kernel'ler kdl_kesme.c'yi
 * WEAK tanımlarıyla linklemeye devam eder — .S strong kazanır (çift-sembol yok, aynı
 * ad/tip/başlangıç-değer → davranış AYNI). .kem (kem_mmu.kem) inline-asm (adrp/add) ile
 * isim üzerinden erişir — kaynağın C mi .S mi olduğu .kem'den GÖRÜNMEZ (link-time çözüm). */
.data
.align 3
.global kdl_fault_bekleniyor
kdl_fault_bekleniyor:
    .quad 0
.global kdl_fault_yakalanan
kdl_fault_yakalanan:
    .quad 0
.global kdl_el0_kill_aktif
kdl_el0_kill_aktif:
    .quad 0
/* AH-1: firmware'in X0'da geçirdiği FDT (device-tree) fiziksel adresi.
 * _start'ın İLK işi burayı yazmaktır. 0 = firmware DTB vermedi (ya da bu
 * platform vermiyor) → keşif yapılamaz, sabit adreslere düşülür. */
.global kdl_dtb_adres
kdl_dtb_adres:
    .quad 0
.global kdl_arm_efi_yuva
kdl_arm_efi_yuva:
    .quad 0, 0

/* PSCI CPU_ON bağlamı x0'da çekirdek kaydıdır. Yığın ve öteleme tabloları
 * BSP'de hazırlanmıştır. Bu giriş .bss temizlemez ve heap'i başlatmaz. */
.section .text.kem_arm_ikincil, "ax"
.balign 16
.global kem_arm_ikincil
.type kem_arm_ikincil, %function
kem_arm_ikincil:
    msr     daifset, #15
    mov     x19, x0
    add     x1, x19, #56
    ldar    x2, [x1]
    cbz     x2, .Larm_ap_dur
    ldr     x2, [x19, #16]
    /* Atanan aralık BSP yığınıyla çakışıyorsa SP henüz kurulmadan dur. */
    tst     x2, #15
    b.ne    .Larm_ap_dur
    adrp    x3, __stack_top
    add     x3, x3, :lo12:__stack_top
    adrp    x4, __stack_alt
    add     x4, x4, :lo12:__stack_alt
    cmp     x2, x4
    b.ls    .Larm_ap_yigin
    sub     x4, x2, #16384
    cmp     x4, x3
    b.lo    .Larm_ap_dur
.Larm_ap_yigin:
    mov     sp, x2
    msr     tpidr_el1, x19
    adrp    x1, kdl_vektor_tablosu
    add     x1, x1, :lo12:kdl_vektor_tablosu
    msr     vbar_el1, x1
    mrs     x1, cpacr_el1
    orr     x1, x1, #(3 << 20)
    msr     cpacr_el1, x1
    ldp     x1, x2, [x19, #24]
    msr     mair_el1, x1
    msr     tcr_el1, x2
    ldr     x1, [x19, #40]
    msr     ttbr0_el1, x1
    dsb     ish
    isb
    tlbi    vmalle1
    dsb     ish
    isb
    ldr     x1, [x19, #48]
    msr     sctlr_el1, x1
    isb
    mov     x0, x19
    bl      kem_arm_ap
.Larm_ap_dur:
    wfe
    b       .Larm_ap_dur
.size kem_arm_ikincil, .-kem_arm_ikincil

/* Aynı başlangıç nesnesini kullanan tek çekirdekli eski imajlar için. */
.weak kem_arm_ap
kem_arm_ap:
    ret

/* SMP EL0 süreçleri için ayrı vektörler. Çekirdek dönüş bağlamı her dilimin
 * kendi EL1 yığınındadır. Süreç çerçevesi x0..30, ELR/SPSR/SP_EL0, q0..31,
 * FPCR/FPSR içerir; süreç başka CPU'ya aktarılmadan önce tamamı kaydedilir. */
.section .text.kap_vektor, "ax"
.balign 2048
kap_vektor:
    b kdl_exc_ortak
    .balign 128
    b kdl_irq_ortak
    .balign 128
    b kdl_exc_ortak
    .balign 128
    b kdl_exc_ortak
    .balign 128
    b kah_es
    .balign 128
    b kdl_irq_ortak
    .balign 128
    b kdl_exc_ortak
    .balign 128
    b kdl_exc_ortak
    .balign 128
    b kap_es_sync
    .balign 128
    b kap_es_irq
    .balign 128
    b kdl_exc_ortak
    .balign 128
    b kdl_exc_ortak
    .balign 128
    b kdl_exc_ortak
    .balign 128
    b kdl_irq_ortak
    .balign 128
    b kdl_exc_ortak
    .balign 128
    b kdl_exc_ortak
    .balign 128

.global kap_el0_gir
kap_el0_gir:
    /* x0 süreç çerçevesi, x1 TTBR0, x2 süreç kaydı. */
    mrs x3, daif
    msr daifset, #15
    sub sp, sp, #208
    stp x19, x20, [sp, #0]
    stp x21, x22, [sp, #16]
    stp x23, x24, [sp, #32]
    stp x25, x26, [sp, #48]
    stp x27, x28, [sp, #64]
    stp x29, x30, [sp, #80]
    stp d8, d9, [sp, #96]
    stp d10, d11, [sp, #112]
    stp d12, d13, [sp, #128]
    stp d14, d15, [sp, #144]

    mrs x4, ttbr0_el1
    mrs x5, vbar_el1
    mrs x6, fpcr
    mrs x7, fpsr
    mrs x8, sp_el0
    stp x3, x4, [sp, #160]
    stp x5, x6, [sp, #176]
    stp x7, x8, [sp, #192]
    mov x3, sp
    add x4, x0, #800
    stp x3, x2, [x4]
    mov sp, x0
    adrp x5, kap_vektor
    add x5, x5, :lo12:kap_vektor
    msr vbar_el1, x5
    dsb ishst
    msr ttbr0_el1, x1
    isb
    b kap_es_yukle

.macro KAP_KAYDET tur
    sub sp, sp, #800
    stp x0, x1, [sp, #0]
    stp x2, x3, [sp, #16]
    stp x4, x5, [sp, #32]
    stp x6, x7, [sp, #48]
    stp x8, x9, [sp, #64]
    stp x10, x11, [sp, #80]
    stp x12, x13, [sp, #96]
    stp x14, x15, [sp, #112]
    stp x16, x17, [sp, #128]
    stp x18, x19, [sp, #144]
    stp x20, x21, [sp, #160]
    stp x22, x23, [sp, #176]
    stp x24, x25, [sp, #192]
    stp x26, x27, [sp, #208]
    stp x28, x29, [sp, #224]

    mrs x9, elr_el1
    mrs x10, spsr_el1
    mrs x11, sp_el0
    stp x30, x9, [sp, #240]
    stp x10, x11, [sp, #256]
    stp q0, q1, [sp, #272]
    stp q2, q3, [sp, #304]
    stp q4, q5, [sp, #336]
    stp q6, q7, [sp, #368]
    stp q8, q9, [sp, #400]
    stp q10, q11, [sp, #432]
    stp q12, q13, [sp, #464]
    stp q14, q15, [sp, #496]
    stp q16, q17, [sp, #528]
    stp q18, q19, [sp, #560]
    stp q20, q21, [sp, #592]
    stp q22, q23, [sp, #624]
    stp q24, q25, [sp, #656]
    stp q26, q27, [sp, #688]
    stp q28, q29, [sp, #720]
    stp q30, q31, [sp, #752]

    mrs x9, fpcr
    mrs x10, fpsr
    str x9, [sp, #784]
    str x10, [sp, #792]
    /* Kullanıcının yuvarlama kipi ve birikmiş bayrakları EL1'e taşınmasın. */
    msr fpcr, xzr
    msr fpsr, xzr
    mov x0, sp
    ldr x1, [sp, #808]
    mov x2, #\tur
    bl kap_istisna
    cbz x0, kap_es_yukle
    ldr x1, [sp, #800]
    mov sp, x1
    b kap_el1_geri
.endm

kap_es_sync:
    KAP_KAYDET 0
kap_es_irq:
    KAP_KAYDET 1
kap_es_yukle:
    ldr x9, [sp, #784]
    ldr x10, [sp, #792]
    msr fpcr, x9
    msr fpsr, x10
    ldp q0, q1, [sp, #272]
    ldp q2, q3, [sp, #304]
    ldp q4, q5, [sp, #336]
    ldp q6, q7, [sp, #368]
    ldp q8, q9, [sp, #400]
    ldp q10, q11, [sp, #432]
    ldp q12, q13, [sp, #464]
    ldp q14, q15, [sp, #496]
    ldp q16, q17, [sp, #528]
    ldp q18, q19, [sp, #560]
    ldp q20, q21, [sp, #592]
    ldp q22, q23, [sp, #624]
    ldp q24, q25, [sp, #656]
    ldp q26, q27, [sp, #688]
    ldp q28, q29, [sp, #720]
    ldp q30, q31, [sp, #752]

    ldp x30, x9, [sp, #240]
    ldp x10, x11, [sp, #256]
    msr elr_el1, x9
    msr spsr_el1, x10
    msr sp_el0, x11
    ldp x0, x1, [sp, #0]
    ldp x2, x3, [sp, #16]
    ldp x4, x5, [sp, #32]
    ldp x6, x7, [sp, #48]
    ldp x8, x9, [sp, #64]
    ldp x10, x11, [sp, #80]
    ldp x12, x13, [sp, #96]
    ldp x14, x15, [sp, #112]
    ldp x16, x17, [sp, #128]
    ldp x18, x19, [sp, #144]
    ldp x20, x21, [sp, #160]
    ldp x22, x23, [sp, #176]
    ldp x24, x25, [sp, #192]
    ldp x26, x27, [sp, #208]
    ldp x28, x29, [sp, #224]
    add sp, sp, #800
    eret
kap_el1_geri:
    ldp x19, x20, [sp, #0]
    ldp x21, x22, [sp, #16]
    ldp x23, x24, [sp, #32]
    ldp x25, x26, [sp, #48]
    ldp x27, x28, [sp, #64]
    ldp x29, x30, [sp, #80]
    ldp d8, d9, [sp, #96]
    ldp d10, d11, [sp, #112]
    ldp d12, d13, [sp, #128]
    ldp d14, d15, [sp, #144]

    ldp x3, x4, [sp, #160]
    ldp x5, x6, [sp, #176]
    ldp x7, x8, [sp, #192]
    msr ttbr0_el1, x4
    msr vbar_el1, x5
    isb
    msr fpcr, x6
    msr fpsr, x7
    msr sp_el0, x8
    add sp, sp, #208
    msr daif, x3
    ret
.weak kap_istisna

/* Her çekirdeğin EL1 eşzamanlı istisnası kendi acil yığınına geçer.
 * TPIDRRO yalnız ilk yazmacı geçici saklar; EL0'a dönüşten önce temizlenir. */
.section .bss.kah_bsp, "aw", %nobits
.balign 64
.global kah_bsp_kaydi
kah_bsp_kaydi:
    .skip 512 + 16384
.pushsection .bss, "aw", %nobits
.balign 8
.global kdl_profil_tablo
kdl_profil_tablo:
    .skip 8 * (2 + 4096)
.popsection
.section .text.kah_vektor, "ax"
.balign 2048
.global kah_vektor
kah_vektor:
.macro KAH_DORT es
    b \es
    .balign 128
    b kdl_irq_ortak
    .balign 128
    b kdl_exc_ortak
    .balign 128
    b kdl_exc_ortak
    .balign 128
.endm
    KAH_DORT kah_es
    KAH_DORT kah_es
    KAH_DORT kdl_exc_ortak
    KAH_DORT kdl_exc_ortak
kah_es:
    msr tpidrro_el0, x9
    mrs x9, tpidr_el1
    ldr x9, [x9, #496]
    stp x10, x11, [x9, #64]
    mrs x10, tpidrro_el0
    msr tpidrro_el0, xzr
    str x10, [x9, #80]
    mov x10, sp
    str x10, [x9]
    add x10, x9, #4, lsl #12
    sub sp, x10, #64
    mov x10, sp
    str x10, [x9, #8]
    mrs x10, esr_el1
    mrs x11, mpidr_el1
    stp x10, x11, [x9, #16]
    lsr x11, x10, #26
    cmp x11, #60
    b.ne 2f
    and x10, x10, #0xffff
    mov x11, #0x1916
    cmp x10, x11
    b.ne 3f
    ldr x10, [x9, #32]
    add x10, x10, #1
    str x10, [x9, #32]
    mrs x10, elr_el1
    add x10, x10, #4
    msr elr_el1, x10
    ldr x10, [x9]
    mov sp, x10
    ldp x10, x11, [x9, #64]
    ldr x9, [x9, #80]
    eret
2:  adrp x10, kdl_fault_bekleniyor
    ldr x10, [x10, :lo12:kdl_fault_bekleniyor]
    cbz x10, 3f
    ldr x10, [x9]
    mov sp, x10
    ldp x10, x11, [x9, #64]
    ldr x9, [x9, #80]
    b kdl_exc_ortak
3:  mov x0, x9
    bl kah_panik_isle
4:  wfi
    b 4b
.weak kah_panik_isle
