#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#ifndef KISIT
#define KISIT
#endif

static void yay(const double *KISIT a, double *KISIT b, int n) {
    int y = 1;
    while (y < n-1) {
        int i = y*n + 1;
        while (i < (y+1)*n - 1) {
            b[i] = (a[i-1] + a[i+1] + a[i-n] + a[i+n]) * 0.25;
            ++i;
        }
        ++y;
    }
}

static int64_t hesapla(int n) {
    int m = n*n;
    double *KISIT a = malloc(sizeof *a * (m));
    if (!a) abort();
    double *KISIT b = malloc(sizeof *b * (m));
    if (!b) abort();
    int i = 0;
    while (i < m) {
        a[i] = ((double)(i % 71));
        b[i] = ((double)(i % 71));
        ++i;
    }
    int tur = 0;
    while (tur < 40) {
        yay(a, b, n);
        yay(b, a, n);
        ++tur;
    }
    double toplam = 0.0;
    i = 0;
    while (i < m) {
        toplam = toplam + a[i] * ((double)(1 + i % 17));
        ++i;
    }
    free(a);
    free(b);
    return ((int64_t)(toplam * 10000.0));
}

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    long n = strtol(argv[1], NULL, 10);
    if (n < 1 || n > 1024) return 2;
    printf("%lld\n", (long long)hesapla((int)n));
    return 0;
}
