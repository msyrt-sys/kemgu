// Yalnız tek süreçli --llvm ölçümü. Alt çağrının komutları çağırana eklenmez.
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

typedef struct {
    uint64_t komut, istek, bayt, buyume, birlesim;
} Sayim;
static Sayim tablo[EVRE][ISLEV];
static int evre, son;

int evre245(int yeni) {
    int eski = evre;
    evre = yeni;
    return eski;
}

void blok245(int no, int adet) {
    tablo[evre][no].komut += adet;
}

void sahip245(int no) { son = no; }

void olay245(int tur, uint64_t n) {
    Sayim *s = &tablo[evre][son];
    if (tur == 0) { s->istek++; s->bayt += n; }
    if (tur == 1) s->buyume++;
    if (tur == 2) s->birlesim++;
}

__attribute__((destructor)) static void yaz245(void) {
    FILE *f = fopen(getenv("D245_RAPOR"), "wb");
    if (!f || fwrite(tablo, sizeof tablo, 1, f) != 1 || fclose(f)) abort();
}
