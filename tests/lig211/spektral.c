#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#ifndef KISIT
#define KISIT
#endif

static void çarp(const double *KISIT a, double *KISIT b, int n, int ters) {
    int i = 0;
    while (i < n) {
        double toplam = 0.0;
        int j = 0;
        while (j < n) {
            int sıra = i;
            if (ters != 0) { sıra = j; }
            int payda = (i+j)*(i+j+1)/2 + sıra + 1;
            toplam = toplam + a[j] / ((double)(payda));
            ++j;
        }
        b[i] = toplam;
        ++i;
    }
}

static int64_t hesapla(int n) {
    double *KISIT a = malloc(sizeof *a * (n));
    if (!a) abort();
    double *KISIT b = malloc(sizeof *b * (n));
    if (!b) abort();
    int i = 0;
    while (i < n) {
        a[i] = 1.0;
        b[i] = 0.0;
        ++i;
    }
    int tur = 0;
    while (tur < 10) {
        çarp(a, b, n, 0);
        çarp(b, a, n, 1);
        ++tur;
    }
    double üst = 0.0;
    double alt = 0.0;
    i = 0;
    while (i < n) {
        üst = üst + a[i]*a[i];
        alt = alt + b[i]*b[i];
        ++i;
    }
    double oran = üst/alt;
    double kök = 1.0;
    i = 0;
    while (i < 12) {
        kök = (kök + oran/kök) * 0.5;
        ++i;
    }
    free(a);
    free(b);
    return ((int64_t)(kök * 1000000000.0));
}

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    long n = strtol(argv[1], NULL, 10);
    if (n < 1 || n > 4096) return 2;
    printf("%lld\n", (long long)hesapla((int)n));
    return 0;
}
