#include "ortak.h"
typedef struct {
    int gel, sure, onem, sinir, ilk, son, kalan, sira;
} Is;
static Is d[10000];
static int n;
static void kos(const char *kip, int tur, int dilim) {
    puts(kip);
    int saat = 0, bosta = 0, gecis = 0, once = -1, sonraki = 0, say = 0;
    for (int i = 0; i < n; i++) {
        d[i].kalan = d[i].sure;
        d[i].ilk = -1;
    }
    for (int biten = 0; biten < n;) {
        while (sonraki < n && d[sonraki].gel <= saat)
            d[sonraki++].sira = say++;
        int aday = -1, en = 0;
        for (int i = 0; i < sonraki; i++)
            if (d[i].kalan) {
                int puan = tur == 1   ? d[i].sure
                           : tur == 2 ? d[i].onem
                           : tur == 3 ? d[i].sinir
                                      : d[i].sira;
                if (aday < 0 || puan < en) {
                    aday = i;
                    en = puan;
                }
            }
        if (aday < 0) {
            bosta += d[sonraki].gel - saat;
            saat = d[sonraki].gel;
            once = -1;
            continue;
        }
        if (once != -1 && once != aday)
            gecis++;
        once = aday;
        Is *a = &d[aday];
        if (a->ilk < 0)
            a->ilk = saat;
        int t = dilim && dilim < a->kalan ? dilim : a->kalan;
        saat += t;
        a->kalan -= t;
        while (sonraki < n && d[sonraki].gel <= saat)
            d[sonraki++].sira = say++;
        if (a->kalan)
            a->sira = say++;
        else {
            a->son = saat;
            biten++;
        }
    }
    long long bek = 0, yan = 0, don = 0;
    int gec = 0, uzun = 0;
    for (int i = 0; i < n; i++) {
        Is a = d[i];
        int y = a.ilk - a.gel, b = a.son - a.gel - a.sure;
        printf("%d %d %d %d\n", i, y, b, a.son);
        bek += b;
        yan += y;
        don += a.son - a.gel;
        gec += a.son > a.sinir;
        if (b > uzun)
            uzun = b;
    }
    printf("%d %d %d %lld %lld %lld %d %d\n", saat, bosta, gecis, bek, yan, don, gec, uzun);
}
int main(int argc, char **argv) {
    if (argc != 2)
        return 2;
    FILE *f = ac(argv[1], "rb");
    char *s = NULL;
    size_t cap = 0;
    while (satir(f, &s, &cap)) {
        if (!*s || *s == '#')
            continue;
        if (n >= 10000)
            return 1;
        Is *a = &d[n++];
        if (sscanf(s, "%d%d%d%d", &a->gel, &a->sure, &a->onem, &a->sinir) != 4)
            return 1;
    }
    free(s);
    fclose(f);
    kos("FCFS", 0, 0);
    kos("SJF", 1, 0);
    kos("PRI", 2, 0);
    kos("EDF", 3, 0);
    kos("RR2", 0, 2);
    kos("RR5", 0, 5);
    return 0;
}
