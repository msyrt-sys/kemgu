#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#ifndef KISIT
#define KISIT
#endif

static int64_t hesapla(int n) {
    // Dokuz baz, iki bit/baz. -1 kullanılmayan göze.
    int *KISIT anahtar = malloc(sizeof *anahtar * (524288));
    if (!anahtar) abort();
    int *KISIT adet = malloc(sizeof *adet * (524288));
    if (!adet) abort();
    int i = 0;
    while (i < 524288) {
        anahtar[i] = -1;
        adet[i] = 0;
        ++i;
    }
    int64_t durum = 17;
    int kod = 0;
    i = 0;
    while (i < n) {
        durum = durum * 48271 % 2147483647;
        kod = (kod * 4 + ((int)(durum % 4))) & 262143;
        if (i >= 8) {
            int yer = ((kod * 197) ^ (kod >> 7)) & 524287;
            while (anahtar[yer] != -1 && anahtar[yer] != kod) {
                yer = (yer + 1) & 524287;
            }
            anahtar[yer] = kod;
            adet[yer] = adet[yer] + 1;
        }
        ++i;
    }
    int64_t toplam = 0;
    i = 0;
    while (i < 524288) {
        toplam = toplam + ((int64_t)(adet[i])) * ((int64_t)(adet[i])) * ((int64_t)(anahtar[i]+1));
        ++i;
    }
    free(anahtar);
    free(adet);
    return toplam;
}

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    long n = strtol(argv[1], NULL, 10);
    if (n < 1 || n > 16777216) return 2;
    printf("%lld\n", (long long)hesapla((int)n));
    return 0;
}
