#include "ortak.h"
#include <errno.h>
// Öncelik tırmanışıyla tamsayı ifadeleri.
typedef long long Sayi;
static struct {
    char ad[128];
    Sayi x;
} deg[1024];
static int adet;
static char *p;
static const char *sorun;
static void bildir(const char *h) {
    if (!sorun)
        sorun = h;
}
static char bak(void) {
    while (*p == ' ' || *p == '\t')
        p++;
    return *p;
}
static int al(int c) {
    if (bak() != c)
        return 0;
    p++;
    return 1;
}
static int isim(char *ad) {
    if (!isalpha((unsigned char)bak()) && *p != '_')
        return 0;
    char *a = p;
    while (isalnum((unsigned char)*p) || *p == '_')
        p++;
    if (p - a >= 128) {
        bildir("ad");
        return 0;
    }
    memcpy(ad, a, p - a);
    ad[p - a] = 0;
    return 1;
}
static int bul(const char *a) {
    for (int i = 0; i < adet; i++)
        if (ES(a, deg[i].ad))
            return i;
    return -1;
}
static Sayi ifade(int);
static Sayi atom(void) {
    if (al('-'))
        return -ifade(3);
    if (al('+'))
        return ifade(3);
    if (al('(')) {
        Sayi x = ifade(1);
        if (!al(')'))
            bildir("parantez");
        return x;
    }
    if (isdigit((unsigned char)bak())) {
        errno = 0;
        Sayi v = strtoll(p, &p, 10);
        if (errno)
            bildir("sayi");
        return v;
    }
    char ad[128];
    if (!isim(ad)) {
        bildir("deger");
        return 0;
    }
    if (!al('(')) {
        int i = bul(ad);
        if (i < 0) {
            bildir("ad");
            return 0;
        }
        return deg[i].x;
    }
    Sayi a = ifade(1), b = 0;
    if (!ES(ad, "abs")) {
        if (!al(','))
            bildir("virgul");
        b = ifade(1);
    }
    if (!al(')'))
        bildir("parantez");
    if (ES(ad, "abs"))
        return a < 0 ? -a : a;
    if (ES(ad, "min"))
        return a < b ? a : b;
    if (ES(ad, "max"))
        return a > b ? a : b;
    bildir("islev");
    return 0;
}
static Sayi ifade(int alt) {
    Sayi a = atom();
    for (;;) {
        char op = bak();
        int on = op == '^'                             ? 4
                 : op == '*' || op == '/' || op == '%' ? 2
                 : op == '+' || op == '-'              ? 1
                                                       : 0;
        if (on < alt)
            return a;
        p++;
        Sayi b = ifade(on + (op != '^'));
        if ((op == '/' || op == '%') && !b) {
            bildir("sifir");
            return 0;
        }
        switch (op) {
        case '+':
            a += b;
            break;
        case '-':
            a -= b;
            break;
        case '*':
            a *= b;
            break;
        case '/':
            a /= b;
            break;
        case '%':
            a %= b;
            break;
        case '^': {
            if (b < 0)
                bildir("us");
            Sayi x = 1;
            while (b > 0) {
                if (b & 1)
                    x *= a;
                b /= 2;
                if (b)
                    a *= a;
            }
            a = x;
        }
        }
    }
}
int main(int argc, char **argv) {
    if (argc != 2)
        return 2;
    FILE *f = ac(argv[1], "rb");
    char *s = NULL;
    size_t cap = 0;
    while (satir(f, &s, &cap)) {
        sorun = NULL;
        p = s;
        if (!bak() || *p == '#')
            continue;
        char ad[128];
        int atama = isim(ad) && al('=');
        if (!atama)
            p = s;
        Sayi x = ifade(1);
        if (bak() && *p != '#')
            bildir("artik");
        if (sorun) {
            printf("!%s\n", sorun);
            continue;
        }
        if (atama) {
            int i = bul(ad);
            if (i < 0) {
                if (adet == 1024)
                    return 2;
                i = adet++;
                strcpy(deg[i].ad, ad);
            }
            deg[i].x = x;
        }
        printf("%lld\n", x);
    }
    free(s);
    fclose(f);
    return 0;
}
