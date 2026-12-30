#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#ifndef KISIT
#define KISIT
#endif

static int64_t hesapla(int n) {
    double *KISIT x = malloc(sizeof *x * (8));
    if (!x) abort();
    double *KISIT y = malloc(sizeof *y * (8));
    if (!y) abort();
    double *KISIT vx = malloc(sizeof *vx * (8));
    if (!vx) abort();
    double *KISIT vy = malloc(sizeof *vy * (8));
    if (!vy) abort();
    double *KISIT kütle = malloc(sizeof *kütle * (8));
    if (!kütle) abort();
    int i = 0;
    while (i < 8) {
        x[i] = ((double)(i)) - 3.5;
        y[i] = ((double)(i*i % 7));
        vx[i] = ((double)(i % 3)) * 0.01;
        vy[i] = ((double)(i)) * 0.02;
        kütle[i] = 1.0 + ((double)(i))/10.0;
        ++i;
    }
    // Düzlemsel çekim, yakın karşılaşmalarda yumuşatma.
    int tur = 0;
    while (tur < n) {
        i = 0;
        while (i < 8) {
            int j = i+1;
            while (j < 8) {
                double dx = x[i] - x[j];
                double dy = y[i] - y[j];
                double r2 = dx*dx + dy*dy + 0.25;
                double r = 2.0;
                int adım = 0;
                while (adım < 10) {
                    r = 0.5 * (r + r2/r);
                    ++adım;
                }
                double etki = 0.0001 / (r2*r);
                vx[i] = vx[i] - dx*kütle[j]*etki;
                vy[i] = vy[i] - dy*kütle[j]*etki;
                vx[j] = vx[j] + dx*kütle[i]*etki;
                vy[j] = vy[j] + dy*kütle[i]*etki;
                ++j;
            }
            ++i;
        }
        i = 0;
        while (i < 8) {
            x[i] = x[i] + vx[i]*0.0001;
            y[i] = y[i] + vy[i]*0.0001;
            ++i;
        }
        ++tur;
    }
    double toplam = 0.0;
    i = 0;
    while (i < 8) {
        toplam = toplam + kütle[i]*(x[i]*x[i] + y[i]*y[i] + vx[i]*vx[i] + vy[i]*vy[i]);
        ++i;
    }
    free(x);
    free(y);
    free(vx);
    free(vy);
    free(kütle);
    return ((int64_t)(toplam * 1000000.0));
}

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    long n = strtol(argv[1], NULL, 10);
    if (n < 1 || n > 200000) return 2;
    printf("%lld\n", (long long)hesapla((int)n));
    return 0;
}
