// Önyükleme ve ölçüm döngüsü. İlkel tanımları ayrı KEMGU nesnesinde.
#include <stdint.h>
typedef unsigned char bayt;
typedef uint64_t boy;
#ifdef __x86_64__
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
}
#endif

int main(void) {
#ifdef __x86_64__
    temel();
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
    sonuc("OLC253");
}
