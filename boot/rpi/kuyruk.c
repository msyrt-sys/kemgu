/* Pi için çekirdek eşleme, tur yönetimi ve bağımsız iş sayımı.
 * Kuyruk, kilit ve iş döngüsü smp_queue_arm.c kaynağından gelir. */
#include <stdint.h>
static void pi_kaydet(uint64_t i);
static int pi_ilk_isler(void);
#include "pi_kuyruk.h"

#define TUR 32
struct __attribute__((aligned(64))) Isci {
    volatile uint64_t ilk;
    volatile uint64_t adet;
    uint64_t bitti;
};
static struct Isci isci[4];
static uint64_t nesil;
static volatile uint32_t goruldu[N_IS], sira, bozuk;
uint64_t pi_sonuc[10];

/* LDAXR/STXR için kuyruk ve yığınlar Normal, iç paylaşılabilir bellek
 * olmalı. Yalnız deney sırasında 1:1 çeviri. İlk 2 MiB dışı aygıt
 * belleği (zamanlayıcı kesmesi dahil). Önbellek açılmaz. */
static uint64_t l1[512] __attribute__((aligned(4096)));
static uint64_t l2[512] __attribute__((aligned(4096)));

static uint64_t ceviri_ac(void) {
    uint64_t eski;
    __asm__ volatile("mrs %0, sctlr_el1" : "=r"(eski));
    __asm__ volatile(
        "dsb sy\n msr mair_el1, %0\n msr tcr_el1, %1\n msr ttbr0_el1, %2\n"
        "isb\n tlbi vmalle1\n dsb sy\n isb\n msr sctlr_el1, %3\n isb"
        :: "r"(0x44UL), "r"((1UL<<23) | (3UL<<12) | 25UL),
           "r"(l1), "r"(eski | 1) : "memory");
    return eski;
}

static void ceviri_kapat(uint64_t eski) {
    __asm__ volatile("dsb sy\n msr sctlr_el1, %0\n isb" :: "r"(eski) : "memory");
}

/* Alım sırası, iş bitiş sırasından bağımsız olarak kilit altında gözlenir. */
static void pi_kaydet(uint64_t i) {
    if (sira != i) bozuk++;
    sira++;
    goruldu[i]++;
}

static int pi_ilk_isler(void) {
    for (int i=0; i<4; i++)
        if (!hazir_bekle(&isci[i].ilk)) return 0;
    return 1;
}

static void islet(unsigned cpu) {
    kuyrugu_isle(&isci[cpu].adet, &isci[cpu].ilk, &isci[(cpu+1)%4].ilk);
}

void pi_ikincil(unsigned cpu) {
    uint64_t son = 0;
    for (;;) {
        uint64_t tur = __atomic_load_n(&nesil, __ATOMIC_ACQUIRE);
        if (tur == son) {
            __asm__ volatile("wfe" ::: "memory");
            continue;
        }
        son = tur;
        uint64_t eski = ceviri_ac();
        islet(cpu);
        ceviri_kapat(eski);
        __atomic_store_n(&isci[cpu].bitti, son, __ATOMIC_RELEASE);
    }
}

uint64_t *pi_kuyruk(void) {
    l1[0]=(uintptr_t)l2 | 3;
    for (uint64_t i=1; i<4; i++) l1[i]=(i<<30) | 0x405;
    l2[0]=0x701;
    for (uint64_t i=1; i<512; i++) l2[i]=(i<<21) | 0x405;
    for (int i=0; i<10; i++) pi_sonuc[i]=0;
    for (int t=0; t<TUR; t++) {
        sonraki_is=ortak_toplam=0;
        sira=bozuk=0;
        for (int i=0; i<N_IS; i++) goruldu[i]=0;
        for (int i=0; i<4; i++) isci[i].ilk=isci[i].adet=0;
        uint64_t tur = __atomic_load_n(&nesil, __ATOMIC_RELAXED)+1;
        __atomic_store_n(&nesil, tur, __ATOMIC_RELEASE);
        __asm__ volatile("dsb sy\n sev" ::: "memory");
        uint64_t eski = ceviri_ac();
        islet(0);
        ceviri_kapat(eski);
        for (int i=1; i<4; i++)
            while (__atomic_load_n(&isci[i].bitti, __ATOMIC_ACQUIRE) != tur)
                __asm__ volatile("yield");
        pi_sonuc[0]++;
        for (int i=0; i<N_IS; i++) {
            if (!goruldu[i]) pi_sonuc[1]++;
            else pi_sonuc[2]+=goruldu[i]-1;
        }
        pi_sonuc[3]+=bozuk;
        pi_sonuc[4]+=ortak_toplam;
        for (int i=0; i<4; i++) {
            pi_sonuc[5+i]+=isci[i].adet;
            if (!isci[i].adet) pi_sonuc[9]++;
        }
    }
    return pi_sonuc;
}
