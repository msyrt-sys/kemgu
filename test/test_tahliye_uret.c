/*
 * [D-829] [D-833] E4k-A1b/A2a — derleyicinin ürettiği tahliye yürüyücülerinin host testi (ASan).
 * test/tahliye/kok.kem `--tahliye` ile derlenir (yürüyücüler + metin yerleşikleri çağıranın bölgesine); bu dosya runtime'ı (kdl_runtime.c) aynı
 * çeviri biriminde içerir (KdlDizi görünür olsun diye) ve KEMGU işlevlerini çağırır:
 *   kur(rho) grafı R'ye kurar → kdl_tahliye_dizi(t, &kok, kdl.tasi.y.Kok) + kdl_tahliye_isle →
 *   R SERBEST bırakılır → ozet/paylasim_dene grafı R''den okur. Kopyada R'yi gösteren tek bir
 *   işaretçi kalsaydı ASan heap-use-after-free verirdi (R blokları free() ile geri verilir).
 * Taşıma SAYISI tam ölçülür: paylaşılan dizi iki kez kopyalansaydı ya da döngü sonlanmasaydı
 * sayı farklı çıkardı.
 */
#include "kdl_runtime.c"

#include <stdio.h>

/* KEMGU işlevleri (C derleyicisinin ürettiği adlar; ilk parametre %rho) */
extern void *kur(void *rho);
extern int64_t ozet(void *rho, void *k);
extern int32_t paylasim_dene(void *rho, void *k);
extern int32_t buyut(void *rho, void *k);
extern void *olaylar_al(void *rho, void *k);

/* [D-831] `çeşit Olay` yerleşimi (C kod üretimi: %Olay = { i8, i32, i32, ptr, ptr, {i8, ptr} }).
 * eleman_byte ile denetlenir — yerleşim kayarsa test bunu ayrıca söyler. */
struct OlayC { int8_t e; int32_t sayi; int32_t m_n; void *m_d; void *iki_d; struct { int8_t e; void *p; } iki_s; };
extern void *zincir(void *rho, int32_t n);
extern int64_t zincir_toplam(void *rho, void *c);
/* Üretilen yürüyücüler — adlarında '.' var, C tanımlayıcısı değil → asm etiketi */
extern void tasi_kok(KdlTahliye *t, void *yer) __asm__("kdl.tasi.y.Kok");
extern void tasi_dugum(KdlTahliye *t, void *yer) __asm__("kdl.tasi.y.Dugum");

static int gecen = 0, toplam = 0;
#define DENETLE(kosul, aciklama) do { \
    toplam++; \
    if (kosul) { gecen++; printf("[%d] %s ... \xe2\x9c\x93\n", toplam, aciklama); } \
    else { printf("[%d] %s ... \xe2\x9c\x97\n", toplam, aciklama); } \
} while (0)

