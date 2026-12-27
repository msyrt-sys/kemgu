/* [D-1205] Nesilli tutamaç tablosu (kdl_runtime.c): panik örnekleri, çekişme, bellek. Kapı: test/tutamac_harness.sh.
 *   test_tutamac p N     N. panik örneği; dönerse 0 (hata)
 *   test_tutamac s TUR   4 görev: kilit, aç/kapa, bariyer, semafor, kapatmayla yarış
 *   test_tutamac m TUR   aç/kapa döngüsü: tek yuva yeter
 *   test_tutamac z TUR   kilit_al + kilit_birak süresi (elle ölçüm) */
#include "../runtime/kdl_runtime.c"
#include <pthread.h>
#include <time.h>

static uint64_t K, S, B;
static int64_t sayac;
static int32_t TUR;

static void *kilitli(void *a) {
    (void)a;
    for (int i = 0; i < TUR; i++) { kdl_kilit_al(K); sayac++; kdl_kilit_birak(K); }
    return NULL;
}
static void *ac_kapa(void *a) {
    (void)a;
    for (int i = 0; i < TUR; i++) {
        uint64_t k = kdl_kilit_olustur(), s = kdl_semafor_olustur(1);
        kdl_kilit_al(k); kdl_semafor_al(s); kdl_semafor_birak(s); kdl_kilit_birak(k);
        kdl_kilit_yok(k); kdl_semafor_yok(s);
    }
    return NULL;
}
static void *bulus(void *a) { (void)a; for (int i = 0; i < TUR / 20; i++) kdl_bariyer_bekle(B); return NULL; }
static void *izinli(void *a) {
    (void)a;
    for (int i = 0; i < TUR / 20; i++) { kdl_semafor_al(S); sayac++; kdl_semafor_birak(S); }
    return NULL;
}
static void dort(void *(*f)(void *)) {
    pthread_t t[4];
    for (int i = 0; i < 4; i++) pthread_create(&t[i], NULL, f, NULL);
    for (int i = 0; i < 4; i++) pthread_join(t[i], NULL);
}
static void *kilit_bekler(void *a) { (void)a; kdl_kilit_al(K); return NULL; }
static void *semafor_bekler(void *a) { (void)a; kdl_semafor_al(S); return NULL; }
static void *bariyer_bekler(void *a) { (void)a; kdl_bariyer_bekle(B); return NULL; }
static void *birakir(void *a) { (void)a; kdl_kilit_birak(K); return NULL; }
/* [D-1206] son gelen bariyeri yok eder, yuvayı hemen yeni kilit devralır: uyananlar o kilidi tutuyor görünmemeli */
static void *bulus_yok(void *a) {
    pthread_t t[3];
    (void)a;
    for (int i = 0; i < TUR / 4; i++) {
        B = kdl_bariyer_olustur(4);
        for (int j = 0; j < 3; j++) pthread_create(&t[j], NULL, bariyer_bekler, NULL);
        kdl_bariyer_bekle(B); kdl_bariyer_yok(B);
        for (int j = 0; j < 200; j++) kdl_kilit_yok(kdl_kilit_olustur());
        for (int j = 0; j < 3; j++) pthread_join(t[j], NULL);
    }
    return NULL;
}
static KdlYuva *yer(uint64_t h) { return kdl_yuva_yer((uint32_t)(h >> 32)); }
static void bekleyen_olsun(uint64_t h) {   /* görev koşul değişkeninde uyuyana dek */
    for (;;) {
        int32_t n;
        kdl_mtx_al(&yer(h)->mtx); n = yer(h)->vardi; kdl_mtx_birak(&yer(h)->mtx);
        if (n) return;
    }
}
static int panik(int n, const char *yol) {
    uint64_t k = kdl_kilit_olustur(), s = kdl_semafor_olustur(0), b = kdl_bariyer_olustur(2), d = kdl_dosya_ac(yol, "okuma"), y;
    pthread_t t;
    if (!kdl_dosya_gecerli(d)) { fprintf(stderr, "dosya acilamadi\n"); return 9; }
    K = k; S = s; B = b;
    switch (n) {
    case 0: kdl_kilit_yok(k); kdl_kilit_al(k); break;
    case 1: kdl_kilit_yok(k); kdl_kilit_yok(k); break;
    case 2: kdl_kilit_al(k); kdl_kilit_yok(k); break;
    case 3: kdl_kilit_birak(k); break;
    case 4: kdl_dosya_kapat(d); kdl_dosya_kapat(d); break;
    case 5: kdl_dosya_kapat(d); kdl_dosya_yaz(d, "a"); break;
    case 6: kdl_dosya_kapat(k); break;
    case 7: kdl_kilit_al(0); break;
    case 8: kdl_kilit_al((uint64_t)(uintptr_t)"abc"); break;
    case 9: kdl_semafor_yok(s); kdl_semafor_al(s); break;
    case 10: kdl_bariyer_yok(b); kdl_bariyer_bekle(b); break;
    case 11:   /* yuva yeniden kullanıldı: eski tutamaç yeni kilidi göstermez */
        kdl_kilit_yok(k); y = kdl_kilit_olustur();
        if ((y >> 32) != (k >> 32) || y == k) return 9;
        kdl_kilit_al(k); break;
    case 12: kdl_kilit_al(k); pthread_create(&t, NULL, kilit_bekler, NULL); kdl_kilit_yok(k); break;
    case 13: pthread_create(&t, NULL, semafor_bekler, NULL); bekleyen_olsun(s); kdl_semafor_yok(s); break;
    case 14: pthread_create(&t, NULL, bariyer_bekler, NULL); bekleyen_olsun(b); kdl_bariyer_yok(b); break;
    case 15: kdl_soket_kapat(d); break;
    case 16: kdl_dosya_kapat(d); if (kdl_dosya_gecerli(d)) return 9; kdl_dosya_bayt_oku(d); break;
    case 17:   /* nesli dolan yuva bir daha verilmez */
        kdl_kilit_yok(k); y = kdl_kilit_olustur();
        atomic_store(&yer(y)->nesil, UINT32_MAX - 2u); y = (y & ~(uint64_t)UINT32_MAX) | (UINT32_MAX - 2u);
        kdl_kilit_yok(y); k = kdl_kilit_olustur();
        if ((k >> 32) == (y >> 32)) return 9;
        kdl_kilit_al(y); break;
    case 18:   /* bırakma ile yok etme arasında kalan bekleyen: muteksi alınca nesli yeniden sorar */
        kdl_mtx_al(&yer(k)->mtx); pthread_create(&t, NULL, kilit_bekler, NULL);
        for (int i = 0; i < 200; i++) { struct timespec u = {0, 1000000}; nanosleep(&u, NULL); }
        kdl_es_kapat(k, yer(k)); pthread_join(t, NULL); break;
    case 19: kdl_mtx_al(&yer(s)->mtx); pthread_create(&t, NULL, semafor_bekler, NULL);
        for (int i = 0; i < 200; i++) { struct timespec u = {0, 1000000}; nanosleep(&u, NULL); }
        kdl_es_kapat(s, yer(s)); pthread_join(t, NULL); break;
    case 20: kdl_yuva_gir(d, KDL_TUT_DOSYA); kdl_dosya_kapat(d); break;
    case 21: kdl_dosya_yaz(k, "a"); break;
    case 22: kdl_dosya_ac(yol, "okuma"); kdl_dosya_kapat(d); kdl_dosya_bayt_yaz(d, 5); break;
    case 23: kdl_kilit_al(k); pthread_create(&t, NULL, birakir, NULL); pthread_join(t, NULL); break;
    case 24: kdl_kilit_al(k); kdl_kilit_al(k); break;
    case 25: kdl_dosya_kapat(d); kdl_dosya_bayt_yaz(d, 256); break;
    case 26: kdl_dosya_kapat(d); kdl_dosya_yaz(d, NULL); break;
    case 27: if (kdl_dosya_gecerli(k) || kdl_soket_gecerli(d) || kdl_dosya_gecerli(d + 1)) return 9;
        kdl_dosya_kapat(d); if (kdl_dosya_gecerli(d + 1)) return 9; kdl_dosya_bayt_oku(d + 1); break;
    case 28: kdl_dosya_kapat(d); kdl_dosya_kapat(d + 1); break;
    default: return 8;
    }
    return 0;
}
static double sn(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return (double)t.tv_sec + (double)t.tv_nsec * 1e-9; }

