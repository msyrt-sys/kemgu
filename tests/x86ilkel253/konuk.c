// Önyükleme ve ölçüm döngüsü. İlkel tanımları ayrı KEMGU nesnesinde.
#include <stdint.h>
typedef unsigned char bayt;
typedef uint64_t boy;
#if defined(__x86_64__) && !defined(TABAN)
extern void kxm_tasi(void *, const void *, boy);
extern void kxm_doldur(void *, int, boy);
#define memcpy kxm_tasi
#define memmove kxm_tasi
#define memset kxm_doldur
#else
extern void *memcpy(void *, const void *, boy);
extern void *memmove(void *, const void *, boy);
extern void *memset(void *, int, boy);
#endif
extern _Bool kdl_metin_esit(const void *, const void *);

#ifdef __x86_64__
// PVH girişinin çağırdığı iki kanca. Öbek ve donanım kesmeleri kullanılmıyor.
void kdl_idt_kur(void) {}
void kem_heap_kur(void) {}
static void yaz(bayt c) { __asm__ volatile("outb %0,$0xe9" :: "a"(c)); }
static void bitir(void) { __asm__ volatile("outl %0,$0xf4" :: "a"(1)); }
#else
__asm__(".global _start\n_start: mov x0,#0x300000\nmsr cpacr_el1,x0\nisb\nmov x0,#0x43000000\nmov sp,x0\nbl main\nb .");
static void yaz(bayt c) { *(volatile unsigned *)0x9000000 = c; }
static void bitir(void) {
    register boy kod __asm__("x0") = 0x84000008; // PSCI SYSTEM_OFF
    __asm__ volatile("hvc #0" :: "r"(kod));
}
#endif

static _Noreturn void sonuc(const char *s) {
    while (*s) yaz(*s++);
    yaz(10);
    bitir();
    for (;;) {}
}

void kdl_panik(void) { sonuc("panik"); }

enum { M = 1 << 20 };
static bayt a[M+4096] __attribute__((aligned(4096)));
static bayt b[M+4096] __attribute__((aligned(4096)));
__attribute__((noinline)) void isaret(void) { __asm__ volatile("" ::: "memory"); }

#ifdef __x86_64__
#include "abi.h"
#ifdef ESLIK
#include "eslik.h"
#endif

static void temel(void) {
    for (int i=0; i<96; ++i) a[i]=i+1;
    memcpy(b+1,a+3,49);
    if (b[1]!=4 || b[49]!=52 || b[50]) sonuc("kopya");
    memmove(b+4,b+1,49);
    if (b[4]!=4 || b[52]!=52 || b[53]) sonuc("geri");
    memmove(b,b+4,49);
    if (b[0]!=4 || b[48]!=52) sonuc("ileri");
    memset(b+1,0x1ad,17);
    if (b[1]!=173 || b[17]!=173 || b[18]!=22) sonuc("dolgu");
    b[0]=0;
    if (kdl_metin_esit(a,b)) sonuc("fark");
    a[0]=0;
    if (!kdl_metin_esit(a,b)) sonuc("nul");
    // İlk sıfırın ardından 1 varsa ödünç ikinci sıfır işareti üretebilir.
    for (int i=8; i<16; ++i) {
        for (int j=0; j<24; ++j) a[j]=b[j]=1;
        a[i]=b[i]=0;
        b[i+1]=255;
        if (!kdl_metin_esit(a,b)) sonuc("nul sirasi");
        b[i]=128;
        if (kdl_metin_esit(a,b) || kdl_metin_esit(b,a)) sonuc("nul ust bit");
    }
}

extern void kxs_tablo_kopya(void *, const void *);
extern void uefi_sayfa_sifirla(void *, int);
extern void kdl_mmu_kur_x86(void);
extern boy kmmu_as_olustur(boy);

static void sayfa(void) {
    boy *p = (boy *)a, *q = (boy *)b;
    for (boy i=0; i<512; ++i) p[i] = (i<<32) | (i*65537) | 7;
    isaret(); kxs_tablo_kopya(q,p);
    for (boy i=0; i<512; ++i)
        if (q[i] != (p[i] & ~4ULL)) sonuc("maske");
    if (b[4096]!=37) sonuc("tablo sonu");
    isaret(); uefi_sayfa_sifirla(q,1);
    for (boy i=0; i<512; ++i) if (q[i]) sonuc("sifir");
    if (b[4096]!=37) sonuc("sifir sonu");

    // PVH konuğunun gerçek CR3 kökü. Üretim arenası bu konukta da boş.
    boy *pd = (boy *)0x3800000, *pt = pd+512;
    for (boy i=0; i<1024; ++i) pd[i]=~0ULL;
    isaret(); kdl_mmu_kur_x86();
    for (boy i=0; i<512; ++i)
        if (pd[i] != (i==128 ? (boy)pt+3 : 0) ||
            pt[i] != (i==0 ? 0x3a00003 : 0)) sonuc("pd pt");
    boy cr3;
    __asm__ volatile("mov %%cr3,%0":"=r"(cr3));
    boy *kok = (boy *)(*(boy *)cr3 & ~4095ULL);
    boy *alan = (boy *)0x3900000;
    for (boy i=0; i<2048; ++i) alan[i]=~0ULL;
    isaret(); if (kmmu_as_olustur(0)!=(boy)alan) sonuc("adres");
    for (boy i=0; i<512; ++i) {
        if (alan[i] != (i==0 ? (boy)(alan+512)+3 : 0)) sonuc("pml4");
        if (alan[512+i] != (i==1 ? (boy)(alan+1024)+3 : kok[i])) sonuc("pdpt");
        if (alan[1024+i] != (i==160 ? (boy)(alan+1536)+3 : pd[i])) sonuc("pd");
        if (alan[1536+i] != 0x3c00003+i*4096) sonuc("pt");
    }
}
#endif

int main(void) {
#ifdef __x86_64__
    temel();
    kesme();
#ifdef ESLIK
    sinir();
    eslik();
    sonuc("ES253 200000");
#endif
#endif
    for (boy i=0; i<sizeof(a); ++i) a[i] = b[i] = 37;
    for (boy n=1; n<=M; n*=2) {
        isaret(); memcpy(b,a,n);
        isaret(); memcpy(b+3,a+1,n);
        isaret(); memmove(b,b+1,n);
        isaret(); memmove(b+1,b,n);
        isaret(); memset(b+1,37,n);
        a[n] = b[n] = 0;
        isaret(); if (!kdl_metin_esit(a,b)) sonuc("esit");
        b[n-1] = 63;
        isaret(); if (kdl_metin_esit(a,b)) sonuc("fark");
        b[n-1] = a[n] = b[n] = 37;
    }
#ifdef __x86_64__
    sayfa();
    dilim();
    surec();
#else
    extern void kap_sifir(void *, boy);
    isaret(); kap_sifir(b,4096);
    for (boy i=0; i<4096; ++i) if (b[i]) sonuc("sifir");
    if (b[4096]!=37) sonuc("sifir sonu");
#endif
    sonuc("OLC253");
}
