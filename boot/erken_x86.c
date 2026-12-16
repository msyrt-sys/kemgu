/* Firmware devrinden normal IDT'ye kadar yalnız statik bellek ve GOP kullanılır. */
#include <stdint.h>
#include "bm_x86_early_font.h"

struct __attribute__((packed)) Kapi {
    uint16_t alt, secici;
    uint8_t ist, tur;
    uint16_t orta;
    uint32_t ust, ayrilmis;
};
struct __attribute__((packed)) Tanim { uint16_t boy; uintptr_t adres; };
extern const uintptr_t erken_kocanlar[32];
extern uint64_t *kdl_pvh_bilgi;
/* BSS, ilk IDT kurulunca henüz temizlenmemiştir ve kurulumdan sonra sıfırlanır. */
static struct Kapi kapilar[32] __attribute__((section(".data"), aligned(16)));
static unsigned adim __attribute__((section(".data")));
static unsigned x, y;

/* İlk kayıt BSS temizlenmeden yazılır. ESP bağlanınca çekirdek halkayı okur. */
struct ErkenGunluk {
    uint64_t yazilan;
    uint8_t baytlar[256];
};
struct ErkenGunluk erken_gunluk __attribute__((section(".data")));

static void erken_kaydet(unsigned c) {
    erken_gunluk.baytlar[erken_gunluk.yazilan % sizeof(erken_gunluk.baytlar)] = (uint8_t)c;
    ++erken_gunluk.yazilan;
}

void erken_idt_kur(void) {
    uint16_t cs;
    __asm__ volatile("mov %%cs,%0":"=r"(cs));
    for (unsigned i=0;i<32;++i) {
        uintptr_t v=erken_kocanlar[i];
        kapilar[i]=(struct Kapi){v,cs,0,0x8e,v>>16,v>>32,0};
    }
    struct Tanim idtr={sizeof(kapilar)-1,(uintptr_t)kapilar};
    __asm__ volatile("lidt %0"::"m"(idtr):"memory");
}

#include "erken_renk.h"

static int ekran(void) {
    const uint64_t *b=kdl_pvh_bilgi;
    return b && b[0]==3551447044756161867ULL && b[35]<=2 && b[3] && b[5]>=32 &&
        b[5]<=16384 && b[6]>=32 && b[6]<=16384 && b[7]>=b[5]*piksel_bayti(b) && b[7]<=b[4]/b[6];
}

static void karakter(unsigned c,unsigned olcek,uint32_t arka) {
    const uint64_t *b=kdl_pvh_bilgi;
    if (!ekran()) return;
    if (x+8*olcek>b[5] || c=='\n') { x=0; y+=16*olcek; }
    if (y+16*olcek>b[6]) y=0;
    if (c=='\r'||c=='\n') return;
    if (c<32 || c>126) c='?';
    const unsigned bayt=piksel_bayti(b);
    const uint32_t on=renk(b,0xffffff), geri=renk(b,arka);
    for (unsigned i=0;i<16*olcek;++i) {
        volatile uint8_t *satir=(void *)(uintptr_t)(b[3]+(y+i)*b[7]);
        for (unsigned j=0;j<8*olcek;++j) {
            uint32_t px=(font[c-32][i/olcek]&(128u>>(j/olcek)))?on:geri;
            for(unsigned k=0;k<bayt;++k)satir[(x+j)*bayt+k]=(uint8_t)(px>>(8*k));
        }
    }
    x+=8*olcek;
}


/* ACPI kurulmadan önce de çizilebilen, biçimi doğrulanmış GOP çubuğu. */
volatile uint32_t erken_acilis_durum;
volatile uint32_t erken_acilis_asamalar;

