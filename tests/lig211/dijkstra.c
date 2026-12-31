#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#ifndef KISIT
#define KISIT
#endif

static int64_t hesapla(int n) {
    int *KISIT uzak = malloc(sizeof *uzak * (n));
    if (!uzak) abort();
    int *KISIT düğüm = malloc(sizeof *düğüm * (4*n+1));
    if (!düğüm) abort();
    int *KISIT bedel = malloc(sizeof *bedel * (4*n+1));
    if (!bedel) abort();
    int i = 0;
    while (i < n) {
        uzak[i] = 1000000000;
        ++i;
    }
    i = 0;
    while (i < 4*n+1) {
        düğüm[i] = 0;
        bedel[i] = 0;
        ++i;
    }
    uzak[0] = 0;
    int boy = 1;
    while (boy > 0) {
        int u = düğüm[0];
        int maliyet = bedel[0];
        --boy;
        int son = bedel[boy];
        int kim = düğüm[boy];
        int p = 0;
        int çocuk = 1;
        while (çocuk < boy) {
            if (çocuk+1 < boy && bedel[çocuk+1] < bedel[çocuk]) { ++çocuk; }
            if (bedel[çocuk] >= son) { çocuk = boy; }
            else {
                bedel[p] = bedel[çocuk];
                düğüm[p] = düğüm[çocuk];
                p = çocuk;
                çocuk = 2*p+1;
            }
        }
        bedel[p] = son;
        düğüm[p] = kim;
        // Her düğümden dört kenar. Eski yığın kayıtlarını atla.
        if (maliyet == uzak[u]) {
            int k = 0;
            while (k < 4) {
                int v = (u*(1+16*k) + 1 + 73*k) % n;
                int yeni = maliyet + 1 + (u*31 + k*47) % 113;
                if (yeni < uzak[v]) {
                    uzak[v] = yeni;
                    p = boy;
                    ++boy;
                    while (p > 0 && bedel[(p-1)/2] > yeni) {
                        int üst = (p-1)/2;
                        bedel[p] = bedel[üst];
                        düğüm[p] = düğüm[üst];
                        p = üst;
                    }
                    bedel[p] = yeni;
                    düğüm[p] = v;
                }
                ++k;
            }
        }
    }
    int64_t toplam = 0;
    i = 0;
    while (i < n) {
        toplam = toplam + ((int64_t)(uzak[i])) * ((int64_t)(i % 97 + 1));
        ++i;
    }
    free(uzak);
    free(düğüm);
    free(bedel);
    return toplam;
}

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    long n = strtol(argv[1], NULL, 10);
    if (n < 1 || n > 1000000) return 2;
    printf("%lld\n", (long long)hesapla((int)n));
    return 0;
}
