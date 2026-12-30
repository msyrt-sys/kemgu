/* Konuk derleyicisi için tamsayılarla binary64 ondalık dönüşümü.
 * Ayrıştırma ve %g yuvarlaması en yakına, eşitlikte çift değere gider.
 */
#include <stddef.h>
#include <stdint.h>

#define ISARET (UINT64_C(1) << 63)
#define GIZLI (UINT64_C(1) << 52)
#define SONSUZ (UINT64_C(2047) << 52)

enum { UZUV = 128, BASAMAK = 800, BUYUK_TABAN = 1000000000 };
typedef struct {
    uint32_t parca[UZUV];
    int boy;
} Dogal;

static void carp_ekle(Dogal *a, uint32_t carpim, uint32_t ek)
{
    uint64_t elde = ek;
    for (int i = 0; i < a->boy; ++i) {
        elde += (uint64_t)a->parca[i] * carpim;
        a->parca[i] = (uint32_t)elde;
        elde >>= 32;
    }
    if (elde) a->parca[a->boy++] = (uint32_t)elde;
}

static void sola(Dogal *a, int kayma)
{
    if (!a->boy || !kayma) return;
    Dogal sonuc = {0};
    int tam = kayma / 32, bit = kayma % 32;
    uint64_t elde = 0;
    for (int i = 0; i < a->boy; ++i) {
        elde |= (uint64_t)a->parca[i] << bit;
        sonuc.parca[tam + i] = (uint32_t)elde;
        elde >>= 32;
    }
    sonuc.boy = a->boy + tam;
    if (elde) sonuc.parca[sonuc.boy++] = (uint32_t)elde;
    *a = sonuc;
}

static void saga_bir(Dogal *a)
{
    uint32_t elde = 0;
    for (int i = a->boy; i-- > 0;) {
        uint32_t deger = a->parca[i];
        a->parca[i] = deger >> 1 | elde;
        elde = deger << 31;
    }
    if (a->boy && !a->parca[a->boy - 1]) --a->boy;
}

static int bit_boyu(const Dogal *a)
{
    return a->boy ? a->boy * 32 - __builtin_clz(a->parca[a->boy - 1]) : 0;
}

static int karsilastir(const Dogal *a, const Dogal *b)
{
    if (a->boy != b->boy) return a->boy < b->boy ? -1 : 1;
    for (int i = a->boy; i-- > 0;) {
        if (a->parca[i] != b->parca[i]) return a->parca[i] < b->parca[i] ? -1 : 1;
    }
    return 0;
}

static void cikar(Dogal *a, const Dogal *b)
{
    uint64_t borc = 0;
    for (int i = 0; i < a->boy; ++i) {
        uint64_t parca = a->parca[i];
        if (i < b->boy) parca -= b->parca[i];
        parca -= borc;
        a->parca[i] = (uint32_t)parca;
        borc = parca >> 63;
    }
    while (a->boy && !a->parca[a->boy - 1]) --a->boy;
}

static uint64_t bol(Dogal *a, const Dogal *b)
{
    int fark = bit_boyu(a) - bit_boyu(b);
    if (fark < 0) return 0;
    Dogal adim = *b;
    sola(&adim, fark);
    uint64_t sonuc = 0;
    for (int i = fark; i >= 0; --i) {
        if (karsilastir(a, &adim) >= 0) {
            cikar(a, &adim);
            sonuc |= UINT64_C(1) << i;
        }
        saga_bir(&adim);
    }
    return sonuc;
}

static uint32_t bol_kucuk(Dogal *a, uint32_t b)
{
    uint64_t kalan = 0;
    for (int i = a->boy; i-- > 0;) {
        kalan = (kalan << 32) | a->parca[i];
        a->parca[i] = (uint32_t)(kalan / b);
        kalan %= b;
    }
    while (a->boy && !a->parca[a->boy - 1]) --a->boy;
    return (uint32_t)kalan;
}

static int rakam(char c) { return c >= '0' && c <= '9'; }

