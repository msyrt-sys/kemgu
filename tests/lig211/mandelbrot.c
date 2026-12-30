#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#ifndef KISIT
#define KISIT
#endif

static int64_t hesapla(int n) {
    int64_t toplam = 0;
    int y = 0;
    while (y < n) {
        double b = 2.0 * ((double)(y)) / ((double)(n)) - 1.0;
        int x = 0;
        while (x < n) {
            double a = 3.0 * ((double)(x)) / ((double)(n)) - 2.0;
            double u = 0.0;
            double v = 0.0;
            int tur = 0;
            while (tur < 80 && u*u + v*v <= 4.0) {
                double yeni = u*u - v*v + a;
                v = 2.0*u*v + b;
                u = yeni;
                ++tur;
            }
            toplam = toplam + ((int64_t)(tur)) * ((int64_t)(1 + x % 29));
            ++x;
        }
        ++y;
    }
    return toplam;
}

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    long n = strtol(argv[1], NULL, 10);
    if (n < 1 || n > 4096) return 2;
    printf("%lld\n", (long long)hesapla((int)n));
    return 0;
}
