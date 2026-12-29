// Aynı girdide skaler sonuç, elle yazılmış SIMD ve KEMGU ürün kodu.
#define _POSIX_C_SOURCE 200809L
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#ifdef __aarch64__
#include <arm_neon.h>
#else
#include <tmmintrin.h>
#endif

typedef struct {
    uint8_t *veri;
    int32_t boy, kapasite, adim;
    void *bolge;
} Dizi;
extern int32_t bayt191(void *, Dizi *);
extern int32_t utf191(void *, Dizi *);
extern int32_t json191(void *, Dizi *);
extern int32_t suz191(void *, Dizi *, Dizi *, Dizi *);

enum { BOY = 1 << 20, TUR = 16, ORNEK = 7 };
static uint8_t metin[BOY], bek[BOY], cikti[BOY], dizin[65536*16];
static Dizi d = {metin, BOY, BOY, 1, NULL};
static uint8_t secim[sizeof dizin];
static Dizi t = {secim, sizeof secim, sizeof secim, 1, NULL};
static Dizi s = {cikti, BOY, BOY, 1, NULL};

static int kem(int is) {
    switch (is) {
        case 0: return bayt191(NULL, &d);
        case 1: return utf191(NULL, &d);
        case 2: return json191(NULL, &d);
        default: return suz191(NULL, &d, &t, &s);
    }
}

static int skaler(int is, int bas, uint8_t *hedef) {
    int n = 0;
    for (int i = bas; i < d.boy; ++i) {
        unsigned x = metin[i];
        switch (is) {
            case 0: n += x == 'A'; break;
            case 1: n += x < 128 || x >= 192; break;
            case 2: n += x < 32 || x == '"' || x == 92; break;
            default: if (x != ' ') hedef[n++] = x;
        }
    }
    return n;
}

#ifdef __aarch64__
static inline uint8x16_t sec(int is, uint8x16_t a) {
    if (is == 0) return vceqq_u8(a, vdupq_n_u8('A'));
    if (is == 1) return vmvnq_u8(vceqq_u8(vandq_u8(a, vdupq_n_u8(192)), vdupq_n_u8(128)));
    return vorrq_u8(vcltq_u8(a, vdupq_n_u8(32)), vorrq_u8(vceqq_u8(a, vdupq_n_u8('"')),
                                                           vceqq_u8(a, vdupq_n_u8(92))));
}
#endif

static inline __attribute__((always_inline)) int simd_tek(int is) {
    int n = 0, i = 0;
#ifdef __aarch64__
    if (is < 3) {
        for (; i <= d.boy - 64; i += 64) {
            uint8x16_t a = sec(is, vld1q_u8(metin+i)), b = sec(is, vld1q_u8(metin+i+16));
            uint8x16_t c = sec(is, vld1q_u8(metin+i+32)), e = sec(is, vld1q_u8(metin+i+48));
            n += vaddvq_u8(vsubq_u8(vdupq_n_u8(0), vaddq_u8(vaddq_u8(a,b),vaddq_u8(c,e))));
        }
    }
#endif
    for (; i <= d.boy - 16; i += 16) {
#ifdef __aarch64__
        uint8x16_t a = vld1q_u8(metin+i), m;
        if (is < 3) m = sec(is, a);
        else {
            m = vceqq_u8(a, vdupq_n_u8(' '));
            const uint8x8_t bit = {1,2,4,8,16,32,64,128};
            int k = vaddv_u8(vand_u8(vget_low_u8(m), bit))
                  + 256*vaddv_u8(vand_u8(vget_high_u8(m), bit));
            vst1q_u8(cikti+n, vqtbl1q_u8(a, vld1q_u8(dizin+16*k)));
            m = vmvnq_u8(m);
        }
        n += vaddvq_u8(vshrq_n_u8(m, 7));
#else
        __m128i a = _mm_loadu_si128((const __m128i *)(metin+i)), m;
        if (is == 0) m = _mm_cmpeq_epi8(a, _mm_set1_epi8('A'));
        else if (is == 1) m = _mm_xor_si128(_mm_cmpeq_epi8(_mm_and_si128(a,
            _mm_set1_epi8(-64)), _mm_set1_epi8(-128)), _mm_set1_epi8(-1));
        else if (is == 2) m = _mm_or_si128(_mm_cmpeq_epi8(_mm_min_epu8(a,
            _mm_set1_epi8(31)), a), _mm_or_si128(_mm_cmpeq_epi8(a, _mm_set1_epi8('"')),
            _mm_cmpeq_epi8(a, _mm_set1_epi8(92))));
        else {
            m = _mm_cmpeq_epi8(a, _mm_set1_epi8(' '));
            int k = _mm_movemask_epi8(m);
            _mm_storeu_si128((__m128i *)(cikti+n), _mm_shuffle_epi8(a,
                _mm_loadu_si128((const __m128i *)(dizin+16*k))));
            m = _mm_xor_si128(m, _mm_set1_epi8(-1));
        }
        n += __builtin_popcount(_mm_movemask_epi8(m));
#endif
    }
    return n + skaler(is, i, cikti+n);
}

