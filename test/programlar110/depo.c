#include "ortak.h"
typedef long long Sayi;
typedef struct {
    int k;
    Sayi v;
} Kayit;
typedef struct {
    Kayit d[8192];
    int n;
} Tablo;
static Tablo t, eski;
static int islem;
static int bul(int k) {
    int i = 0, j = t.n;
    while (i < j) {
        int m = (i + j) / 2;
        if (t.d[m].k < k)
            i = m + 1;
        else
            j = m;
    }
    return i;
}
static void sakla(char *yol) {
    FILE *f = ac(yol, "wb");
    fprintf(f, "K110\n");
    for (int i = 0; i < t.n; i++)
        fprintf(f, "%d %lld\n", t.d[i].k, t.d[i].v);
    if (fclose(f))
        exit(3);
}
static void yukle(char *yol) {
    FILE *f = fopen(yol, "rb");
    if (!f) {
        puts("!");
        return;
    }
    char bas[16];
    if (!fgets(bas, sizeof bas, f) || !ES(bas, "K110\n"))
        exit(4);
    t.n = 0;
    Kayit v;
    while (fscanf(f, "%d%lld", &v.k, &v.v) == 2) {
        if (t.n >= 8192)
            exit(4);
        t.d[t.n++] = v;
    }
    fclose(f);
}
int main(int argc, char **argv) {
    if (argc != 3 || ES(argv[1], argv[2]))
        return 2;
    FILE *f = ac(argv[1], "rb");
    char *s = NULL;
    size_t cap = 0;
    while (satir(f, &s, &cap)) {
        char a[16], art;
        int k = 0;
        Sayi v = 0;
        int n = sscanf(s, "%15s%d%lld %c", a, &k, &v, &art);
        if (n < 1)
            continue;
        int i = bul(k), var = i < t.n && t.d[i].k == k;
        if (n == 1 && ES(a, "begin") && !islem) {
            eski = t;
            islem = 1;
        } else if (n == 1 && ES(a, "commit") && islem)
            islem = 0;
        else if (n == 1 && ES(a, "rollback") && islem) {
            t = eski;
            islem = 0;
        } else if (n == 1 && ES(a, "save") && !islem)
            sakla(argv[2]);
        else if (n == 1 && ES(a, "load") && !islem)
            yukle(argv[2]);
        else if (n == 2 && ES(a, "get")) {
            if (var)
                printf("%lld\n", t.d[i].v);
            else
                puts("?");
        } else if (n == 2 && ES(a, "del")) {
            if (var) {
                t.n--;
                memmove(t.d + i, t.d + i + 1, (t.n - i) * sizeof(Kayit));
            }
        } else if (n == 3 && (ES(a, "put") || ES(a, "add"))) {
            if (!var) {
                if (t.n == 8192)
                    return 4;
                memmove(t.d + i + 1, t.d + i, (t.n - i) * sizeof(Kayit));
                t.n++;
            } else if (ES(a, "add"))
                v += t.d[i].v;
            t.d[i] = (Kayit){k, v};
        } else if (n == 3 && (ES(a, "list") || ES(a, "sum") || ES(a, "count"))) {
            Sayi toplam = 0;
            int j = i;
            for (; j < t.n && t.d[j].k <= v; j++) {
                toplam += t.d[j].v;
                if (ES(a, "list"))
                    printf("%d %lld\n", t.d[j].k, t.d[j].v);
            }
            if (ES(a, "list"))
                puts(".");
            else
                printf("%lld\n", ES(a, "count") ? (Sayi)(j - i) : toplam);
        } else
            puts("!");
    }
    if (islem)
        t = eski;
    sakla(argv[2]);
    free(s);
    fclose(f);
    return 0;
}