uint64_t kem_ondalik_bit(const char *s)
{
    if (!s) return 0;
    uint64_t isaret = *s == '-' ? ISARET : 0;
    if (*s == '-' || *s == '+') ++s;

    Dogal pay = {0}, payda = {{1}, 1};
    int nokta = 0, kesir = 0, anlamli = 0, atilan = 0;
    for (; rakam(*s) || *s == '_' || (*s == '.' && !nokta); ++s) {
        if (*s == '.') { nokta = 1; continue; }
        if (*s == '_') continue;
        kesir += nokta;
        if (!anlamli && *s == '0') continue;
        ++anlamli;
        if (anlamli <= BASAMAK) carp_ekle(&pay, 10, (uint32_t)(*s - '0'));
        else if (*s != '0') atilan = 1;
    }
    if (!anlamli) return isaret;
    int onus = 0;
    if (*s == 'e' || *s == 'E') {
        ++s;
        int eksi = *s == '-';
        if (eksi || *s == '+') ++s;
        for (; rakam(*s) || *s == '_'; ++s) {
            if (*s != '_' && onus < 2000000) onus = onus * 10 + *s - '0';
        }
        if (eksi) onus = -onus;
    }
    onus -= kesir;
    int derece = onus + anlamli - 1;
    if (derece > 308) return isaret | SONSUZ;
    if (derece < -324) return isaret;
    if (anlamli > BASAMAK) onus += anlamli - BASAMAK;
    /* En uzun ikili64 eşik değerinin ondalık anlamlı kısmı 800 haneden
     * kısadır. Atılan sıfır dışı haneler yalnız tam eşik kararını değiştirir.
     * Ölçekten sonra pay ve payda 128 adet 32 bit uzva sığar.
     */
    while (onus > 0) { carp_ekle(&pay, 10, 0); --onus; }
    while (onus < 0) { carp_ekle(&payda, 10, 0); ++onus; }
    int ikius = bit_boyu(&pay) - bit_boyu(&payda);
    Dogal esik = ikius < 0 ? pay : payda;
    sola(&esik, ikius < 0 ? -ikius : ikius);
    if (ikius < 0 ? karsilastir(&esik, &payda) < 0 : karsilastir(&pay, &esik) < 0) --ikius;
    if (ikius > 1023) return isaret | SONSUZ;
    if (ikius < -1022) ikius = -1022;
    if (ikius <= 52) sola(&pay, 52 - ikius);
    else sola(&payda, ikius - 52);

    uint64_t m = bol(&pay, &payda);
    sola(&pay, 1);
    int cmp = karsilastir(&pay, &payda);
    if (cmp > 0 || (cmp == 0 && (atilan || (m & 1)))) ++m;
    if (m < GIZLI) return isaret | m;
    if (m == GIZLI * 2) { m >>= 1; ++ikius; }
    return isaret | ((uint64_t)(ikius + 1023) << 52) | (m & (GIZLI - 1));
}

static void g_yaz(uint64_t m, int adet, int derece, char *s)
{
    char hane[17];
    for (int i = adet; i-- > 0;) {
        hane[i] = (char)('0' + m % 10);
        m /= 10;
    }
    int n = adet;
    while (n > 1 && hane[n - 1] == '0') --n;
    if (derece < -4 || derece >= adet) {
        *s++ = hane[0];
        if (n > 1) {
            *s++ = '.';
            for (int i = 1; i < n; ++i) *s++ = hane[i];
        }
        *s++ = 'e';
        *s++ = derece < 0 ? '-' : '+';
        if (derece < 0) derece = -derece;
        if (derece >= 100) *s++ = (char)('0' + derece / 100);
        *s++ = (char)('0' + derece / 10 % 10);
        *s++ = (char)('0' + derece % 10);
    } else if (derece < 0) {
        *s++ = '0'; *s++ = '.';
        for (int z = -1; z > derece; --z) *s++ = '0';
        for (int i = 0; i < n; ++i) *s++ = hane[i];
    } else {
        for (int i = 0; i <= derece; ++i) *s++ = i < n ? hane[i] : '0';
        if (derece + 1 < n) {
            *s++ = '.';
            for (int i = derece + 1; i < n; ++i) *s++ = hane[i];
        }
    }
    *s = '\0';
}