static void test_graf(void) {
    KdlBolge *R = kdl_bolge_olustur();
    KdlBolge *R2 = kdl_bolge_olustur();
    KdlBolge *X = kdl_bolge_olustur();          /* ozet/paylasim çağrılarının bölgesi */
    void *k = kur(R);
    DENETLE(k && kdl_bolge_icerir(R, k), "kur: graf R'de");
    int64_t once = ozet(X, k);
    /* Etkin olmayan varyant yuvaları dilde TANIMSIZDIR (bu fikstürde tesadüfen sıfır) → sahte
     * işaretçiyle zehirlenir: etiketi yok sayan yürüyücü onları izleyip düşer (sabotaj T1b). */
    KdlDizi *od = (KdlDizi *)olaylar_al(X, k);
    int yerlesim = od && od->boyut == 4 && od->eleman_byte == (int32_t)sizeof(struct OlayC);
    DENETLE(yerlesim, "çeşit yerleşimi (eleman_byte) beklenen");
    if (yerlesim) {
        struct OlayC *ol = (struct OlayC *)od->veri;
        void *zehir = (void *)(uintptr_t)0x10;
        for (int i = 0; i < 3; i++) { ol[i].iki_d = zehir; ol[i].iki_s.e = 0; ol[i].iki_s.p = zehir; }
        for (int i = 0; i < 2; i++) ol[i].m_d = zehir;
    }
    KdlTahliye *t = kdl_tahliye_basla(R, R2);

    kdl_tahliye_dizi(t, &k, tasi_kok);
    kdl_tahliye_isle(t);
    uint64_t n = kdl_tahliye_tasinan(t);
    kdl_tahliye_bitir(t);
    kdl_bolge_serbest(R);                       /* R tamamen gider */
    /* 24 dizi × (başlık + tampon): Kok, kutu.ic, kutular + iç Dizi<Kutu> + Kutu.ic, dugumler,
     * etiketler, cocuk, dar, ortak (PAYLAŞILAN → 1), ic + 5 satır, noktalar; [D-831] etiketli:
     * sd (seçimlik + çeşit yükü — PAYLAŞILAN → 1), hd (sonuç hata), rd (sonuç tamam), od (çeşit
     * Metinli), o16 (çeşit Iki + seçimlik dizisi — PAYLAŞILAN → 1), olaylar, secs. Döngü ve
     * paylaşım tek kopya; `hiç` ve etkin olmayan varyantın yuvası yürünmez. */
    printf("    tasinan=%llu ozet=%lld\n", (unsigned long long)n, (long long)once);
    /* 1784805071: aynı grafın özeti iki derleyicide `main`den basıldı (D-829/D-831 ölçümü;
     * etiketli kısım 1766 elle de doğrulandı) */
    DENETLE(once == 1784805071, "tahliye öncesi özet doğru");
    /* +1: `--tahliye` ile metin_birlestir sonucu R'dedir (D-833) ve kopyalanır */
    DENETLE(n == 49, "taşıma sayısı 49 (paylaşım + döngü tek kopya; R'deki metin dahil)");
    DENETLE(kdl_bolge_icerir(R2, k), "kök R''de");
    DENETLE(ozet(X, k) == once, "R serbestinden sonra özet aynı (UAF yok)");
    DENETLE(paylasim_dene(X, k) == 99, "paylaşım korundu (ortak_a yazımı ortak_b'de)");
    DENETLE(buyut(X, k) == 2001, "taşınan dizi büyüdü (bolge = R', paylaşım sürdü)");
    kdl_bolge_serbest(R2);
    kdl_bolge_serbest(X);
}

static void test_c_duzeyi(void) {
    KdlBolge *R = kdl_bolge_olustur();
    KdlBolge *R2 = kdl_bolge_olustur();
    KdlBolge *O = kdl_bolge_olustur();          /* R dışı başlığın bölgesi */
    /* R dışı başlık, R'deki tampon (§10.2-6) — elemanlar: R'deki metin, malloc'lu opak tutamak,
     * literal. */
    KdlDizi *d = kdl_dizi_olustur(O, (int32_t)sizeof(char *));
    char **tampon = (char **)kdl_bolge_ayir(R, 4 * sizeof(char *));
    char *rmetin = (char *)kdl_bolge_ayir(R, 8);
    memcpy(rmetin, "merhaba", 8);
    char *opak = (char *)malloc(16);
    memcpy(opak, "tutamak", 8);
    tampon[0] = rmetin; tampon[1] = opak; tampon[2] = (char *)"sabit";
    d->veri = tampon; d->boyut = 3; d->kapasite = 4;
    KdlDizi *eski = d;
    KdlTahliye *t = kdl_tahliye_basla(R, R2);
    kdl_tahliye_dizi(t, &d, kdl_tahliye_metin);
    kdl_tahliye_isle(t);
    kdl_tahliye_dizi(t, &d, kdl_tahliye_metin);  /* ikinci ziyaret: değişiklik yok */
    kdl_tahliye_isle(t);
    uint64_t n = kdl_tahliye_tasinan(t);
    kdl_tahliye_bitir(t);
    kdl_bolge_serbest(R);
    char **v = (char **)d->veri;
    DENETLE(d == eski, "R dışı başlık yerinde kaldı");
    DENETLE(kdl_bolge_icerir(R2, d->veri), "R'deki tampon R''ye taşındı");
    DENETLE(kdl_bolge_icerir(R2, v[0]) && strcmp(v[0], "merhaba") == 0, "R'deki metin taşındı");
    DENETLE(v[1] == opak && strcmp(v[1], "tutamak") == 0, "opak tutamak (malloc) taşınmadı");
    DENETLE(strcmp(v[2], "sabit") == 0, "literal taşınmadı");
    DENETLE(n == 2, "taşıma sayısı 2 (tampon + metin; ikinci ziyaret 0)");
    free(opak);
    kdl_bolge_serbest(R2);
    kdl_bolge_serbest(O);
}

/* Dizi<Dizi<...>> yuvası (sonsuz iç içe tip) — R dışı döngüsel grafiği yürümek için. */
static void oz_yuruyucu(KdlTahliye *t, void *yer) { kdl_tahliye_dizi(t, yer, oz_yuruyucu); }

