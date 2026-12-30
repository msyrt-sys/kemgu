#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#ifndef KISIT
#define KISIT
#endif

static int64_t hesapla(int n) {
    int *KISIT kod = malloc(sizeof *kod * (257));
    if (!kod) abort();
    int i = 0;
    while (i < 257) {
        kod[i] = (i*83 + i/3 + n) % 256;
        ++i;
    }
    int64_t toplam = 0;
    int x = 7;
    int tur = 0;
    while (tur < n) {
        int pc = 0;
        while (pc < 257) {
            int komut = kod[pc];
            int y = komut >> 3;
            ++pc;
            switch (komut & 7) {
                case 0: x = x + y; break;
                case 1: x = x ^ y; break;
                case 2: x = x * (y + 1); break;
                case 3: x = x >> 1; break;
                case 4: x = x | y; break;
                case 5: x = x * 3 + y; break;
                case 6: if ((x & 1) == 0) { ++pc; } break;
                default: x = x ^ (x << 3); break;
            }
            x = x & 1048575;
        }
        toplam = toplam + ((int64_t)(x));
        ++tur;
    }
    free(kod);
    return toplam;
}

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    long n = strtol(argv[1], NULL, 10);
    if (n < 1 || n > 1000000) return 2;
    printf("%lld\n", (long long)hesapla((int)n));
    return 0;
}
