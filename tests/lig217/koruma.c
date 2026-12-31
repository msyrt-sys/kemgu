// Yalnız deneydeki çağrı sözleşmeleri. Boy ve alan sınaması süreye dahil.
// Geçersiz kanıtta özgün giriş bütün dil denetimlerini korur.
#include <stdint.h>
#include <stdbool.h>
typedef int32_t I;
typedef struct { void *v; I n, kap, en; void *bolge; } Dizi;
#define ARG void *r, Dizi *x, Dizi *y, Dizi *a, Dizi *b, Dizi *z, I n
#define CAGIR r,x,y,a,b,z,n
#define SEC(ad) \
    extern I hizli_##ad(ARG), yavas_##ad(ARG); \
    I ad(ARG) { \
        if (uygun_##ad(CAGIR)) return hizli_##ad(CAGIR); \
        return yavas_##ad(CAGIR); \
    }

static bool alan(const Dizi *d, I n, I en) {
    return d && d->v && d->n>=n && d->en==en;
}

static bool ayrik(const Dizi *a, const Dizi *b) {
    uintptr_t p=(uintptr_t)a->v, q=(uintptr_t)b->v;
    return p<q ? q-p>=(uintptr_t)a->n*4 : p-q>=(uintptr_t)b->n*4;
}

static bool uygun_seyrek(ARG) {
    if (n<=0 || n==INT32_MAX || !alan(x,n+1,4) || !alan(z,n,4) ||
        !alan(y,0,4) || !alan(a,0,4) || !alan(b,0,4) ||
        !ayrik(z,x) || !ayrik(z,y)) return false;
    const I *satir=x->v, *sutun=y->v;
    I son=satir[n];
    if (son<0 || son>y->n || son>a->n) return false;
    // Monotonluk gerekmiyor. Tüm satır uçları [0,son] içinde olmalı.
    uint32_t hata=0;
    for (I i=0; i<n; ++i) hata|=(uint32_t)satir[i]>(uint32_t)son;
    for (I i=0; i<son; ++i) hata|=(uint32_t)sutun[i]>=(uint32_t)b->n;
    return !hata;
}
SEC(seyrek)

static bool uygun_fark(ARG) {
    // Yalnız 1..n sayacının +1 adımı işaretlendi.
    return n>=1 && n<INT32_MAX;
}
SEC(fark)

static bool uygun_fft(ARG) {
    // En geniş ara değer 4*n. m, adım ve bit terslemesi için ikinin kuvveti.
    return n>0 && n<=INT32_MAX/4 && !(n&(n-1)) &&
           alan(x,n,8) && alan(y,n,8) && alan(z,2*n,8);
}
SEC(fft)
