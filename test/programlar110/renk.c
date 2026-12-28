#include "ortak.h"
static int derin, ad;
static int harf(unsigned char b) { return isalpha(b) || b == '_' || b >= 128; }
static int var(const char *s, int n, const char **d) {
    for (; *d; d++)
        if ((int)strlen(*d) == n && !memcmp(*d, s, n))
            return 1;
    return 0;
}
static void boya(const char *s, const char *son, const char *c) {
    if (*c)
        printf("<span class=%s>", c);
    for (; s < son; s++) {
        switch (*s) {
        case '<':
            fputs("&lt;", stdout);
            break;
        case '>':
            fputs("&gt;", stdout);
            break;
        case '&':
            fputs("&amp;", stdout);
            break;
        case '"':
            fputs("&quot;", stdout);
            break;
        case 39:
            fputs("&#39;", stdout);
            break;
        default:
            putchar((unsigned char)*s);
        }
    }
    if (*c)
        fputs("</span>", stdout);
}
static void isle(char *s) {
    const char *ana[] = {"işlev",  "yapı",    "çeşit",  "değişken", "sabit", "kullan", "genel",
                         "eğer",   "değilse", "iken",   "için",     "ver",   "eşleş",  "uygula",
                         "olarak", "doğru",   "yanlış", "ve",       "veya",  "değil",  "hiç",
                         "değer",  "tamam",   "hata",   NULL};
    const char *yapi[] = {"işlev", "yapı", "çeşit", NULL};
    const char *tur[] = {"tam8",      "tam16",  "tam32",     "tam64",     "dtam8", "dtam16",
                         "dtam32",    "dtam64", "kesirli32", "kesirli64", "metin", "karakter",
                         "mantıksal", "Dizi",   "sonuç",     "seçimlik",  NULL};
    while (*s) {
        const char *a = s, *c = "im";
        if (derin || !strncmp(s, "/*", 2)) {
            c = "yorum";
            while (*s) {
                if (!strncmp(s, "/*", 2)) {
                    derin++;
                    s += 2;
                } else if (!strncmp(s, "*/", 2)) {
                    s += 2;
                    if (!--derin)
                        break;
                } else
                    s++;
            }
        } else if (!strncmp(s, "//", 2)) {
            s += strlen(s);
            c = "yorum";
        } else if (*s == ' ' || *s == '\t') {
            c = "";
            s += strspn(s, " \t");
        } else if (harf(*s)) {
            while (harf(*s) || isdigit((unsigned char)*s))
                s++;
            c = ad                   ? "ad"
                : var(a, s - a, ana) ? "anahtar"
                : var(a, s - a, tur) ? "tur"
                : *s == '('          ? "cagri"
                                     : "isim";
            ad = !ad && var(a, s - a, yapi);
        } else {
            ad = 0;
            if (isdigit((unsigned char)*s)) {
                c = "sayi";
                if (*s == '0' && (s[1] == 'x' || s[1] == 'X')) {
                    s += 2;
                    s += strspn(s, "0123456789ABCDEFabcdef_");
                } else {
                    s += strspn(s, "0123456789_");
                    if (*s == '.' && isdigit((unsigned char)s[1])) {
                        s++;
                        s += strspn(s, "0123456789");
                    }
                    if (*s == 'e' || *s == 'E') {
                        char *p = s + 1;
                        if (*p == '+' || *p == '-')
                            p++;
                        if (isdigit((unsigned char)*p))
                            s = p + strspn(p, "0123456789");
                    }
                }
            } else if (*s == 34 || *s == 39) {
                char b = *s++;
                while (*s && *s != b) {
                    if (b == 34 && *s == 92 && s[1])
                        s++;
                    s++;
                }
                c = !*s ? "eksik" : b == 34 ? "metin" : "karakter";
                if (*s)
                    s++;
            } else {
                if ((s[1] == '=' && strchr("=!<>", *s)) || (s[1] == '>' && strchr("-=", *s)) ||
                    (*s == ':' && s[1] == ':'))
                    s++;
                s++;
            }
        }
        boya(a, s, c);
    }
    putchar('\n');
}
int main(int argc, char **argv) {
    if (argc != 2)
        return 2;
    FILE *f = ac(argv[1], "rb");
    char *s = NULL;
    size_t cap = 0;
    int i = 0;
    puts("<pre class=kemgu>");
    while (satir(f, &s, &cap)) {
        i++;
        printf("<a id=L%d href=#L%d>%d</a> ", i, i, i);
        isle(s);
    }
    puts("</pre>");
    free(s);
    fclose(f);
    return 0;
}
