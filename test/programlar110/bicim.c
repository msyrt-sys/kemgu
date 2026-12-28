#include "ortak.h"
static int en = 40, gir, baslik, madde, ham, no, adet, dolu;
static char hiza[8] = "sol", ilk[40], devam[40], *kelime[201];
static int boy(const char *s) {
    int n = 0;
    for (; *s; s++)
        n += (*s & 192) != 128;
    return n;
}
static void bas(int n, int c) {
    while (n-- > 0)
        putchar(c);
}
static void dok(int son) {
    if (adet) {
        int kalan = en - gir - boy(ilk) - dolu;
        if (kalan < 0)
            kalan = 0;
        bas(gir, ' ');
        fputs(ilk, stdout);
        if (ES(hiza, "orta"))
            bas(kalan / 2, ' ');
        if (ES(hiza, "sag"))
            bas(kalan, ' ');
        if (son || !ES(hiza, "iki"))
            kalan = 0;
        for (int i = 0; i < adet; i++) {
            if (i)
                bas(1 + kalan / (adet - 1) + (i <= kalan % (adet - 1)), ' ');
            fputs(kelime[i], stdout);
            free(kelime[i]);
        }
        putchar('\n');
        adet = dolu = 0;
        strcpy(ilk, devam);
    }
    if (son)
        ilk[0] = devam[0] = 0;
}
static void paragraf(char *s) {
    for (char *v = strtok(s, " \t"); v; v = strtok(NULL, " \t")) {
        int k = boy(v);
        if (adet && dolu + 1 + k > en - gir - boy(ilk))
            dok(0);
        dolu += k + (adet > 0);
        kelime[adet++] = strdup(v);
    }
}
static void ciz(char c) {
    bas(gir, ' ');
    bas(en - gir, c);
    putchar('\n');
}
static void komut(char *s) {
    dok(1);
    char *a = strchr(s, ' ');
    if (a)
        *a++ = 0;
    else
        a = s + strlen(s);
    int k = atoi(a);
    if (ES(s, ".ham"))
        ham = 1;
    else if (ES(s, ".br"))
        return;
    else if (ES(s, ".ciz"))
        ciz('-');
    else if (ES(s, ".sifir")) {
        gir = madde = 0;
        en = 40;
        strcpy(hiza, "sol");
    } else if (ES(s, ".en") && k >= gir + 8 && k <= 200)
        en = k;
    else if (ES(s, ".gir") && *a && strspn(a, "0123456789") == strlen(a) && k <= en - 8)
        gir = k;
    else if (ES(s, ".hiza") && (ES(a, "sol") || ES(a, "sag") || ES(a, "iki") || ES(a, "orta")))
        strcpy(hiza, a);
    else if (ES(s, ".baslik")) {
        madde = 0;
        bas(gir, ' ');
        printf("%d. %s\n", ++baslik, a);
        ciz('=');
    } else if (ES(s, ".cift") && strchr(a, '|')) {
        char *b = strchr(a, '|');
        *b++ = 0;
        a = kirp(a);
        b = kirp(b);
        if (!*a || !*b || strchr(b, '|')) {
            printf("!%d\n", no);
            return;
        }
        int ara = en - gir - boy(a) - boy(b);
        bas(gir, ' ');
        fputs(a, stdout);
        if (ara >= 3) {
            putchar(' ');
            bas(ara - 2, '.');
            putchar(' ');
        } else {
            putchar('\n');
            bas(gir, ' ');
            bas(en - gir - boy(b), ' ');
        }
        puts(b);
    } else
        printf("!%d\n", no);
}
int main(int argc, char **argv) {
    if (argc != 2)
        return 2;
    FILE *f = ac(argv[1], "rb");
    char *buf = NULL;
    size_t cap = 0;
    while (satir(f, &buf, &cap)) {
        no++;
        if (ham) {
            if (ES(buf, ".son"))
                ham = 0;
            else
                puts(buf);
            continue;
        }
        char *s = kirp(buf);
        if (!*s) {
            dok(1);
            puts("");
            continue;
        }
        if (*s == '.') {
            if (s[1] == '.')
                paragraf(s + 1);
            else
                komut(s);
            continue;
        }
        if (strchr("->+", s[0]) && s[1] == ' ') {
            dok(1);
            if (*s == '+')
                snprintf(ilk, sizeof ilk, "%d. ", ++madde);
            else
                strcpy(ilk, *s == '-' ? "* " : "| ");
            strcpy(devam, ilk);
            if (*s != '>')
                memset(devam, ' ', strlen(ilk));
            paragraf(s + 2);
            if (*s == '>')
                dok(1);
        } else
            paragraf(s);
    }
    dok(1);
    if (ham)
        puts("!son");
    free(buf);
    fclose(f);
    return 0;
}
