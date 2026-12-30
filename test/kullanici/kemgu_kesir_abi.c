/* Konuk LLVM sürücüsünün kes_float_yuvarla yolu için sonlu binary64.
 * kdl_metin_kesirli, LLVM double sonucunu d0 veya xmm0 üzerinden verir.
 * Aşağıdaki yazılımsal aritmetik yardımcıları bitlerle çalışır.
 * Buradaki dar ABI yalnız ikinin kuvvetiyle ölçeklemeyi, tam temsil
 * edilebilen farkı ve 24 bitlik mantis dönüşümünü kullanır.
 */
#include <stdint.h>

#define EKSI (UINT64_C(1) << 63)
#define BIR (UINT64_C(1) << 52)
#define SON (2047 * BIR)

extern void kdl_yazdir_hata(const char *metin);
extern void sis_cik(long long kod);
extern uint64_t kem_ondalik_bit(const char *s);

static _Noreturn void desteklenmiyor(void)
{
    kdl_yazdir_hata("kemgu: kesirli32 sabit donusumu desteklenmiyor");
    sis_cik(1);
    __builtin_trap();
}

static const char *rakamlar(const char *s)
{
    if (*s < '0' || *s > '9') return 0;
    do { ++s; } while (*s >= '0' && *s <= '9');
    return s;
}

int kdl_metin_kesirli_gecerli(const char *s)
{
    if (!s) return 0;
    s = rakamlar(s + (*s == '-'));
    if (s && *s == '.') s = rakamlar(s + 1);
    if (s && (*s == 'E' || *s == 'e')) {
        ++s;
        s = rakamlar(s + (*s == '+' || *s == '-'));
    }
    return s && !*s;
}

double kdl_metin_kesirli(const char *s)
{
    if (!kdl_metin_kesirli_gecerli(s)) return 0;
    uint64_t x = kem_ondalik_bit(s);
    if ((x & ~EKSI) >= SON) desteklenmiyor();
    union { uint64_t bit; double deger; } sonuc = { .bit = x };
    return sonuc.deger;
}

int __eqdf2(uint64_t a, uint64_t b)
{
    if ((a & ~EKSI) >= SON || (b & ~EKSI) >= SON) desteklenmiyor();
    if (a == b || !((a | b) & ~EKSI)) return 0;
    if ((a ^ b) & EKSI) return a & EKSI ? -1 : 1;
    return ((a > b) != !!(a & EKSI)) ? 1 : -1;
}

#define KIYAS(ad) int ad(uint64_t a, uint64_t b) __attribute__((alias("__eqdf2")));
KIYAS(__nedf2)
KIYAS(__gedf2)
KIYAS(__gtdf2)
KIYAS(__ltdf2)
KIYAS(__ledf2)

/* Doyan tamsayı dönüşümü NaN'ı bununla ayırır. */
int __unorddf2(uint64_t a, uint64_t b) { return (a & ~EKSI) > SON || (b & ~EKSI) > SON; }

/* m * 2^us tam temsil edilemiyorsa sessizce bit atma. */
static uint64_t kur(uint64_t m, int us)
{
    if (!m) return 0;
    while (m < BIR && us > -1074) { m <<= 1; --us; }
    while (m >= 2 * BIR || us < -1074) {
        if (m & 1) desteklenmiyor();
        m >>= 1;
        ++us;
    }
    if (us > 971) desteklenmiyor();
    return (uint64_t)(us + 1074) * BIR + m;
}

static int ac(uint64_t a, uint64_t *m)
{
    a &= ~EKSI;
    if (a >= SON) desteklenmiyor();
    *m = a < BIR ? a : (a % BIR) + BIR;
    return a < BIR ? -1074 : (int)(a >> 52) - 1075;
}

uint64_t __muldf3(uint64_t a, uint64_t b)
{
    uint64_t x, y;
    int i = ac(a, &x), j = ac(b, &y);
    if (x != BIR && y != BIR) desteklenmiyor();
    return ((a ^ b) & EKSI) | kur(x == BIR ? y : x, i + j + 52);
}

uint64_t __adddf3(uint64_t a, uint64_t b)
{
    if (!(a & ~EKSI)) return b;
    if (!(b & ~EKSI)) return a;
    if ((a & ~EKSI) < (b & ~EKSI)) { uint64_t t = a; a = b; b = t; }
    uint64_t x, y;
    int i = ac(a, &x), j = ac(b, &y);
    if (i - j > 10) desteklenmiyor();
    x <<= i - j;
    uint64_t m = ((a ^ b) & EKSI) ? x - y : x + y;
    return m ? (a & EKSI) | kur(m, j) : 0;
}

uint64_t __subdf3(uint64_t a, uint64_t b)
{
    return __adddf3(a, b ^ EKSI);
}

uint64_t __floatdidf(int64_t a)
{
    if (a < 0 || a > (1 << 24)) desteklenmiyor();
    return kur((uint64_t)a, 0);
}

int64_t __fixdfdi(uint64_t a)
{
    uint64_t x;
    int us = ac(a, &x);
    if ((a & EKSI) || us > -29) desteklenmiyor();
    return us <= -64 ? 0 : (int64_t)(x >> -us);
}