static void ondalik_yaz(uint64_t bit, char *s, int ilk)
{
    const uint64_t mutlak = bit & ~ISARET;
    if (bit & ISARET) *s++ = '-';
    if (!mutlak) { *s++ = '0'; *s = '\0'; return; }
    if (mutlak >= SONSUZ) {
        const char *ad = mutlak == SONSUZ ? "inf" : "nan";
        for (int i = 0; i < 4; ++i) s[i] = ad[i];
        return;
    }

    int us = (int)(mutlak >> 52);
    uint64_t m = mutlak & (GIZLI - 1);
    if (us) m |= GIZLI;
    else us = 1;
    us -= 1075;
    Dogal tam = {{(uint32_t)m, (uint32_t)(m >> 32)}, m >> 32 ? 2 : 1};
    int ondalik_nokta = us < 0 ? us : 0;
    if (us >= 0) sola(&tam, us);
    else for (int i = 0; i < -us; ++i) carp_ekle(&tam, 5, 0);

    char haneler[BASAMAK];
    char *son = haneler + sizeof haneler;
    char *bas = son;
    while (tam.boy) {
        uint32_t parca = bol_kucuk(&tam, BUYUK_TABAN);
        for (int i = 0; i < 9 && (i == 0 || tam.boy || parca); ++i) {
            *--bas = (char)('0' + parca % 10);
            parca /= 10;
        }
    }
    int derece = (int)(son - bas) + ondalik_nokta - 1;
    int uzunluk = (int)(son - bas);

    for (int adet = ilk; adet <= 17; ++adet) {
        uint64_t mantis = 0, tavan = 1;
        for (int i = 0; i < adet; ++i) {
            mantis = mantis * 10 + (uint64_t)(i < uzunluk ? bas[i] - '0' : 0);
            tavan *= 10;
        }
        if (adet < uzunluk && bas[adet] >= '5') {
            int kalan = 0;
            for (int i = adet + 1; i < uzunluk && !kalan; ++i) kalan = bas[i] != '0';
            if (bas[adet] > '5' || kalan || (mantis & 1)) ++mantis;
        }
        int yeni_derece = derece;
        if (mantis == tavan) { mantis /= 10; ++yeni_derece; }
        g_yaz(mantis, adet, yeni_derece, s);
        if (adet == 6 || adet == 17 || kem_ondalik_bit(s) == mutlak) return;
    }
}

void kem_ondalik_yaz(uint64_t bit, char *s) { ondalik_yaz(bit, s, 15); }
/* yazdir için konak printf("%g") varsayılanı altı anlamlı basamaktır. */
void kem_ondalik_kisa(uint64_t bit, char *s) { ondalik_yaz(bit, s, 6); }

#ifndef KEMGU_ONDALIK_KONAK
extern void *kdl_global_bolge_al(void);
extern char *kdl_bolge_ayir(void *bolge, long long boy);
extern void kdl_yazdir_hata(const char *metin);
extern void sis_cik(long long kod);

/* Konuğun kendi IR çeviricisi binary64 bitlerini tamsayı ile taşır. */
const char *kem_ondalik_bit_metin(uint64_t bit)
{
    char *sonuc = kdl_bolge_ayir(kdl_global_bolge_al(), 32);
    if (!sonuc) {
        kdl_yazdir_hata("kemgu: bellek yetersiz");
        sis_cik(1);
        return "";
    }
    kem_ondalik_yaz(bit, sonuc);
    return sonuc;
}

/* LLVM çağrısının double girdisi d0 veya xmm0 üzerinden gelir. */
const char *kdl_kesirli_metin(double deger)
{
    union { double deger; uint64_t bit; } girdi = { .deger = deger };
    return kem_ondalik_bit_metin(girdi.bit);
}

const char *kdl_ondalik_bicimle(const char *s)
{
    return kem_ondalik_bit_metin(kem_ondalik_bit(s));
}
#endif
