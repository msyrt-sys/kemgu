#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#ifndef KISIT
#define KISIT
#endif

static int64_t hesapla(int n) {
    int m = n*n;
    double *KISIT a = malloc(sizeof *a * (m));
    if (!a) abort();
    int i = 0;
    while (i < m) {
        double x = ((double)(i*31 % 89)) / 100.0;
        if (i/n == i%n) { x = x + ((double)(n)); }
        a[i] = x;
        ++i;
    }
    int k = 0;
    while (k < n) {
        i = k + 1;
        while (i < n) {
            double çarpan = a[i*n+k] / a[k*n+k];
            a[i*n+k] = çarpan;
            int j = k + 1;
            while (j < n) {
                a[i*n+j] = a[i*n+j] - çarpan * a[k*n+j];
                ++j;
            }
            ++i;
        }
        ++k;
    }
    double toplam = 0.0;
    i = 0;
    while (i < m) {
        toplam = toplam + a[i] * ((double)(1 + i % 17));
        ++i;
    }
    free(a);
    return ((int64_t)(toplam * 100000.0));
}

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    long n = strtol(argv[1], NULL, 10);
    if (n < 1 || n > 1024) return 2;
    printf("%lld\n", (long long)hesapla((int)n));
    return 0;
}