int main(int c, char **v) {
    if (c < 3) return 7;
    TUR = atoi(v[2]);
    if (v[1][0] == 'p') return panik(TUR, v[0]);
    if (v[1][0] == 's') {
        K = kdl_kilit_olustur(); dort(kilitli);
        if (sayac != 4 * (int64_t)TUR) return 1;
        dort(ac_kapa);
        bulus_yok(NULL);
        B = kdl_bariyer_olustur(4); dort(bulus);
        S = kdl_semafor_olustur(1); sayac = 0; dort(izinli);
        if (sayac != 4 * (int64_t)(TUR / 20)) return 2;
        kdl_bariyer_yok(B); kdl_semafor_yok(S); kdl_kilit_yok(K);
        printf("tamam: %u yuva\n", kdl_yuva_sayi);
        return kdl_yuva_sayi <= 9 ? 0 : 3;   /* 4 görev x 2 + kilit */
    }
    if (v[1][0] == 'm') {
        for (int i = 0; i < TUR; i++) {
            kdl_kilit_yok(kdl_kilit_olustur()); kdl_semafor_yok(kdl_semafor_olustur(1)); kdl_bariyer_yok(kdl_bariyer_olustur(1));
            kdl_dosya_kapat(kdl_dosya_ac(v[0], "okuma"));
        }
        printf("tamam: %u yuva\n", kdl_yuva_sayi);
        return kdl_yuva_sayi == 1 ? 0 : 3;
    }
    if (v[1][0] == 'z') {
        double a, b, d;
        K = kdl_kilit_olustur(); a = sn(); kilitli(NULL); b = sn(); dort(kilitli); d = sn();
        printf("tek %.2f ns  4 gorev %.2f ns/islem\n", (b - a) * 1e9 / TUR, (d - b) * 1e9 / TUR / 4);
        return 0;
    }
    return 7;
}
