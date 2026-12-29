// KEMGU çağrılarına runtime/kdl_dizi.inc yerleşiminde, sabit boylu diziler verilir.
#include <stdint.h>
#ifdef QEMU191
#include <stddef.h>
#define NAN __builtin_nan("")
#define INFINITY __builtin_inf()
#define isnan __builtin_isnan
static int hatali;
// Konukta libc yok. Olası paniğin başarı çıkışı vermesine izin verme.
void kdl_panik(const char *s) { (void)s; __builtin_trap(); }
// -O0 ile kalan kdl.kopya yardımcısının bağlantı gereği.
void *memcpy(void *p, const void *q, size_t n) {
    unsigned char *a = p;
    const unsigned char *b = q;
    for (size_t i = 0; i < n; i++) a[i] = b[i];
    return p;
}
static int memcmp(const void *p, const void *q, size_t n) {
    const unsigned char *a = p, *b = q;
    for (size_t i = 0; i < n; i++) if (a[i] != b[i]) return a[i] - b[i];
    return 0;
}
#else
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#endif

typedef struct {
    void *veri;
    int32_t boy, kapasite, adim;
    void *bolge;
} Dizi;

#define DIZI(a) (&(Dizi){a, sizeof(a)/sizeof(*a), sizeof(a)/sizeof(*a), sizeof(*a), NULL})
#ifdef QEMU191
#define SINAMA(kosul) do { (void)ad; (void)i; if (!(kosul)) hatali = 1; } while (0)
#else
#define SINAMA(kosul) do { if (!(kosul)) { \
    fprintf(stderr, "%s tur=%d şerit=%d: %s\n", ad, tur, i, #kosul); exit(1); \
} } while (0)
#endif

static uint64_t durum = 191;
static uint64_t rastgele(void) {
    durum ^= durum << 13;
    durum ^= durum >> 7;
    durum ^= durum << 17;
    return durum;
}

static uint64_t girdi(int tur, int i, unsigned bit) {
    const uint64_t ust = UINT64_C(1) << (bit - 1);
    const uint64_t uc[] = {0, 1, UINT64_MAX, ust, ust-1, ust+1, 127, 128, 255,
                          256, 32767, 32768, UINT32_MAX, UINT64_C(1)<<33, 42, 17};
    return tur < 0 ? uc[(unsigned)(i-tur) % 16] : rastgele();
}

static double kesir(int tur, int i) {
    const double uc[] = {NAN, INFINITY, -INFINITY, -0., 0., -0.75, 1.5, -1.5,
                        255.9, -128.9, 0x1p31, -0x1p31, 0x1p63, -0x1p63, 0x1p64, 0x1p-135};
    if (tur < 0) return uc[(unsigned)(i-tur) % 16];
    uint64_t x = rastgele();
    return (double)(int32_t)x * 0x1p-24 * (double)(UINT64_C(1) << (x >> 58));
}

// Hedef sınırları içinde kaldıktan sonra C dönüşümü tanımlıdır.
static uint64_t doyur(double x, int isaretsiz, int bit) {
    if (isnan(x)) return 0;
    const uint64_t yarim = UINT64_C(1) << (bit - 1);
    if (isaretsiz) {
        if (x <= 0) return 0;
        if (x >= 2.0 * yarim) return yarim + (yarim - 1);
        return (uint64_t)x;
    }
    if (x >= (double)yarim) return yarim - 1;
    if (x <= -(double)yarim) return yarim;
    return (uint64_t)(int64_t)x;
}

typedef void (*Islem)(void *, Dizi *, Dizi *);
typedef uint64_t (*Maske)(void *, Dizi *, Dizi *);
enum { TEKRAR = 100000 };

#define DOLDUR(T, j) do { \
    if ((j) == 10) a[i] = (T)(rastgele() & 1); \
    else if ((j) >= 8) a[i] = (T)kesir(tur, i); \
    else a[i] = (T)girdi(tur, i, sizeof(T)*8); \
} while (0)

#define DONUSUM(T,U,J,K) \
static __attribute__((noinline)) void cevir##J##_##K(const char *ad, Islem f, int n) { \
    T a[64]; U s[64]; \
    for (int tur = -16; tur < TEKRAR; tur++) { \
        for (int i = 0; i < n; i++) DOLDUR(T,J); \
        f(NULL, DIZI(a), DIZI(s)); \
        for (int i = 0; i < n; i++) { \
            U bek = (J >= 8 && K < 8) ? (U)doyur(a[i], K % 2, sizeof(U)*8) : (U)a[i]; \
            SINAMA(!memcmp(&s[i], &bek, sizeof(U)) || (K >= 8 && isnan((double)bek) && isnan((double)s[i]))); \
        } \
    } \
}

#define SIRALAMA(T,J) \
static __attribute__((noinline)) void sira##J(const char *ad, Islem f, int n) { \
    T a[64], s[128]; \
    for (int tur = -16; tur < TEKRAR; tur++) { \
        for (int i = 0; i < n; i++) DOLDUR(T,J); \
        f(NULL, DIZI(a), DIZI(s)); \
        for (int i = 0; i < n; i++) { \
            SINAMA(!memcmp(&s[i], &a[i == n-1 ? n-1 : n-1-i], sizeof(T))); \
            if (n > 2) SINAMA(!memcmp(&s[n+i], &a[(i+n/2)%n], sizeof(T))); \
        } \
    } \
}

#include "tipler.inc"

#define CEVIR(F,J,K,N) do { extern void F(void *, Dizi *, Dizi *); cevir##J##_##K(#F,F,N); } while (0)
#define SIRA(F,J,N) do { extern void F(void *, Dizi *, Dizi *); sira##J(#F,F,N); } while (0)

static void maske(const char *ad, Maske f, int n) {
    for (int tur = -n-2; tur < TEKRAR; tur++) {
        int32_t a[64];
        uint64_t b[2], bek = 0;
        int sayi = 0;
        for (int i = 0; i < n; i++) {
            a[i] = tur >= 0 ? (int)(rastgele() & 1) : tur == -2 || i == -tur-3;
            if (a[i]) { bek |= UINT64_C(1) << i; sayi++; }
        }
        int i = n;
        SINAMA(f(NULL, DIZI(a), DIZI(b)) == bek);
        SINAMA(b[0] == (uint64_t)(sayi + 128*(sayi == n) + 256*(sayi > 0)));
    }
}
#define BIT(N) do { extern uint64_t bit##N(void *, Dizi *, Dizi *); maske("bit"#N, bit##N, N); } while (0)

extern void tablo191(void *, Dizi *, Dizi *, Dizi *);

static void tablo(void) {
    const char *ad = "tablo";
    uint8_t a[16], d[16], s[16];
    for (int tur = -256; tur < TEKRAR; tur++) {
        for (int i = 0; i < 16; i++) {
            a[i] = tur < 0 ? i+1 : rastgele();
            d[i] = tur < 0 ? i-tur : rastgele() % (tur % 2 ? 256 : 16);
        }
        tablo191(NULL, DIZI(a), DIZI(d), DIZI(s));
        for (int i = 0; i < 16; i++) SINAMA(s[i] == (d[i] < 16 ? a[d[i]] : 0));
    }
}

int main(void) {
    tablo();
#include "deney.inc"
#ifdef QEMU191
    return hatali ? 1 : 42;
#else
    printf("Tablo ve 6 maske boyu 100000'er, sıra ve dönüşüm şekilleri %d'er girdiyle geçti.\n", TEKRAR);
    return 0;
#endif
}
