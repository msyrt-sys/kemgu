/* C gövdeleri ve türleri doğrudan konak kaynağından. Yalnız sınama
 * ikilisinde KEMGU yordamlarının önüne deney_ eklenir. */
#define _GNU_SOURCE
#include "kdl_runtime.c"
#include "kdl_mmio.h"
#include <assert.h>

static int bellek_yok;
void *__real_malloc(size_t);
void *__wrap_malloc(size_t n) { return bellek_yok ? NULL : __real_malloc(n); }

static unsigned char seri[1024];
static size_t konum;
void kem_uart_bayt(int b) {
    assert(konum < sizeof seri && (unsigned)b <= 255);
    seri[konum++] = b;
}
void kem_panik(const char *s) { kdl_panik(s); }

#define AYNI(ad) extern __typeof__(kdl_##ad) deney_kdl_##ad
AYNI(dizi_kapasite);
AYNI(metin_baslar);
AYNI(metin_biter);
AYNI(metin_icerir);
AYNI(metin_tam);
AYNI(metin_kopya_r);
AYNI(metin_yer_degistir);
AYNI(metin_yer_degistir_r);
extern _Bool deney_kdl_metin_gecerli(const char *);
extern _Bool deney_kdl_metin_tam_gecerli(const char *);
extern void deney_kdl_yetki_delege(KdlYetki *, KdlYetki *, uint16_t);
AYNI(mmio_oku16);
AYNI(mmio_oku64);
AYNI(mmio_yaz16);
AYNI(mmio_yaz64);
AYNI(yaz_tam64);
AYNI(yaz_bayt);
AYNI(yazdir_hata);
#ifdef ARM64
AYNI(oku_karakter);
static unsigned oku;
static int32_t veri;
int64_t kmmu_uart_taban(void) { return (intptr_t)&veri; }
_Bool arm_seri_hazir(int64_t taban) { return taban == (intptr_t)&veri; }
/* Sürücü gibi: tampon boşken -1. Hazır görünen tamponu Ctrl+C boşaltabilir, okuyan yeniden dener. */
int32_t arm_seri_oku(int64_t taban) {
    assert(taban == (intptr_t)&veri && oku < 3);
    return ++oku == 3 ? veri : -1;
}
static void al(int32_t sayi) {
    veri = sayi & 0xFF;
    oku = 0;
    unsigned char bayt = (unsigned char)sayi;
    FILE *eski = stdin;
    stdin = fmemopen(&bayt, 1, "r");
    assert(stdin);
    assert(kdl_oku_karakter() == deney_kdl_oku_karakter());
    assert(oku == 3 && fclose(stdin) == 0);
    stdin = eski;
}
AYNI(yaz_tam);
AYNI(yaz_karakter);
AYNI(yaz_onaltilik);
AYNI(yazdir_onaltilik);
AYNI(yazdir_karakter);
AYNI(yazdir_isaretsiz_tam);
AYNI(yazdir_isaretsiz_tam64);
AYNI(yazdir_tam);
AYNI(yazdir_tam64);
AYNI(yazdir_metin);
AYNI(yazdir_satir);
#endif

static uint64_t tohum = 131;
static uint64_t sec(void) {
    tohum ^= tohum << 13;
    tohum ^= tohum >> 7;
    tohum ^= tohum << 17;
    return tohum;
}

static void esit(const char *a, const char *b) {
    assert((!a && !b) || (a && b && strcmp(a, b) == 0));
}