void erken_acilis_goster(unsigned n, unsigned hata) {
    static const char *const adlar[] = {"ACPI", "PCI", "USB", "DISKLER", "HAZIR", "",
        "BELLEK", "PCI SERI", "ACPI/SMP", "PS/2", "PCI", "XHCI/DEPOLAMA", "AG",
        "HDA/AC97", "MASAUSTU"};
    const uint64_t *b = kdl_pvh_bilgi;
    if (n == 5 && hata) {
        unsigned son = erken_acilis_durum & 255;
        n = son ? son - 1 : 0;
    }
    if (n == 5 || n >= sizeof(adlar)/sizeof(adlar[0]) || !ekran() || b[4] > 64*1024*1024 ||
        b[3] >= (UINT64_C(1)<<47) || b[4] > (UINT64_C(1)<<47)-b[3]) return;
    unsigned eski_x = x, eski_y = y;
    x = 8; y = n > 5 ? 32 : 8;
    uint32_t zemin = hata ? 0x702027 : 0x182134;
    if (hata) {
        for (const char *p = "ACILIS HATASI: "; *p; ++p) karakter(*p,1,zemin);
    } else {
        for (const char *p = "KEMGU  "; *p; ++p) karakter(*p,1,zemin);
    }
    for (const char *p = adlar[n]; *p; ++p) karakter(*p,1,zemin);
    for (unsigned i = 0; i < 12; ++i) karakter(' ',1,zemin);
    x = eski_x; y = eski_y;
    if (n > 5) return;

    unsigned gen = (unsigned)b[5] - 16;
    if (gen > 256) gen = 256;
    unsigned bayt = piksel_bayti(b);
    uint32_t dolu = renk(b,0x50d28c), bos = renk(b,0x344063), kirmizi = renk(b,0xf65764);
    for (unsigned row = 24; row < 30; ++row) {
        volatile uint8_t *satir = (void *)(uintptr_t)(b[3] + row*b[7]);
        for (unsigned col = 0; col < gen; ++col) {
            unsigned bolum = col*4/gen;
            uint32_t px = hata && bolum == n ? kirmizi : bolum < n ? dolu : bos;
            for (unsigned k = 0; k < bayt; ++k)
                satir[(8+col)*bayt+k] = (uint8_t)(px>>(8*k));
        }
    }
    erken_acilis_durum = (n+1) | (hata ? 256 : 0);
    if (!hata) erken_acilis_asamalar |= 1u<<n;
}

static inline uint8_t oku(uint16_t port) {
    uint8_t v; __asm__ volatile("inb %1,%0":"=a"(v):"Nd"(port));return v;
}
static inline void yaz(uint16_t port,uint8_t v) {
    __asm__ volatile("outb %0,%1"::"a"(v),"Nd"(port));
}
static void seri(unsigned c) {
    if (oku(0x3fd)==0xff) return;
    for (unsigned i=0;i<4096;++i)
        if (oku(0x3fd)&32) { yaz(0x3f8,c);return; }
}
static void harf(unsigned c) { erken_kaydet(c);karakter(c,2,0x402040);seri(c); }
static void metin(const char *s) { while (*s) harf((unsigned char)*s++); }
static void alan(const char *ad,uint64_t v) {
    metin(ad);
    for(int bit=60;bit>=0;bit-=4) harf("0123456789ABCDEF"[(v>>bit)&15]);
    harf('\n');
}
void erken_istisna(uint64_t v,uint64_t hata,uint64_t rip,uint64_t cr2) {
    x=0;y=0;
    metin("KEMGU ERKEN ISTISNA\n");
    alan("VEKTOR ",v);alan("HATA ",hata);alan("RIP ",rip);alan("CR2 ",cr2);alan("ADIM ",adim);
    for(;;)__asm__ volatile("cli; hlt");
}

void erken_adim(unsigned n) {
    static const char *const asamalar[] = {
        "", "ERKEN_ASAMA IDT\n", "ERKEN_ASAMA BSS\n",
        "ERKEN_ASAMA GOP ESLEME\n", "ERKEN_ASAMA SAYFALAMA\n"
    };
    adim=n;
    if (n < sizeof(asamalar)/sizeof(asamalar[0]))
        for (const char *p=asamalar[n]; *p; ++p) erken_kaydet((unsigned char)*p);
    const uint64_t *b=kdl_pvh_bilgi;
    if (b && b[32]==0x21494e4154ULL && b[33] && b[34]==n) __asm__ volatile("ud2");
}
/* Sonraki ekran sürücüsü etkin olana kadar tanı satırlarını seriyle aynı sırada çiz. */
void erken_tani_bayt(unsigned c) { karakter(c,1,0x182818); }

static uint64_t ust_pdpt[2][512] __attribute__((aligned(4096)));
static uint64_t ust_pd[2][512] __attribute__((aligned(4096)));
void erken_gop_esle(uint64_t *pml4) {
    const uint64_t *b=kdl_pvh_bilgi;
    if (!ekran() || b[4]>64*1024*1024 || b[3]>=((uint64_t)1<<47) ||
        b[4]>((uint64_t)1<<47)-b[3]) return;
    unsigned pt=0,pd=0;
    for(uint64_t a=b[3]&~0x1fffffULL;a<b[3]+b[4];a+=0x200000) {
        if(a<0x100000000ULL) continue;
        uint64_t *l4=&pml4[(a>>39)&511];
        if(!(*l4&1)) {
            if(pt==2)return;
            *l4=(uintptr_t)ust_pdpt[pt++]|3;
        }
        uint64_t *l3=&((uint64_t *)(uintptr_t)(*l4&~4095ULL))[(a>>30)&511];
        if(!(*l3&1)) {
            if(pd==2)return;
            *l3=(uintptr_t)ust_pd[pd++]|3;
        }
        uint64_t *l2=(uint64_t *)(uintptr_t)(*l3&~4095ULL);
        l2[(a>>21)&511]=a|0x9b;
    }
}
