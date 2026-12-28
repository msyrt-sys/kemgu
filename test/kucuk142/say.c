/* Yalnız ölçülen derleyicinin geçici IR'ına bağlanır. */
#include <stdio.h>
#include <stdlib.h>

static unsigned long toplam[7], dugum[2][8192], en_cok[2];

void say142(int tur, int n) {
    if (tur < 0 || tur >= 7) abort();
    ++toplam[tur];
    if (tur == 0 || tur == 4) {
        int i = tur == 4;
        if (n < 0 || n >= 8192) abort();
        if (++dugum[i][n] > en_cok[i]) en_cok[i] = dugum[i][n];
    }
}

__attribute__((destructor)) static void son(void) {
    fprintf(stderr, "K142 %lu %lu %lu %lu %lu %lu %lu %lu %lu\n",
            toplam[0], en_cok[0], toplam[1], toplam[2], toplam[3],
            toplam[4], en_cok[1], toplam[5], toplam[6]);
}
