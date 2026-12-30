#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#ifndef KISIT
#define KISIT
#endif

static int64_t hesapla(int n) {
    uint8_t *KISIT met = malloc(sizeof *met * (n));
    if (!met) abort();
    int i = 0;
    int durum = 41;
    while (i < n) {
        durum = (durum * 251 + 17) % 65521;
        int kod = 97 + durum % 26;
        if (durum % 7 == 0) { kod = 32; }
        if (durum % 79 == 0) { kod = 10; }
        met[i] = ((uint8_t)(kod));
        ++i;
    }
    int önce = 0;
    int64_t sayı = 0;
    int64_t toplam = 0;
    i = 0;
    while (i < n) {
        if (met[i] <= 32) { önce = 0; }
        else {
            if (önce == 0) {
                ++sayı;
                toplam = toplam + ((int64_t)(met[i]));
            }
            önce = 1;
        }
        ++i;
    }
    free(met);
    return sayı * 1000000000 + toplam;
}

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    long n = strtol(argv[1], NULL, 10);
    if (n < 1 || n > 16777216) return 2;
    printf("%lld\n", (long long)hesapla((int)n));
    return 0;
}
