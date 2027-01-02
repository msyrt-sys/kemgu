// KEMGU işlevlerinde ilk bağımsız değişken çağıranın bölgesidir.
// Her satır için ayrı bölge aç, çıktı tüketildikten sonra kapat.
#include "kdl_bolge.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static uint64_t is[18];
static int tum;
void say187(int i) { is[i]++; }

#ifdef KESIR
#include <math.h>

extern const char *kesirli64_kisa(KdlBolge *, double);
extern const char *kesirli32_kisa(KdlBolge *, float);
extern const char *json_kesirli(KdlBolge *, double);
extern const char *kdl_kesirli_metin_r(KdlBolge *, double);
extern double oku187(KdlBolge *, const char *);

static void dene(KdlBolge *b, char *s) {
    int dar = *s == 'f';
    double x = strtod(s + 1, NULL);
    const char *sonuc = dar ? kesirli32_kisa(b, (float)x) : kesirli64_kisa(b, x);
    char tam[48], *son;
    snprintf(tam, sizeof tam, "%.17g", x);
    double y = strtod(sonuc, &son);
    double z = oku187(b, sonuc);
    if (*son || son == sonuc || strtod(tam, NULL) != x || signbit(y) != signbit(x)
        || (dar ? (strtof(sonuc, NULL) != x || (float)z != x) : (y != x || z != x))) {
        fprintf(stderr, "gidiş dönüş %s %s -> %s -> %a / %a\n", s, tam, sonuc, y, z);
        exit(4);
    }
    if (tum) {
        const char *yeni = json_kesirli(b, x);
        const char *eski = kdl_kesirli_metin_r(b, x);
        if (strcmp(eski, yeni)) {
            fprintf(stderr, "JSON %a %s != %s\n", x, eski, yeni);
            exit(5);
        }
    }
    puts(sonuc);
}
#endif

#ifdef JSON
extern const char *cevir187(KdlBolge *, const char *);
extern double sayi187(KdlBolge *, const char *);
extern int bellek187(KdlBolge *, const char *, int);
static int bellek;
static void dene(KdlBolge *b, char *s) {
    if (bellek) {
        uint64_t once = kdl_bolge_kullanim(b);
        int n = bellek187(b, s, 100);
        printf("%d %llu\n", n / 100, (unsigned long long)(kdl_bolge_kullanim(b) - once) / 100);
        return;
    }
    puts(cevir187(b, s));
    if (*s == '-' || (*s >= '0' && *s <= '9'))
        printf("%a\n", sayi187(b, s));
}
#endif

#if defined(ARAMA) || defined(REGEX)
extern int bul187(KdlBolge *, const char *, const char *);
extern int say187bayt(KdlBolge *, const char *, const char *);
extern const char *tum187(KdlBolge *, const char *, const char *);
extern const char *esle187(KdlBolge *, const char *, const char *);
static void dene(KdlBolge *b, char *s) {
    char *p = strchr(s, '\t');
    if (!p) exit(3);
    *p++ = 0;
#ifdef ARAMA
    int i = bul187(b, s, p);
    printf("%d,%d\n", i, say187bayt(b, s, p));
#else
    puts(tum ? tum187(b, s, p) : esle187(b, s, p));
#endif
}
#endif

int main(int argc, char **argv) {
    tum = argc > 1 && !strcmp(argv[1], "tum");
#ifdef JSON
    bellek = argc > 1 && !strcmp(argv[1], "bellek");
#endif
    char s[65536];
    while (fgets(s, sizeof s, stdin)) {
        char *son = strchr(s, '\n');
        if (!son) return 2;
        *son = 0;
        KdlBolge *b = kdl_bolge_olustur();
        dene(b, s);
        kdl_bolge_serbest(b);
    }
    if (argc > 1 && !strcmp(argv[1], "say")) {
        for (int i = 0; i < 18; ++i)
            fprintf(stderr, "%llu ", (unsigned long long)is[i]);
        fputc('\n', stderr);
    }
    return ferror(stdin) || ferror(stdout);
}
