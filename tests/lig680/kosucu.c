// Aynı girdiyi iki derlemeye verir, bütün dizilerin son hâlini yazar. Panikte de yazar: önceki yazmalar kaybolamaz.
#include <setjmp.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct { void *veri; int boy, kapasite, en; void *bolge; } Dizi;
typedef int64_t (*Is)(void *, Dizi *, Dizi *, Dizi *, Dizi *, Dizi *, int, int);
extern Is isler[];
extern const int is_sayisi;

static sigjmp_buf geri;
static void dus(int s) { (void)s; siglongjmp(geri, 1); }
static uint32_t tohum;
static uint32_t zar(uint32_t n) { tohum = tohum*1664525u + 1013904223u; return (tohum >> 8) % n; }

static uint64_t karma(uint64_t h, const Dizi *d) {
    for (int i = 0; i < d->boy; ++i) {
        uint64_t v = 0;
        if (d->en == 4) { uint32_t w; memcpy(&w, (char *)d->veri + 4*i, 4); v = w; }
        else memcpy(&v, (char *)d->veri + 8*i, 8);
        // NaN'ın işareti ve yükü işlenen sırasına bağlıdır, değer sayılmaz.
        if ((v << 1) > 0xffe0000000000000u && d->bolge == NULL && d->kapasite < 0) v = 1;
        h = (h ^ v) * 1099511628211u;
        h ^= h >> 29;
    }
    return h;
}

int main(int argc, char **argv) {
    int tur = argc > 1 ? atoi(argv[1]) : 40;
    signal(SIGABRT, dus);
    for (int f = 0; f < is_sayisi; ++f) for (volatile int t = 0; t < tur; ++t) {
        tohum = (uint32_t)(f*7919 + t*104729 + 680);
        int n = (int)zar(t % 4 ? 24 : 70), m = (int)zar(12);
        if (t % 9 == 8) n = -(int)zar(3);
        Dizi d[5];
        for (int k = 0; k < 5; ++k) {
            int boy = t % 3 == 0 ? (int)zar(40) : 400 + (int)zar(4);
            if (t % 5 == 2 && n >= 0) boy = n;   // sınırın tam ucu
            int en = k == 2 || k == 3 ? 4 : 8;
            d[k] = (Dizi){malloc((size_t)(boy*en) + (boy == 0)), boy, k < 2 ? -1 : boy, en, NULL};
            for (int i = 0; i < boy; ++i) {
                if (k < 2) ((double *)d[k].veri)[i] = ((int)zar(4001) - 2000) / 512.0;
                else if (k < 4) ((int32_t *)d[k].veri)[i] = zar(9) ? (int)zar(60) - 5 : (int32_t)(tohum * 2654435761u);
                else ((int64_t *)d[k].veri)[i] = (int64_t)(((uint64_t)zar(1u << 24) << 40) ^ tohum);
            }
        }
        // Örtüşme: aynı tampon, ya da biri ötekinin içinden başlar.
        Dizi y[5];
        memcpy(y, d, sizeof y);
        int ort = (int)zar(5);
        if (ort == 1) { y[1] = y[0]; y[3] = y[2]; }
        if (ort == 2 && d[0].boy > 4 && d[2].boy > 4) {
            int o = 1 + (int)zar(4);
            y[1] = y[0]; y[1].veri = (double *)d[0].veri + o; y[1].boy -= o;
            y[3] = y[2]; y[3].veri = (int32_t *)d[2].veri + o; y[3].boy -= o;
        }
        int64_t r = 0;
        volatile int dustu = 0;
        if (sigsetjmp(geri, 1) == 0) r = isler[f](NULL, &y[0], &y[1], &y[2], &y[3], &y[4], n, m); else dustu = 1;
        uint64_t h = 14695981039346656037u;
        for (int k = 0; k < 5; ++k) { h = karma(h, &d[k]); free(d[k].veri); }
        printf("%d %d %d %lld %016llx\n", f, t, dustu, (long long)r, (unsigned long long)h);
    }
    return 0;
}