static int simd(int is) {
    switch (is) {
        case 0: return simd_tek(0);
        case 1: return simd_tek(1);
        case 2: return simd_tek(2);
        default: return simd_tek(3);
    }
}

static int dogrula(int is) {
    int hedef = skaler(is, 0, bek);
    for (int j = 0; j < 2; j++) {
        memset(cikti, 0xa5, d.boy+1u < BOY ? d.boy+1u : BOY);
        int x = j ? kem(is) : simd(is);
        if (x != hedef || (is == 3 && memcmp(cikti, bek, hedef)) ||
                (d.boy < BOY && cikti[d.boy] != 0xa5)) {
            fprintf(stderr, "Tarama %d kip=%d boy=%d beklenen=%d gelen=%d\n", is,j,d.boy,hedef,x);
            exit(1);
        }
    }
    return hedef;
}

static double saat(void) {
    struct timespec ts;
    if (clock_gettime(CLOCK_MONOTONIC, &ts)) exit(2);
    return ts.tv_sec + 1e-9 * ts.tv_nsec;
}

static double olc(int is, int kip, int hedef) {
    int (*volatile yap)(int) = kip ? kem : simd;
    double t0 = saat();
    for (int i = 0; i < TUR; ++i) {
        if (yap(is) != hedef) exit(3);
    }
    return saat() - t0;
}

static int sirala(const void *a, const void *b) {
    double x = *(const double *)a, y = *(const double *)b;
    return (x > y) - (x < y);
}

int main(int argc, char **argv) {
    (void)argv;
    for (unsigned k = 0; k < 65536; ++k) {
        int j = 0;
        for (int i = 0; i < 16; ++i) if (!(k & (1u << i))) dizin[16*k+j++] = i;
        // Çıkıştan kaynağa 8, 4, 2, 1 basamaklarıyla geri git.
        // Ardışık seçimlerde atlanan boşluk sayısı hiç azalmaz.
        for (int h = 0; h < j; ++h) {
            int fark = dizin[16*k+h] - h, yer = h;
            for (int b = 8; b; b /= 2) {
                if (fark & b) {
                    secim[16*k+yer] |= b;
                    yer += b;
                }
            }
        }
        while (j < 16) dizin[16*k+j++] = 255;
    }
    d.boy = s.boy = 16;
    for (unsigned k = 0; k < 65536; ++k) {
        for (int i = 0; i < 16; ++i) metin[i] = k & (1u << i) ? ' ' : 'A'+i;
        dogrula(3);
    }
    for (int desen = 0; desen < 5; ++desen) {
        for (int i = 0; i < 512; ++i)
            metin[i] = desen == 0 ? i : desen == 1 ? ' ' : desen == 2 ? 'A' :
                       desen == 3 ? 128 : (i%3 ? 34 : 92);
        for (d.boy = 0; d.boy <= 512; ++d.boy) {
            s.boy = d.boy;
            for (int is = 0; is < 4; ++is) dogrula(is);
        }
    }
    static const uint8_t parca[] = "Açık alan, ölçüm 191. Bir A ve iki kaçış. \"\\\n🚲 東京 ";
    for (int i = 0; i < BOY; ++i) metin[i] = parca[i % (sizeof parca - 1)];
    d.boy = s.boy = BOY - BOY % (sizeof parca - 1);
    const char *ad[] = {"bayt", "utf8", "json", "süzme"};
    for (int is = 0; is < 4; ++is) {
        int hedef = dogrula(is);
        if (argc < 2) continue;
        double sure[2][ORNEK];
        for (int i = 0; i < ORNEK; ++i) {
            int ilk = i % 2;
            sure[ilk][i] = olc(is, ilk, hedef);
            sure[1-ilk][i] = olc(is, 1-ilk, hedef);
        }
        for (int j = 0; j < 2; ++j) qsort(sure[j], ORNEK, sizeof(double), sirala);
        double c = sure[0][ORNEK/2], k = sure[1][ORNEK/2];
        double mb = (double)d.boy*TUR/1e6;
        printf("%s %d bayt KEMGU %.1f SIMD C %.1f MB/sn oran %%%.1f\n", ad[is], d.boy, mb/k, mb/c, 100*c/k);
    }
    puts("Dört tarama geçti (5 desen, 0..512 bayt ve UTF-8 metin).");
    return 0;
}
