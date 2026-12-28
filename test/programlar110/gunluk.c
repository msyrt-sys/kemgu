// Günlük çözümleyicisinin C eşi. Kayıt alanlarını yerinde ayırır.
#include "ortak.h"

typedef struct {
    char *ad;
    int adet;
    int hata;
    int tepe;
    int64_t toplam;
} Hizmet;

typedef struct {
    Hizmet *hizmetler;
    size_t sayi;
    size_t kapasite;
    int saatler[24];
    int duzey[4];
    int kayit;
    int bozuk;
    int en_yavas;
    int satir_no;
} Rapor;

typedef struct {
    char *ad;
    int saat;
    int duzey;
    int sure;
} Kayit;

static int rakamlar(const char *p, size_t n) {
    int x = 0;
    for (size_t i = 0; i < n; i++) {
        if (p[i] < '0' || p[i] > '9')
            return -1;
        x *= 10;
        x += p[i] - '0';
    }
    return x;
}

static int tarih(const char *p) {
    static const int uzunluk[] = {
        0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31
    };
    if (strlen(p) != 10 || p[4] != '-' || p[7] != '-')
        return 0;
    int y = rakamlar(p, 4);
    int a = rakamlar(p + 5, 2);
    int g = rakamlar(p + 8, 2);
    if (y <= 0 || a <= 0 || a > 12 || g <= 0)
        return 0;
    int artik = y % 4 == 0 && (y % 100 != 0 || y % 400 == 0);
    return g <= uzunluk[a] + (a == 2 && artik);
}

static int saat(const char *p) {
    if (strlen(p) != 8 || p[2] != ':' || p[5] != ':')
        return -1;
    int h = rakamlar(p, 2);
    int m = rakamlar(p + 3, 2);
    int s = rakamlar(p + 6, 2);
    if (h > 23 || m < 0 || m > 59 || s < 0 || s > 59)
        return -1;
    return h;
}

static int duzey(const char *p) {
    const char *ad[] = {"DEBUG", "INFO", "WARN", "ERROR"};
    for (int i = 0; i < 4; i++) {
        if (ES(ad[i], p))
            return i;
    }
    return -1;
}

static int coz(char *s, Kayit *k) {
    char *alan[5];
    for (int i = 0; i < 5; i++) {
        alan[i] = s;
        char *son = strchr(s, ' ');
        if (!son || son == s)
            return 0;
        *son = 0;
        s = son + 1;
    }
    if (!*s || *s == ' ')
        return 0;
    if (!tarih(alan[0]))
        return 0;
    k->saat = saat(alan[1]);
    k->duzey = duzey(alan[2]);
    k->ad = alan[3];
    size_t n = strlen(alan[4]);
    if (n > 6)
        return 0;
    k->sure = rakamlar(alan[4], n);
    return k->saat >= 0 && k->duzey >= 0 && k->sure >= 0;
}

static void buyut(Rapor *r) {
    size_t n = r->kapasite ? 2 * r->kapasite : 8;
    if (n < r->kapasite || n > SIZE_MAX / sizeof(Hizmet))
        exit(1);
    Hizmet *p = realloc(r->hizmetler, n * sizeof *p);
    if (!p)
        exit(1);
    r->kapasite = n;
    r->hizmetler = p;
}

static Hizmet *ara(Rapor *r, const char *ad) {
    for (size_t i = 0; i < r->sayi; ++i) {
        Hizmet *h = r->hizmetler + i;
        if (ES(h->ad, ad))
            return h;
    }
    if (r->sayi == r->kapasite)
        buyut(r);
    Hizmet *h = &r->hizmetler[r->sayi++];
    *h = (Hizmet){0};
    h->ad = ayir(strlen(ad) + 1, 1);
    strcpy(h->ad, ad);
    return h;
}

static void ekle(Rapor *r, const Kayit *k, int no) {
    Hizmet *h = ara(r, k->ad);
    h->adet++;
    h->hata += k->duzey == 3;
    h->toplam += k->sure;
    if (h->tepe < k->sure)
        h->tepe = k->sure;
    if (!r->kayit || k->sure > r->en_yavas) {
        r->en_yavas = k->sure;
        r->satir_no = no;
    }
    r->saatler[k->saat]++;
    r->duzey[k->duzey]++;
    r->kayit++;
}

static void bildir(const Rapor *r) {
    printf("kayıt %d %d\n", r->kayit, r->bozuk);
    printf("düzey");
    for (int i = 0; i < 4; i++)
        printf(" %d", r->duzey[i]);
    putchar('\n');
    if (!r->kayit)
        return;
    int yogun = 0;
    for (int i = 1; i < 24; ++i) {
        if (r->saatler[i] > r->saatler[yogun])
            yogun = i;
    }
    printf("yoğun %d %d\n", yogun, r->saatler[yogun]);
    printf("yavaş %d %d\n", r->satir_no, r->en_yavas);
    for (size_t i = 0; i < r->sayi; ++i) {
        const Hizmet *h = r->hizmetler + i;
        printf("%s %d %d %" PRId64 " %d\n",
               h->ad, h->adet, h->hata, h->toplam / h->adet, h->tepe);
    }
}

static void temizle(Rapor *r) {
    for (size_t i = 0; i < r->sayi; ++i)
        free(r->hizmetler[i].ad);
    free(r->hizmetler);
}

static int oku(FILE *f, Rapor *r) {
    char *s = NULL;
    size_t kap = 0;
    int no = 0;
    ssize_t n;
    while ((n = satir_al(&s, &kap, f)) >= 0) {
        no++;
        if (n && s[n - 1] == '\n')
            s[--n] = 0;
        if (n && s[n - 1] == '\r')
            s[--n] = 0;
        if (!n || *s == '#')
            continue;
        Kayit k;
        if (coz(s, &k))
            ekle(r, &k, no);
        else
            r->bozuk++;
    }
    free(s);
    return ferror(f);
}

int main(int argc, char **argv) {
    if (argc != 2)
        return 2;
    FILE *f = ac(argv[1], "rb");
    Rapor r = {0};
    int hata = oku(f, &r);
    if (fclose(f))
        hata = 1;
    if (!hata)
        bildir(&r);
    temizle(&r);
    return hata != 0;
}
