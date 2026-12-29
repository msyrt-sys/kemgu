// Dar C karşılıkları yalnız burada üretilen girdi dilini işler.
// Ölçülen her çağrının sonucunu aynı döngüde tüket.
#include "kdl_bolge.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static char girdi[16384], bekle[16384];
static size_t boy;
static int kip;
static volatile int sec;

#ifdef JSON
extern const char *cevir187(KdlBolge *, const char *);
static void kur(void) {
    bekle[0] = '+';
    if (kip == 0) {
        memset(girdi + 1, 'a', 8192);
        girdi[0] = girdi[8193] = '"';
    } else {
        strcpy(girdi, "[");
        for (int i = 0; i < 256; ++i) strcat(girdi, "123,2.75,");
        strcat(girdi, "0]");
    }
    strcpy(bekle + 1, girdi);
    boy = strlen(girdi);
}

static const char *duz(char *s, char *t) {
    char *y = t;
    *y++ = '+';
    if (*s == '"') {
        *y++ = *s++;
        while (*s != '"') {
            if ((unsigned char)*s < 32 || *s == 92) abort();
            *y++ = *s++;
        }
        *y++ = *s++;
    } else {
        if (*s != '[') abort();
        *y++ = *s++;
        for (;;) {
            char *son;
            double x = strtod(s, &son);
            if (s == son) abort();
            y += sprintf(y, "%.17g", x);
            s = son;
            if (*s == ']') break;
            if (*s != ',') abort();
            *y++ = *s++;
        }
        *y++ = *s++;
    }
    if (*s) abort();
    *y = 0;
    return t;
}
static void islem(KdlBolge *b, int i) {
    char d[16384];
    girdi[1] = bekle[2] = kip ? '1' + i % 7 : 'a' + i % 23;
    const char *s = sec ? cevir187(b, girdi) : duz(girdi, d);
    if (strcmp(s, bekle)) abort();
}
#elif defined(KESIR)
#include <math.h>
extern const char *kesirli64_kisa(KdlBolge *, double);
static double sayilar[256];
static char cikti[256][48];
static void kur(void) {
    for (int i = 0; i < 256; ++i) {
        double x = kip ? ldexp(1.2345678901234567, 8*i - 1022) : (i + 1024) * 0.125;
        sayilar[i] = x;
        char tam[48];
        boy += snprintf(tam, sizeof tam, "%.17g", x);
        KdlBolge *b = kdl_bolge_olustur();
        strcpy(cikti[i], sec ? kesirli64_kisa(b, x) : tam);
        if (strtod(cikti[i], NULL) != x) abort();
        kdl_bolge_serbest(b);
    }
}
static void islem(KdlBolge *b, int i) {
    int j = i & 255;
    char d[48];
    const char *s;
    if (sec) s = kesirli64_kisa(b, sayilar[j]);
    else { snprintf(d, sizeof d, "%.17g", sayilar[j]); s = d; }
    if (strcmp(s, cikti[j])) abort();
}
#else
extern int bul187(KdlBolge *, const char *, const char *);
extern int say187bayt(KdlBolge *, const char *, const char *);
extern const char *esle187(KdlBolge *, const char *, const char *);

static void kur(void) {
    memset(girdi, 'a', 8192);
    strcat(girdi, "Z31");
    boy = strlen(girdi);
}
static void islem(KdlBolge *b, int i) {
    girdi[i % 8192] = 'b' + i % 7;
    int x = 0;
#ifdef ARAMA
    if (kip == 2) {
        if (sec) x = say187bayt(b, girdi, "Z");
        else for (size_t j = 0; j < boy; ++j) x += girdi[j] == 'Z';
        if (x != 1) abort();
    } else {
        const char *p = kip ? "Z" : "Z31";
        if (sec) x = bul187(b, girdi, p);
        else {
            size_t n = strlen(p);
            while (x + n <= boy && memcmp(girdi + x, p, n)) ++x;
        }
        if (x != 8192) abort();
    }
#else
    if (sec) {
        if (strcmp(esle187(b, girdi, "Z[0-9]{2}"), "8192,3")) abort();
    } else {
        while (x + 3 <= boy) {
            if (girdi[x] == 'Z' && girdi[x+1] >= '0' && girdi[x+1] <= '9'
                && girdi[x+2] >= '0' && girdi[x+2] <= '9') break;
            ++x;
        }
        if (x != 8192) abort();
    }
#endif
}
#endif

int main(int argc, char **argv) {
    if (argc != 4) return 1;
    sec = atoi(argv[1]);
    kip = atoi(argv[2]);
    int n = atoi(argv[3]);
    kur();
    clock_t bas = clock();
    for (int i = 0; i < n; ++i) {
        KdlBolge *b = sec ? kdl_bolge_olustur() : NULL;
        islem(b, i);
        if (b) kdl_bolge_serbest(b);
    }
    double sure = (double)(clock() - bas) / CLOCKS_PER_SEC;
    double toplam = (double)boy * n;
#ifdef KESIR
    toplam /= 256;
#endif
    printf("%.9f %.3f\n", sure, toplam / sure / 1e6);
    return 0;
}