static void test_r_disi_dongu(void) {
    KdlBolge *R = kdl_bolge_olustur();
    KdlBolge *R2 = kdl_bolge_olustur();
    KdlBolge *O = kdl_bolge_olustur();
    /* O'daki d'nin elemanları: [d (kendisi — R dışı döngü), r (R'de, boş)]. Ziyaret kümesi
     * olmasa yürüyüş d'ye sonsuza dek döner. */
    KdlDizi *d = kdl_dizi_olustur(O, (int32_t)sizeof(void *));
    KdlDizi *r = kdl_dizi_olustur(R, 4);
    void **tampon = (void **)kdl_bolge_ayir(O, 2 * sizeof(void *));
    tampon[0] = d; tampon[1] = r;
    d->veri = tampon; d->boyut = 2; d->kapasite = 2;
    KdlTahliye *t = kdl_tahliye_basla(R, R2);
    kdl_tahliye_dizi(t, &d, oz_yuruyucu);
    kdl_tahliye_isle(t);
    uint64_t n = kdl_tahliye_tasinan(t);
    kdl_tahliye_bitir(t);
    kdl_bolge_serbest(R);
    DENETLE(tampon[0] == d && n == 1, "R dışı döngü sonlandı (yalnız R'deki boş başlık taşındı)");
    DENETLE(kdl_bolge_icerir(R2, tampon[1]) && ((KdlDizi *)tampon[1])->bolge == R2,
            "R'deki eleman R''ye taşındı, bolge = R'");
    kdl_bolge_serbest(R2);
    kdl_bolge_serbest(O);
}

static void test_zincir(void) {
    enum { N = 100000 };
    KdlBolge *R = kdl_bolge_olustur();
    KdlBolge *R2 = kdl_bolge_olustur();
    KdlBolge *X = kdl_bolge_olustur();
    void *c = zincir(R, N);
    int64_t once = zincir_toplam(X, c);
    KdlTahliye *t = kdl_tahliye_basla(R, R2);
    kdl_tahliye_dizi(t, &c, tasi_dugum);
    kdl_tahliye_isle(t);
    kdl_tahliye_bitir(t);
    kdl_bolge_serbest(R);
    DENETLE(once == (int64_t)N * (N - 1) / 2, "zincir kuruldu (toplam)");
    DENETLE(zincir_toplam(X, c) == once, "100000 düzey zincir taşındı (yığın taşmadı, UAF yok)");
    kdl_bolge_serbest(R2);
    kdl_bolge_serbest(X);
}

/* [D-838] E4k-A3a: elle kurulmuş başlık (bolge = 0, izlenmeyen bellekte) büyürse tamponu nereden alır?
 * Tahliye etkin DEĞİLKEN çağıranın bölgesinden (eski davranış — burada R); etkinken KÜRESEL bölgeden:
 * başlık R'ye gizli bir işaretçi tutmamalı. Bu test bayrağı kalıcı açtığı için EN SONDA koşar. */
static void test_elle_baslik(void) {
    KdlBolge *R = kdl_bolge_olustur();
    KdlDizi *a = (KdlDizi *)calloc(1, sizeof(KdlDizi));   /* izlenmeyen bellek (bölge dışı) */
    a->eleman_byte = 4;                                    /* bolge = NULL */
    for (int i = 0; i < 100; i++) kdl_dizi_ekle_tam(R, a, i);
    DENETLE(kdl_bolge_icerir(R, a->veri), "etkin değilken elle başlık çağıranın bölgesinden büyür (eski)");
    kdl_tahliye_etkinlestir();
    KdlDizi *b = (KdlDizi *)calloc(1, sizeof(KdlDizi));
    b->eleman_byte = 4;
    for (int i = 0; i < 100; i++) kdl_dizi_ekle_tam(R, b, i);
    DENETLE(!kdl_bolge_icerir(R, b->veri) && kdl_bolge_icerir(kdl_global_bolge_al(), b->veri),
            "tahliye etkinken elle başlık KÜRESEL bölgeden büyür (R'ye gizli işaretçi yok)");
    kdl_bolge_serbest(R);
    DENETLE(kdl_dizi_al_tam(b, 99) == 99, "R serbestinden sonra elle başlığın tamponu okunur");
    free(a); free(b);
}

int main(void) {
    test_graf();
    test_c_duzeyi();
    test_r_disi_dongu();
    test_zincir();
    test_elle_baslik();   /* bayrağı kalıcı açar — en sonda */
    printf("\n=== %d/%d test ge\xc3\xa7ti ===\n", gecen, toplam);
    return gecen == toplam ? 0 : 1;
}
