// Hesaplar işaretsiz 32 bitte sarar. Dar göze her yazmada kırpılır.
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

typedef struct { void *v; int32_t n, kap, en; void *bolge; } Dizi;
extern int32_t kat276(void *, Dizi *, Dizi *, Dizi *, int32_t);
extern int32_t yaz276(void *, Dizi *, Dizi *, int32_t);
extern int32_t ara276(void *, Dizi *, int32_t);

static uint32_t iz[16];

static void bildir(int s) {
    (void)s;
    _exit(write(STDOUT_FILENO, iz, sizeof iz) == sizeof iz ? 86 : 87);
}

static int panik(char kip, int n) {
    Dizi a = {iz, n, 16, 4, NULL};
    Dizi b = {iz, 16, 16, 4, NULL};
    for (int i = 0; i < 16; ++i) iz[i] = 1;
    signal(SIGABRT, bildir);
    if (kip == 'k') kat276(NULL, &b, &b, &a, 8);
    if (kip == 'a') ara276(NULL, &a, 16);
    if (kip == 'y') yaz276(NULL, &a, &b, n);
    return 5;
}

static void koy(Dizi *d, int i, uint32_t x) {
    if (d->en == 1) ((uint8_t *)d->v)[i] = (uint8_t)x;
    if (d->en == 2) ((uint16_t *)d->v)[i] = (uint16_t)x;
    if (d->en == 4) ((uint32_t *)d->v)[i] = x;
}

static uint32_t al(Dizi *d, int i) {
    if (d->en == 1) return ((uint8_t *)d->v)[i];
    if (d->en == 2) return ((uint16_t *)d->v)[i];
    return ((uint32_t *)d->v)[i];
}

int main(int argc, char **argv) {
    if (argc == 3) return panik(argv[1][0], atoi(argv[2]));
    if (ara276(NULL, NULL, 4) != -1 || yaz276(NULL, NULL, NULL, 4) != 0 ||
        kat276(NULL, NULL, NULL, NULL, 4) != 4) return 6;
    uint32_t tohum = 276;
    Dizi a = {malloc(64), 16, 16, 4, NULL}, b = {malloc(64), 16, 16, 4, NULL};
    if (!a.v || !b.v) return 7;
    for (int t = 0; t < 12000; ++t) {
        a.en = 1 << (t % 3);
        b.en = 1 << ((t / 3) % 3);
        Dizi *y = t % 2 ? &b : &a;
        uint32_t x[16], diger[16], *r = t % 2 ? diger : x;
        uint32_t maske = UINT32_MAX >> (32 - 8*a.en);
        for (int i = 0; i < 16; ++i) {
            tohum = tohum*1664525u + 1013904223u;
            koy(&a, i, tohum);
            koy(&b, i, ~tohum);
            x[i] = al(&a, i);
            diger[i] = al(&b, i);
        }
        int n = (t / 9) % 9;
        uint32_t toplam = 0;
        for (int i = 0; i < n; ++i) toplam += r[i];
        for (int i = 0; i < n; ++i) x[i+n] = (x[i]+toplam) & maske;
        if (kat276(NULL, &a, y, &a, n) != n) return 10;
        for (int i = 0; i < 16; ++i) if (al(&a, i) != x[i]) return 11;
        n = (t / 9) % 16;
        for (int i = n; i > 0; --i) x[i] = (x[i]+r[i-1]) & maske;
        for (int i = 1; i <= n; ++i) x[i] = (x[i]+x[i-1]) & maske;
        if ((uint32_t)yaz276(NULL, &a, y, n) != x[n]) return 12;
        for (int i = 0; i < 16; ++i) if (al(&a, i) != x[i]) return 13;
        if (n < 15) { x[n] = 7; koy(&a, n, 7); }
        int yer = -1;
        for (int i = 0; i < 16; ++i) {
            if (x[i] == 7) { yer = i; break; }
            x[i] = (x[i]+1) & maske;
        }
        if (ara276(NULL, &a, 16) != yer) return 14;
        for (int i = 0; i < 16; ++i) if (al(&a, i) != x[i]) return 15;
    }
    free(a.v);
    free(b.v);
    puts("12000");
    return 0;
}