static void metin(const char *s, const char *a, const char *b) {
    KdlBolge *r = kdl_bolge_olustur();
    assert(r);
    KdlBolge *rho = (sec() & 1) ? r : NULL;
    assert(kdl_metin_gecerli(s) == deney_kdl_metin_gecerli(s));
    assert(kdl_metin_baslar(s, a) == deney_kdl_metin_baslar(s, a));
    assert(kdl_metin_biter(s, a) == deney_kdl_metin_biter(s, a));
    assert(kdl_metin_icerir(s, a) == deney_kdl_metin_icerir(s, a));
    assert(kdl_metin_tam_gecerli(s) == deney_kdl_metin_tam_gecerli(s));
    assert(kdl_metin_tam(s) == deney_kdl_metin_tam(s));
    esit(kdl_metin_kopya_r(rho, s), deney_kdl_metin_kopya_r(rho, s));
    esit(kdl_metin_yer_degistir(s, a, b), deney_kdl_metin_yer_degistir(s, a, b));
    esit(kdl_metin_yer_degistir_r(rho, s, a, b), deney_kdl_metin_yer_degistir_r(rho, s, a, b));
#define HARF(ad) do { \
    AYNI(metin_##ad); AYNI(metin_##ad##_r); \
    esit(kdl_metin_##ad(s), deney_kdl_metin_##ad(s)); \
    esit(kdl_metin_##ad##_r(rho, s), deney_kdl_metin_##ad##_r(rho, s)); \
} while (0)
    HARF(buyuk); HARF(kucuk); HARF(buyuk_tr); HARF(kucuk_tr);
    HARF(buyuk_ascii); HARF(kucuk_ascii);
    kdl_bolge_serbest(r);
}

static void donanim(uint64_t n) {
    /* Gerçek adres alanı yerine hizalı yığın sözcüğü ve konak MMIO tamponu. */
    uint64_t hucre = ~n;
    uint64_t adres = (uintptr_t)&hucre;
    kdl_mmio_yaz64(adres, hucre);
    kdl_mmio_yaz16(adres, (uint16_t)n);
    deney_kdl_mmio_yaz16(adres, (uint16_t)n);
    assert(kdl_mmio_oku16(adres) == deney_kdl_mmio_oku16(adres));
    assert(hucre == kdl_mmio_oku64(adres));
    deney_kdl_mmio_yaz64(adres, n);
    kdl_mmio_yaz64(adres, n);
    assert(deney_kdl_mmio_oku64(adres) == kdl_mmio_oku64(adres));
    assert(hucre == n);
    KdlDizi d = {.kapasite = (int32_t)n};
    assert(kdl_dizi_kapasite(&d) == deney_kdl_dizi_kapasite(&d));
    /* Konak ABI'sinde de sonuç çağıranın verdiği yuvaya yazılır. */
    KdlYetki ust, alt, c;
    kdl_yetki_olustur(&ust, (uint16_t)n, (uint16_t)(n >> 16));
    uint16_t izin = (uint16_t)(n >> 32);
    if (n & 1) izin &= ust.izin;
    if (n & 2) kdl_yetki_geri_al(&ust);   /* [D-1366] iptal bayrağı alt yetkiye geçer */
    kdl_yetki_delege(&c, &ust, izin);
    memset(&alt, 0xff, sizeof alt);
    deney_kdl_yetki_delege(&alt, &ust, izin);
    /* Kimlikler farklı sayaçlardan gelir. Sıfır, geçersiz sonuçtur. */
    assert((!c.id) == (!alt.id));
    c.id = alt.id;
    assert(memcmp(&c, &alt, sizeof alt) == 0);
}

static void yaz(uint64_t n, const char *s, int32_t kod) {
    char *c = NULL;
    size_t boy = 0;
    FILE *bellek = open_memstream(&c, &boy);
    assert(bellek);
    FILE *eski = stdout, *hata = stderr;
    stdout = stderr = bellek;
    konum = 0;
#define YAZ(ad, ...) do { kdl_##ad(__VA_ARGS__); deney_kdl_##ad(__VA_ARGS__); } while (0)
    YAZ(yaz_bayt, (int32_t)n);
    YAZ(yaz_tam64, (int64_t)n);
    YAZ(yazdir_hata, s);
#ifdef ARM64
    al((int32_t)n);
    YAZ(yaz_tam, (int32_t)n);
    YAZ(yaz_karakter, kod);
    YAZ(yazdir_karakter, kod);
    YAZ(yaz_onaltilik, n);
    YAZ(yazdir_onaltilik, n);
    YAZ(yazdir_isaretsiz_tam, (uint32_t)n);
    YAZ(yazdir_isaretsiz_tam64, n);
    YAZ(yazdir_tam, (int32_t)n);
    YAZ(yazdir_tam64, (int64_t)n);
    YAZ(yazdir_metin, s);
    YAZ(yazdir_satir);
#else
    (void)kod;
#endif
    stdout = eski;
    stderr = hata;
    assert(fclose(bellek) == 0);
    assert(boy == konum && memcmp(seri, c, boy) == 0);
    free(c);
}

int main(int argc, char **argv) {
    if (argc == 2) {
        /* Taze bölgede ilk büyük blok alınamaz. Her iki yol da durmalı. */
        static char uzun[1024*1024];
        memset(uzun, 'I', sizeof uzun - 1);
        KdlBolge *r = kdl_bolge_olustur();
        assert(r);
        AYNI(metin_buyuk_r);
        bellek_yok = 1;
        if (argv[1][0] == 'c') kdl_metin_buyuk_r(r, uzun);
        else deney_kdl_metin_buyuk_r(r, uzun);
        return 2;
    }
    const char *sinir[] = {NULL, "", "0", "+", "-", "-0001", " 1", "1x", "42",
        "9223372036854775807", "-9223372036854775808", "9223372036854775808",
        "-9223372036854775809", "000009223372036854775807", "IİıiĞğÇçŞşÖöÜü", "Àß÷à×", "aaaaa",
        "a", "aa", "aaa", "\xc4", "\xc5\x9e", "\xff", "xyz"};
    assert(deney_kdl_dizi_kapasite(NULL) == kdl_dizi_kapasite(NULL));
    for (size_t i=0; i<sizeof sinir/sizeof *sinir; ++i) {
        for (size_t j=0; j<sizeof sinir/sizeof *sinir; ++j)
            metin(sinir[i], sinir[j], sinir[(i+j)%7]);
    }
    const int32_t kod[] = {-1,0,127,128,2047,2048,0xd7ff,0xd800,0xdfff,0xe000,65535,65536,0x10ffff,0x110000};
    const uint64_t sayi[] = {0,1,UINT64_MAX,INT64_MAX,1ULL<<63,1ULL<<31,UINT32_MAX};
    for (size_t i=0; i<sizeof kod/sizeof *kod; ++i) {
        donanim(sayi[i%7]);
        yaz(sayi[i%7], sinir[i], kod[i]);
    }
    for (int i=0; i<5200; ++i) {
        char s[129], a[16], b[16];
        const char havuz[] = "IaaiıİzÖüçÉÇa0123456789";
        size_t n = sec()%sizeof s;
        for (size_t j=0; j<n; ++j)
            s[j] = (i%3) ? havuz[sec()%(sizeof havuz-1)] : (char)(1+sec()%255);
        s[n] = 0;
        if (i%5 == 0) snprintf(s, sizeof s, "%lld", (long long)sec());
        snprintf(a, sizeof a, "%.*s", (int)(sec()%8), s+sec()%(strlen(s)+1));
        snprintf(b, sizeof b, "%x", (unsigned)sec());
        metin(s, a, b);
        donanim(sec());
        yaz(sec(), s, (int32_t)(sec()%0x120000));
    }
    puts("ESLIK131 OK 5200 rastgele + sınırlar");
    return 0;
}
