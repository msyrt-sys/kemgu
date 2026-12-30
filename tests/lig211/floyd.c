#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#ifndef KISIT
#define KISIT
#endif

static int64_t hesapla(int n) {
    int m = n*n;
    int *KISIT a = malloc(sizeof *a * (m));
    if (!a) abort();
    int i = 0;
    while (i < m) {
        if (i/n == i%n) { a[i] = 0; }
        else { a[i] = 1 + (i*127 + i/13) % 997; }
        ++i;
    }
    int k = 0;
    while (k < n) {
        i = 0;
        while (i < n) {
            int sol = a[i*n+k];
            int j = 0;
            while (j < n) {
                int yol = sol + a[k*n+j];
                if (yol < a[i*n+j]) { a[i*n+j] = yol; }
                ++j;
            }
            ++i;
        }
        ++k;
    }
    int64_t toplam = 0;
    i = 0;
    while (i < m) {
        toplam = toplam + ((int64_t)(a[i])) * ((int64_t)(i % 31 + 1));
        ++i;
    }
    free(a);
    return toplam;
}

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    long n = strtol(argv[1], NULL, 10);
    if (n < 1 || n > 1024) return 2;
    printf("%lld\n", (long long)hesapla((int)n));
    return 0;
}
