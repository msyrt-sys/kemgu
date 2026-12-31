#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#ifndef KISIT
#define KISIT
#endif

static int64_t hesapla(int n) {
    uint8_t *KISIT kaynak = malloc(sizeof *kaynak * (n));
    if (!kaynak) abort();
    uint8_t *KISIT paket = malloc(sizeof *paket * (2*n));
    if (!paket) abort();
    uint8_t *KISIT açılan = malloc(sizeof *açılan * (n));
    if (!açılan) abort();
    int i = 0;
    while (i < n) {
        int x = (i % 29) * 7;
        if (i % 113 == 0) { x = i % 251; }
        kaynak[i] = ((uint8_t)(x));
        açılan[i] = 0;
        ++i;
    }
    int boy = 0;
    i = 0;
    while (i < n) {
        int uzak = 0;
        int uzun = 0;
        int d = 1;
        while (d <= 64 && d <= i) {
            int k = 0;
            while (k < 255 && i+k < n && kaynak[i+k] == kaynak[i+k-d]) {
                ++k;
            }
            if (k > uzun) {
                uzun = k;
                uzak = d;
            }
            ++d;
        }
        // Sıfır uzaklık tek düz baytı gösterir.
        if (uzun < 3) {
            paket[boy] = 0;
            paket[boy+1] = kaynak[i];
            ++i;
        }
        else {
            paket[boy] = ((uint8_t)(uzak));
            paket[boy+1] = ((uint8_t)(uzun));
            i = i + uzun;
        }
        boy = boy + 2;
    }
    int p = 0;
    i = 0;
    while (p < boy) {
        int geri = ((int)(paket[p]));
        int sayı = ((int)(paket[p+1]));
        if (geri == 0) {
            açılan[i] = ((uint8_t)(sayı));
            ++i;
        }
        else {
            int j = 0;
            while (j < sayı) {
                açılan[i] = açılan[i-geri];
                ++i;
                ++j;
            }
        }
        p = p + 2;
    }
    int64_t toplam = ((int64_t)(boy));
    i = 0;
    while (i < n) {
        if (kaynak[i] != açılan[i]) { toplam = -1; }
        if (toplam >= 0) { toplam = toplam + ((int64_t)(açılan[i])) * ((int64_t)(1 + i % 43)); }
        ++i;
    }
    free(kaynak);
    free(paket);
    free(açılan);
    return toplam;
}

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    long n = strtol(argv[1], NULL, 10);
    if (n < 1 || n > 4194304) return 2;
    printf("%lld\n", (long long)hesapla((int)n));
    return 0;
}
