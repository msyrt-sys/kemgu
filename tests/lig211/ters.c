#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#ifndef KISIT
#define KISIT
#endif

static int64_t hesapla(int n) {
    uint8_t *KISIT d = malloc(sizeof *d * (n));
    if (!d) abort();
    int i = 0;
    int durum = 31;
    while (i < n) {
        durum = (durum * 251 + 17) % 65521;
        d[i] = ((uint8_t)(durum % 4));
        ++i;
    }
    i = 0;
    while (i < n/2) {
        int j = n-1-i;
        uint8_t x = d[i];
        d[i] = 3 - d[j];
        d[j] = 3 - x;
        ++i;
    }
    if (n % 2 == 1) { d[i] = 3 - d[i]; }
    int64_t toplam = 0;
    i = 0;
    while (i < n) {
        toplam = toplam + ((int64_t)(d[i])) * ((int64_t)(i % 239 + 1));
        ++i;
    }
    free(d);
    return toplam;
}

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    long n = strtol(argv[1], NULL, 10);
    if (n < 1 || n > 16777216) return 2;
    printf("%lld\n", (long long)hesapla((int)n));
    return 0;
}
