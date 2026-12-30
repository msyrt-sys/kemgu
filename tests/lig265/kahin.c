// Toplama mod 2^32. Kırpma öncesinde aynı bitleri işaretli yorumla.
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

typedef struct { uint32_t *v; int32_t n, kap, en; void *bolge; } Dizi;
extern int32_t satir265(void *, Dizi *, Dizi *, int32_t);
extern void kirp265(void *, Dizi *, int32_t), tur265(void *, Dizi *, int32_t);

static uint32_t iz[16];

static void bildir(int s) {
    (void)s;
    _exit(write(STDOUT_FILENO, iz, sizeof iz) == sizeof iz ? 86 : 87);
}

int main(int argc, char **argv) {
    Dizi a = {iz, 16, 16, 4, NULL};
    uint32_t y[16], bek[16], tohum = 265;
    Dizi b = {y, 16, 16, 4, NULL};
    if (argc == 3) {
        signal(SIGABRT, bildir);
        a.n = atoi(argv[2]);
        for (int j = 0; j < 16; ++j) iz[j] = 20;
        // Üst uç + 1 saracağı için satırın yavaş kopyası çalışır.
        switch (argv[1][0]) {
        case 's': satir265(NULL, &a, &a, INT32_MAX); break;
        case 'k': kirp265(NULL, &a, 16); break;
        case 't': tur265(NULL, &a, 2); break;
        default: return 9;
        }
        return 8;
    }
    for (int i = 0; i < 100000; ++i) {
        for (int j = 0; j < 16; ++j) {
            tohum = tohum * 1664525u + 1013904223u;
            bek[j] = iz[j] = i < 32 ? (uint32_t)(i - 12) : tohum;
            y[j] = ~tohum;
        }
        int n = (int)((tohum >> 16) % 19) - 3;
        for (int j = 1; j <= n; ++j) bek[j] += (i & 1 ? bek : y)[j-1];
        if (satir265(NULL, i & 1 ? &a : &b, &a, n) != (n > 0 ? n+1 : 1)
            || memcmp(iz, bek, sizeof iz)) return 1;
        kirp265(NULL, &a, n);
        for (int j = 0; j < n; ++j) {
            int32_t x = (int32_t)bek[j];
            bek[j] = (uint32_t)(x > 13 ? 13 : x < -7 ? -7 : x);
        }
        if (memcmp(iz, bek, sizeof iz)) return 2;
        tur265(NULL, &a, n);
        if (n > 0) for (int j = 0; j < 3; ++j) bek[j] += (uint32_t)n;
        if (memcmp(iz, bek, sizeof iz)) return 3;
    }
    puts("100000");
}
