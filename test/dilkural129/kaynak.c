/* Dilin tür sistemiyle kurulamayan durumlar. Aynı çeviri biriminde
 * çalışma zamanının gerçek sınır denetimlerini küçük girdilerle çağır.
 * Hata yalnız bu alt süreçte, hazırlık tamamlanınca etkinleşir. */
#include "../../runtime/kdl_runtime.c"

static int kes;
void *__real_malloc(size_t);
void *__wrap_malloc(size_t n) {
    return kes ? NULL : __real_malloc(n);
}

int __real_pthread_mutex_init(pthread_mutex_t *, const pthread_mutexattr_t *);
int __wrap_pthread_mutex_init(pthread_mutex_t *m, const pthread_mutexattr_t *a) {
    return kes ? EAGAIN : __real_pthread_mutex_init(m, a);
}

FILE *__real_fopen(const char *, const char *);
FILE *__wrap_fopen(const char *ad, const char *kip) {
    if (kes && !strcmp(ad, "/dev/urandom"))
        return kes == 1 ? NULL : tmpfile();
    return __real_fopen(ad, kip);
}

/* Metin dizisi yerinde gezilir; iş listesine ancak başka tipte öğe girer. */
static void oge_yuru(KdlTahliye *t, void *yer) { (void)t; (void)yer; }

static void tasi(const char *ad) {
    KdlBolge *r = kdl_bolge_olustur(), *h = kdl_global_bolge_al();
    KdlTahliye *t = kdl_tahliye_basla(r, h);
    char *s = kdl_bolge_ayir(r, 2);
    memcpy(s, "a", 2);
    KdlDizi yerel = {.boyut=1, .kapasite=1, .eleman_byte=1};
    KdlDizi *d = &yerel;
    /* İlk ziyaretin tablo ayırmasını hata noktasından önce bitir. */
    if (!t || !kdl_tahliye_ziyaret(t, &s)) exit(2);
    if (!strcmp(ad, "baslik")) {
        d = kdl_bolge_ayir(r, sizeof *d);
        *d = yerel;
    }
    if (!strcmp(ad, "tampon")) d->veri = s;
    if (!strcmp(ad, "yukselt")) kdl_tahliye_dongu_gir(r, &d);
    kes = 1;
    if (!strcmp(ad, "yukselt")) kdl_tahliye_yukselt_basla(s, &s);
    else if (!strcmp(ad, "metin")) kdl_tahliye_metin(t, &s);
    else kdl_tahliye_dizi(t, &d, strcmp(ad, "is") ? kdl_tahliye_metin : oge_yuru);
}

/* Bekleyene yok etme çağrısı ancak koşul beklemesine girdikten sonra ulaşır. */
static void *bekle(void *veri) {
    uint64_t *g = veri;
    if (g[1]) kdl_bariyer_bekle(g[0]);
    else kdl_semafor_al(g[0]);
    return NULL;
}

static void bekleneni_kapat(int bariyer) {
    uint64_t g[] = {bariyer ? kdl_bariyer_olustur(2) : kdl_semafor_olustur(0), bariyer};
    pthread_t ip;
    if (pthread_create(&ip, NULL, bekle, g)) exit(3);
    KdlYuva *y = kdl_yuva_yeri(g[0]);
    for (;;) {
        kdl_mtx_al(&y->mtx);
        int hazir = y->vardi;
        kdl_mtx_birak(&y->mtx);
        if (hazir) break;
        sched_yield();
    }
    if (bariyer) kdl_bariyer_yok(g[0]);
    else kdl_semafor_yok(g[0]);
}

int main(int argc, char **argv) {
    if (argc != 2) return 4;
    const char *ad = argv[1];
    if (!strcmp(ad, "boy")) kdl_metin_boyu((size_t)INT32_MAX + 1);
    if (!strcmp(ad, "gorev")) kdl_gorev_birlestir(NULL);
    if (!strcmp(ad, "gecersiz")) kdl_kilit_al(0);
    if (!strcmp(ad, "tur")) kdl_kilit_al(kdl_semafor_olustur(1));
    if (!strcmp(ad, "tutulan")) {
        uint64_t k = kdl_kilit_olustur();
        kdl_kilit_al(k);
        kdl_kilit_yok(k);
    }
    if (!strcmp(ad, "birak")) kdl_kilit_birak(kdl_kilit_olustur());
    if (!strcmp(ad, "semafor")) bekleneni_kapat(0);
    if (!strcmp(ad, "bariyer")) bekleneni_kapat(1);
    if (!strcmp(ad, "kullaniliyor")) {
        uint64_t h = kdl_dosya_ac("deneme", "yazma");
        kdl_yuva_gir(h, KDL_TUT_DOSYA);
        kdl_dosya_kapat(h);
    }
    if (!strcmp(ad, "tasma")) {
        KdlDizi d = {.kapasite=INT32_MAX};
        kdl_dizi_buyut(NULL, &d, INT32_MAX, 1);
    }
    if (!strcmp(ad, "buyut")) {
        KdlDizi d = {0};
        KdlBolge *b = kdl_bolge_olustur();
        kes = 1;
        kdl_dizi_buyut(b, &d, 1, 1);
    }
    if (!strncmp(ad, "tasi-", 5)) tasi(ad+5);
    kes = 1;
    if (!strcmp(ad, "bellek")) kdl_kanal_olustur(1);
    if (!strcmp(ad, "ac")) kdl_os_rastgele();
    if (!strcmp(ad, "kisa")) { kes = 2; kdl_os_rastgele(); }
    /* Eşzamanlılık sınamalarında yalnız kilit kurulumu başarısız olsun. */
    if (!strcmp(ad, "kilit-kur")) kdl_kilit_olustur();
    if (!strcmp(ad, "semafor-kur")) kdl_semafor_olustur(1);
    if (!strcmp(ad, "bariyer-kur")) kdl_bariyer_olustur(1);
    if (!strcmp(ad, "kanal-kur")) {
        KdlKanal k;
        kdl_kilit_init(&k);
    }
    return 5;
}
