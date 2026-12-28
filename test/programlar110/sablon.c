// Küçük şablon motorunun C eşi. Bir satır doğrulanmadan çıktıya verilmez.
#include "ortak.h"

typedef struct Alan {
    char *ad;
    char *deger;
    struct Alan *sonraki;
} Alan;

typedef struct {
    Alan *ilk;
    char bolum[64][65];
    int etkin[65];
    size_t derinlik;
} Ortam;

typedef struct {
    char *s;
    size_t n;
    size_t kap;
} Tampon;

static int ad_mi(const char *s) {
    size_t n = strlen(s);
    if (!n || n > 64)
        return 0;
    for (size_t i = 0; i < n; i++) {
        char b = s[i];
        if (b == '_' || (b >= 'A' && b <= 'Z') || (b >= 'a' && b <= 'z'))
            continue;
        if (i && b >= '0' && b <= '9')
            continue;
        return 0;
    }
    return 1;
}

static char *kopya(const char *s) {
    char *p = ayir(strlen(s) + 1, 1);
    return strcpy(p, s);
}

static Alan *ara(Ortam *o, const char *ad) {
    for (Alan *a = o->ilk; a; a = a->sonraki) {
        if (ES(a->ad, ad))
            return a;
    }
    return NULL;
}

static const char *oku(Ortam *o, const char *ad) {
    Alan *a = ara(o, ad);
    return a ? a->deger : "";
}

static int ata(Ortam *o, char *s) {
    char *p = strchr(s, '=');
    if (!p)
        return 0;
    *p++ = 0;
    if (!ad_mi(s))
        return 0;
    Alan *a = ara(o, s);
    if (!a) {
        a = ayir(1, sizeof *a);
        a->ad = kopya(s);
        a->sonraki = o->ilk;
        o->ilk = a;
    }
    free(a->deger);
    a->deger = kopya(p);
    return 1;
}

static void temizle(Ortam *o) {
    while (o->ilk) {
        Alan *a = o->ilk;
        o->ilk = a->sonraki;
        free(a->ad);
        free(a->deger);
        free(a);
    }
}

static void ekle(Tampon *t, const char *s, size_t n) {
    if (n >= SIZE_MAX - t->n)
        exit(1);
    size_t son = t->n + n + 1;
    if (son > t->kap) {
        t->kap = son < SIZE_MAX / 2 ? 2 * son : son;
        char *p = realloc(t->s, t->kap);
        if (!p)
            exit(1);
        t->s = p;
    }
    memcpy(t->s + t->n, s, n);
    t->n += n;
    t->s[t->n] = 0;
}

static void kacis(Tampon *t, const char *s) {
    for (; *s; ++s) {
        switch (*s) {
        case '&':
            ekle(t, "&amp;", 5);
            break;
        case '<':
            ekle(t, "&lt;", 4);
            break;
        case '>':
            ekle(t, "&gt;", 4);
            break;
        case '"':
            ekle(t, "&quot;", 6);
            break;
        case 39:
            ekle(t, "&#39;", 5);
            break;
        default:
            ekle(t, s, 1);
            break;
        }
    }
}

static int bolum(Ortam *o, char tur, const char *ad) {
    size_t k = o->derinlik;
    if (tur == '!')
        return 1;
    if (!ad_mi(ad))
        return 0;
    if (tur == '/') {
        if (!k || !ES(o->bolum[k - 1], ad))
            return 0;
        o->derinlik--;
        return 1;
    }
    if (k >= 64)
        return 0;
    int dolu = *oku(o, ad) != 0;
    strcpy(o->bolum[k], ad);
    o->etkin[k + 1] = o->etkin[k] && (tur == '^' ? !dolu : dolu);
    o->derinlik++;
    return 1;
}

static int genislet(Ortam *o, char *s, Tampon *t) {
    char *p;
    while ((p = strstr(s, "{{"))) {
        ekle(t, s, (size_t)(p - s));
        char *ad = p + 2;
        char *son = strstr(ad, "}}");
        if (!son)
            return 0;
        *son = 0;
        int ham = *ad == '&';
        ad += ham;
        if (!ad_mi(ad))
            return 0;
        if (o->etkin[o->derinlik]) {
            const char *v = oku(o, ad);
            if (ham)
                ekle(t, v, strlen(v));
            else
                kacis(t, v);
        }
        s = son + 2;
    }
    ekle(t, s, strlen(s));
    return 1;
}

static int yaz(Ortam *o, char *s) {
    size_t n = strlen(s);
    if (n >= 5 && !strncmp(s, "{{", 2) && ES(s + n - 2, "}}") &&
        strchr("!#^/", s[2])) {
        s[n - 2] = 0;
        return bolum(o, s[2], s + 3);
    }
    Tampon t = {0};
    int iyi = genislet(o, s, &t);
    if (iyi && o->etkin[o->derinlik])
        puts(t.s);
    free(t.s);
    return iyi;
}

static int isle(FILE *f, Ortam *o) {
    size_t kap = 0;
    int no = 0, govde = 0;
    char *s = NULL;
    ssize_t n;
    while ((n = satir_al(&s, &kap, f)) >= 0) {
        ++no;
        if (n && s[n - 1] == '\n')
            s[--n] = 0;
        if (n && s[n - 1] == '\r')
            s[--n] = 0;
        if (!govde && ES(s, "---")) {
            govde = 1;
            continue;
        }
        if (!(govde ? yaz(o, s) : ata(o, s))) {
            free(s);
            return no;
        }
    }
    free(s);
    return !govde || o->derinlik ? no + 1 : 0;
}

int main(int argc, char **argv) {
    if (argc != 2)
        return 2;
    FILE *f = ac(argv[1], "rb");
    Ortam o = {0};
    o.etkin[0] = 1;
    int no = isle(f, &o);
    temizle(&o);
    int hata = ferror(f);
    if (fclose(f) || hata)
        return 1;
    if (no) {
        printf("!%d\n", no);
        return 3;
    }
    return 0;
}
