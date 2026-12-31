#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#ifndef KISIT
#define KISIT
#endif

static int64_t hesapla(int n) {
    int *KISIT p = malloc(sizeof *p * (n));
    if (!p) abort();
    int *KISIT q = malloc(sizeof *q * (n));
    if (!q) abort();
    int *KISIT sayaç = malloc(sizeof *sayaç * (n));
    if (!sayaç) abort();
    int i = 0;
    while (i < n) {
        p[i] = i;
        q[i] = 0;
        sayaç[i] = 0;
        ++i;
    }
    int r = n;
    int işaret = 1;
    int64_t toplam = 0;
    int tepe = 0;
    int sür = 1;
    while (sür == 1) {
        while (r > 1) {
            sayaç[r-1] = r;
            --r;
        }
        int ters = 0;
        if (p[0] != 0) {
            i = 0;
            while (i < n) {
                q[i] = p[i];
                ++i;
            }
            while (q[0] != 0) {
                int j = q[0];
                i = 0;
                while (i < j) {
                    int x = q[i];
                    q[i] = q[j];
                    q[j] = x;
                    ++i;
                    --j;
                }
                ++ters;
            }
        }
        if (ters > tepe) { tepe = ters; }
        toplam = toplam + ((int64_t)(işaret * ters));
        işaret = 0 - işaret;
        int dön = 1;
        while (r < n && dön == 1) {
            int baş = p[0];
            i = 0;
            while (i < r) {
                p[i] = p[i+1];
                ++i;
            }
            p[r] = baş;
            sayaç[r] = sayaç[r] - 1;
            if (sayaç[r] > 0) { dön = 0; }
            else { ++r; }
        }
        if (r == n) { sür = 0; }
    }
    free(p);
    free(q);
    free(sayaç);
    return toplam * 1000 + ((int64_t)(tepe));
}

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    long n = strtol(argv[1], NULL, 10);
    if (n < 1 || n > 11) return 2;
    printf("%lld\n", (long long)hesapla((int)n));
    return 0;
}
