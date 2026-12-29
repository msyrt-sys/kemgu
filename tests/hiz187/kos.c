// KEMGU işlevlerinde ilk bağımsız değişken çağıranın bölgesidir.
// Her satır için ayrı bölge aç, çıktı tüketildikten sonra kapat.
#include "kdl_bolge.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static uint64_t is[16];
void say187(int i) { is[i]++; }

#ifdef JSON
extern const char *cevir187(KdlBolge *, const char *);
extern double sayi187(KdlBolge *, const char *);
static void dene(KdlBolge *b, char *s) {
    puts(cevir187(b, s));
    if (*s == '-' || (*s >= '0' && *s <= '9'))
        printf("%a\n", sayi187(b, s));
}
#endif

int main(int argc, char **argv) {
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
        for (int i = 0; i < 16; ++i)
            fprintf(stderr, "%llu ", (unsigned long long)is[i]);
        fputc('\n', stderr);
    }
    return ferror(stdin) || ferror(stdout);
}
