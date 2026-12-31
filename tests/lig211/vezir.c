#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#ifndef KISIT
#define KISIT
#endif

static int64_t ara(int tümü, int sütun, int sol, int sağ) {
    if (sütun == tümü) { return 1; }
    int uygun = tümü ^ ((sütun | sol | sağ) & tümü);
    int64_t say = 0;
    while (uygun != 0) {
        int bit = uygun & (0 - uygun);
        uygun = uygun - bit;
        say = say + ara(tümü, sütun | bit, (sol | bit) << 1, (sağ | bit) >> 1);
    }
    return say;
}

static int64_t hesapla(int n) {
    return ara((1 << n) - 1, 0, 0, 0);
}

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    long n = strtol(argv[1], NULL, 10);
    if (n < 1 || n > 15) return 2;
    printf("%lld\n", (long long)hesapla((int)n));
    return 0;
}
