/* Konuk ELF paketinin sayısal işlemleri. Yuva ve yordam sınırında ham
 * bitler taşınır. Aritmetik x86-64'te SSE2, ARM64'te skaler FP kullanır. */
#include <stdint.h>

typedef union { uint32_t bit; float x; } Dar;
typedef union { uint64_t bit; double x; } Genis;

extern uint64_t kem_ondalik_bit(const char *);
extern void kem_ondalik_kisa(uint64_t, char *);
extern void kdl_yazdir_metin(const char *);

/* Dalga 53 ayrıştırıcısına yalnız sonlandırılmış, denetlenmiş sabit gelir. */
uint64_t ir_sabit_bit(const char *s, int tur)
{
    Genis a = {.bit = kem_ondalik_bit(s)};
    if (tur == 33) return (Dar){.x = (float)a.x}.bit;
    return a.bit;
}

void ir_kesir_yaz(uint64_t bit)
{
    char s[32];
    kem_ondalik_kisa(bit, s);
    kdl_yazdir_metin(s);
}

/* LLVM ordered kıyaslarında NaN ile one dahil bütün sonuçlar yanlıştır. */
#define ISLEMLER(T, A, B) \
    switch (op) { \
    case 1: return (T){.x = A + B}.bit; \
    case 2: return (T){.x = A - B}.bit; \
    case 3: return (T){.x = A * B}.bit; \
    case 4: return (T){.x = A / B}.bit; \
    case 5: return A == B; \
    case 6: return A < B || A > B; \
    case 7: return A < B; \
    case 8: return A <= B; \
    case 9: return A > B; \
    case 10: return A >= B; \
    case 11: return (T){.x = (int32_t)a}.bit; \
    case 12: return (T){.x = (int64_t)a}.bit; \
    case 13: return (uint32_t)(int32_t)A; \
    case 14: return (uint64_t)(int64_t)A; \
    case 15: return (T){.x = (uint32_t)a}.bit; \
    case 16: return (T){.x = a}.bit; \
    case 17: return (uint32_t)A; \
    case 18: return (uint64_t)A; \
    default: __builtin_trap(); \
    }

/* `llvm.fpto{s,u}i.sat`: sınıra doyar, NaN 0. Sonuç hedef genişliğe kırpılmış ham bittir. */
static uint64_t doyur(double x, int bit, int isaretsiz)
{
    uint64_t hepsi = ~(uint64_t)0 >> (64 - bit), ust = hepsi >> !isaretsiz;
    double sinir = 2.0 * (double)((ust >> 1) + 1);      /* ust + 1, tam gösterilir */
    if (x != x) return 0;
    if (x >= sinir) return ust;
    if (isaretsiz) return x > 0 ? (uint64_t)x : 0;
    return x < -sinir ? ust + 1 : (uint64_t)(int64_t)x & hepsi;
}

uint64_t ir_kesir_islem(uint64_t a, uint64_t b, int op)
{
    if (op == 22) return a ^ (uint64_t)1 << 63;
    if (op == 23) return (uint32_t)a ^ (uint32_t)1 << 31;
    if (op >= 1024)                                     /* 1024 + 4 * hedef bit + 2 * dar kaynak + işaretsiz */
        return doyur(op & 2 ? (Dar){.bit = (uint32_t)a}.x : (Genis){.bit = a}.x, (op - 1024) >> 2, op & 1);
    Dar x = {.bit = (uint32_t)a}, y = {.bit = (uint32_t)b};
    Genis u = {.bit = a}, v = {.bit = b};
    if (op == 19) return (Genis){.x = x.x}.bit;
    if (op == 20) return (Dar){.x = (float)u.x}.bit;
    if (op > 32) {
        op -= 32;
        ISLEMLER(Dar, x.x, y.x)
    }
    ISLEMLER(Genis, u.x, v.x)
}
