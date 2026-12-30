/*
 * KEMGU Bölge Arena Allokatörü Birim Testi (V2 F4 FAZ 0 — D-099)
 * =============================================================
 * runtime/kdl_bolge.c: blok-içi tahsis · blok-sınırı aşımı (büyüme) · oversized
 * · free-all · sızıntı bakiyesi · hizalama. ASan/UBSan ile derlenir (overflow,
 * use-after-free, hizalama-UB yakalanır).
 */
#include "kdl_bolge.h"

#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

static int toplam = 0, basarili = 0, basarisiz = 0;

static void onayla(const char *ad, int kosul) {
    toplam++;
    if (kosul) { basarili++; printf("  [%d] %s ... OK\n", toplam, ad); }
    else       { basarisiz++; printf("  [%d] %s ... HATA\n", toplam, ad); }
}

static int hizali16(const void *p) { return ((uintptr_t)p % 16u) == 0; }

/* === T1: blok-içi tahsis — distinct, hizalı, yazılabilir === */
static void test_blok_ici(void) {
    KdlBolge *b = kdl_bolge_olustur();
    onayla("olustur NULL degil", b != NULL);
    void *p1 = kdl_bolge_ayir(b, 32);
    void *p2 = kdl_bolge_ayir(b, 32);
    void *p3 = kdl_bolge_ayir(b, 64);
    onayla("uc tahsis NULL degil", p1 && p2 && p3);
    onayla("tahsisler distinct", p1 != p2 && p2 != p3 && p1 != p3);
    onayla("hepsi 16-hizali", hizali16(p1) && hizali16(p2) && hizali16(p3));
    /* yaz/oku — örtüşme yok */
    memset(p1, 0x11, 32); memset(p2, 0x22, 32); memset(p3, 0x33, 64);
    onayla("p1 yazimi p2'den etkilenmedi", ((unsigned char *)p1)[0] == 0x11
           && ((unsigned char *)p1)[31] == 0x11);
    onayla("p3 son bayti dogru", ((unsigned char *)p3)[63] == 0x33);
    kdl_bolge_serbest(b);
}

/* === T2: blok-sınırı aşımı (büyüme) — 2x40KB (>64KB) ayrı bloklara düşer === */
static void test_buyume(void) {
    KdlBolge *b = kdl_bolge_olustur();
    /* [D-910] TEMBEL blok: olusturulunca blok YOK; ilk kdl_bolge_ayir alir. */
    onayla("buyume: baslangicta 0 blok (tembel)", kdl_bolge_blok_sayisi(b) == 0);
    unsigned char *p1 = (unsigned char *)kdl_bolge_ayir(b, 40000);
    onayla("buyume: ilk 40KB tahsis", p1 != NULL);
    onayla("buyume: ilk tahsis hala 1 blok", kdl_bolge_blok_sayisi(b) == 1);
    memset(p1, 0xAB, 40000);
    /* 40000 + 40000 = 80000 > 64KB → tek 64KB blok yetmez → yeni blok ZORUNLU */
    unsigned char *p2 = (unsigned char *)kdl_bolge_ayir(b, 40000);
    onayla("buyume: ikinci 40KB tahsis", p2 != NULL);
    onayla("buyume: blok sayisi 2'ye cikti (kesin buyume)",
           kdl_bolge_blok_sayisi(b) == 2);
    memset(p2, 0xCD, 40000);
    /* örtüşme yoksa p1 hâlâ 0xAB (p2 yazımı bozmadı) */
    int p1_saglam = 1;
    for (int i = 0; i < 40000; i++) if (p1[i] != 0xAB) { p1_saglam = 0; break; }
    onayla("buyume: p1 p2 yaziminca bozulmadi (ayri bloklar)", p1_saglam);
    onayla("buyume: p1/p2 hizali", hizali16(p1) && hizali16(p2));
    kdl_bolge_serbest(b);
}

/* === T3: oversized — tek tahsis > varsayılan blok (adanmış blok) === */
static void test_oversized(void) {
    KdlBolge *b = kdl_bolge_olustur();
    uint64_t n = 128u * 1024u;   /* 128 KB > 64 KB varsayılan */
    unsigned char *p = (unsigned char *)kdl_bolge_ayir(b, n);
    onayla("oversized: 128KB tahsis NULL degil", p != NULL);
    onayla("oversized: 16-hizali", hizali16(p));
    /* [D-910] tembel: taze bolgede bos 64 KB blok YOK → yalniz adanmis blok (eskiden 2: kullanilmayan
     * varsayilan blok + adanmis). */
    onayla("oversized: yalniz adanmis blok (tembel, blok sayisi 1)", kdl_bolge_blok_sayisi(b) == 1);
    if (p) {
        memset(p, 0x7E, (size_t)n);
        onayla("oversized: ilk+son bayt yazilabilir",
               p[0] == 0x7E && p[n - 1] == 0x7E);
    } else onayla("oversized: ilk+son bayt yazilabilir", 0);
    /* oversized'dan sonra normal tahsis hâlâ çalışır */
    void *q = kdl_bolge_ayir(b, 16);
    onayla("oversized sonrasi normal tahsis", q != NULL && hizali16(q));
    kdl_bolge_serbest(b);
}

/* === T4: free-all + sızıntı bakiyesi === */
static void test_bakiye(void) {
    int taban = kdl_bolge_bakiye();
    KdlBolge *b1 = kdl_bolge_olustur();
    KdlBolge *b2 = kdl_bolge_olustur();
    onayla("iki bolge -> bakiye +2", kdl_bolge_bakiye() == taban + 2);
    /* her bölgede çoklu blok zorla (büyüme) — free-all hepsini almalı */
    for (int i = 0; i < 5; i++) { kdl_bolge_ayir(b1, 50000); kdl_bolge_ayir(b2, 50000); }
    kdl_bolge_serbest(b1);
    onayla("bir serbest -> bakiye +1", kdl_bolge_bakiye() == taban + 1);
    kdl_bolge_serbest(b2);
    onayla("tum serbest -> bakiye taban (0 delta)", kdl_bolge_bakiye() == taban);
}

/* === T7: kenar durumlar — NULL handle + taşma reddi (adversarial inceleme) === */
static void test_kenar(void) {
    /* NULL handle güvenli: ayir(NULL,..) -> NULL; serbest(NULL) -> no-op
     * (sayacı ARTIRMAZ — NULL guard, sayaç artışından önce döner). */
    onayla("ayir_dene(NULL, 16) -> NULL", kdl_bolge_ayir_dene(NULL, 16) == NULL);
    int taban = kdl_bolge_bakiye();
    kdl_bolge_serbest(NULL);
    onayla("serbest(NULL) -> no-op (bakiye degismez)", kdl_bolge_bakiye() == taban);
    /* Taşma reddi: hizalama/boyut sarması malloc'tan ÖNCE NULL döner (under-alloc YOK). */
    KdlBolge *b = kdl_bolge_olustur();
    onayla("ayir(b, UINT64_MAX) -> NULL (tasma reddi)",
           kdl_bolge_ayir_dene(b, UINT64_MAX) == NULL);
    onayla("ayir(b, UINT64_MAX-8) -> NULL (hiza tasmasi)",
           kdl_bolge_ayir_dene(b, UINT64_MAX - 8) == NULL);
    /* Taşma reddinden sonra bölge hâlâ kullanılabilir (durum bozulmadı). */
    void *p = kdl_bolge_ayir(b, 16);
    onayla("tasma reddi sonrasi normal tahsis calisir", p != NULL && hizali16(p));
    kdl_bolge_serbest(b);
}

/* === T5: hizalama — çeşitli boyutlar 16-hizalı; 8/16-bayt türler düzgün === */
static void test_hizalama(void) {
    KdlBolge *b = kdl_bolge_olustur();
    uint64_t boyutlar[] = { 1, 7, 8, 9, 15, 16, 17, 31, 33 };
    int hepsi_hizali = 1;
    for (size_t i = 0; i < sizeof(boyutlar)/sizeof(boyutlar[0]); i++) {
        void *p = kdl_bolge_ayir(b, boyutlar[i]);
        if (!p || !hizali16(p)) { hepsi_hizali = 0; break; }
    }
    onayla("tum boyutlar 16-hizali", hepsi_hizali);
    /* 8-bayt türü hizalı yaz/oku (UB yoksa ASan/UBSan temiz) */
    uint64_t *u = (uint64_t *)kdl_bolge_ayir(b, sizeof(uint64_t));
    onayla("uint64 ptr 8-hizali (>=16)", u && ((uintptr_t)u % 8u) == 0);
    if (u) { *u = 0x0123456789ABCDEFull; onayla("uint64 yaz/oku", *u == 0x0123456789ABCDEFull); }
    else onayla("uint64 yaz/oku", 0);
    /* 16-hizalı tür simülasyonu */
    typedef struct { uint64_t a, b; } Cift16;
    Cift16 *c = (Cift16 *)kdl_bolge_ayir(b, sizeof(Cift16));
    onayla("Cift16 ptr 16-hizali", c && hizali16(c));
    if (c) { c->a = 11; c->b = 22; onayla("Cift16 yaz/oku", c->a == 11 && c->b == 22); }
    else onayla("Cift16 yaz/oku", 0);
    kdl_bolge_serbest(b);
}

/* === T6: çok sayıda küçük tahsis (blok-içi yoğun bump, örtüşmez) === */
static void test_yogun(void) {
    KdlBolge *b = kdl_bolge_olustur();
    enum { N = 1000 };
    int32_t *ptrs[N];
    int ok = 1;
    for (int i = 0; i < N; i++) {
        ptrs[i] = (int32_t *)kdl_bolge_ayir(b, sizeof(int32_t));
        if (!ptrs[i]) { ok = 0; break; }
        *ptrs[i] = i;   /* benzersiz işaret */
    }
    onayla("1000 kucuk tahsis NULL degil", ok);
    int saglam = 1;
    for (int i = 0; i < N; i++) if (!ptrs[i] || *ptrs[i] != i) { saglam = 0; break; }
    onayla("1000 tahsis ortusmez (her biri kendi degeri)", saglam);
    kdl_bolge_serbest(b);
}

/* === T8 [D-777]: yerinde uzatma — yalniz EN SON tahsis, yalniz yer varsa === */
static void test_uzat(void) {
    printf("\n[T8] yerinde uzatma (kdl_bolge_uzat)\n");
    KdlBolge *b = kdl_bolge_olustur();
    unsigned char *a = (unsigned char *)kdl_bolge_ayir(b, 40);
    for (int i = 0; i < 40; i++) a[i] = (unsigned char)i;
    onayla("son tahsis uzar (40 -> 400)", kdl_bolge_uzat(b, a, 40, 400) == 1);
    int saglam = 1;
    for (int i = 0; i < 40; i++) if (a[i] != (unsigned char)i) saglam = 0;
    onayla("uzatma icerigi korur", saglam);
    for (int i = 0; i < 400; i++) a[i] = 7;
    unsigned char *c = (unsigned char *)kdl_bolge_ayir(b, 16);
    onayla("sonraki tahsis uzatilmis alanla ORTUSMEZ", c >= a + 400);
    onayla("son olmayan tahsis UZAMAZ", kdl_bolge_uzat(b, a, 400, 800) == 0);
    onayla("uzatma reddinde blok degismez", kdl_bolge_ayir(b, 16) >= (void *)(c + 16));
    onayla("blokta yer yoksa UZAMAZ", kdl_bolge_uzat(b, c, 16, 70000) == 0);
    onayla("kuculme istegi reddedilir", kdl_bolge_uzat(b, c, 16, 8) == 0);
    onayla("NULL bolge reddedilir", kdl_bolge_uzat(NULL, c, 16, 32) == 0);
    kdl_bolge_serbest(b);
}

/* === [D-828] E4k-A1a: tahliye çekirdeği ===
 * Test izleyicisi A1b'de üretilecek tip başına izleyicileri taklit eder: Dugum { sonraki, deger }.
 * R serbest bırakıldıktan SONRA kopyalar okunur — kopyada R'ye işaret eden bir alan kalsaydı
 * ASan heap-use-after-free verirdi (kapının asıl ölçüsü). */
typedef struct Dugum { struct Dugum *sonraki; int64_t deger; } Dugum;

static Dugum *dugum_tasi(KdlTahliye *t, Dugum *d) {
    int yeni = 0;
    Dugum *k = (Dugum *)kdl_tahliye_tasi(t, d, sizeof(Dugum), &yeni);
    if (yeni) k->sonraki = dugum_tasi(t, k->sonraki);          /* yalnız ilk kopyada izle */
    else if (k && k == d && kdl_tahliye_ziyaret(t, k))          /* R dışı: taşınmaz, alanı güncellenir */
        k->sonraki = dugum_tasi(t, k->sonraki);
    return k;
}

static void test_tahliye(void) {
    KdlBolge *r = kdl_bolge_olustur(), *r2 = kdl_bolge_olustur(), *dis = kdl_bolge_olustur();
    Dugum *a = (Dugum *)kdl_bolge_ayir(r, sizeof(Dugum));
    Dugum *b = (Dugum *)kdl_bolge_ayir(r, sizeof(Dugum));
    Dugum *x = (Dugum *)kdl_bolge_ayir(dis, sizeof(Dugum));   /* R DIŞI (ana bölge benzeri) */
    a->sonraki = b; a->deger = 40;
    b->sonraki = a; b->deger = 2;                                /* döngüsel: a <-> b */
    x->sonraki = a; x->deger = 7;
    onayla("tahliye: icerir R ici", kdl_bolge_icerir(r, a) && kdl_bolge_icerir(r, b));
    onayla("tahliye: icerir R disi / NULL", !kdl_bolge_icerir(r, x) && !kdl_bolge_icerir(r, NULL));
    onayla("tahliye: icerir kullanilan sonrasi degil",
           !kdl_bolge_icerir(r, (unsigned char *)b + 4096));

    KdlTahliye *t = kdl_tahliye_basla(r, r2);
    /* kök: R dışı x (ör. ana bölgedeki yapı) — kendisi taşınmaz, alanı güncellenir */
    Dugum *xk = dugum_tasi(t, x);
    onayla("tahliye: R disi tasinmadi", xk == x);
    Dugum *ak = x->sonraki, *bk = ak ? ak->sonraki : NULL;
    onayla("tahliye: R ici kopyalandi (yeni adres, R')",
           ak && ak != a && kdl_bolge_icerir(r2, ak) && bk && bk != b && kdl_bolge_icerir(r2, bk));
    onayla("tahliye: dongu korundu (a' <-> b')", bk && bk->sonraki == ak);
    onayla("tahliye: her nesne bir kez", kdl_tahliye_tasinan(t) == 2);
    int yeni = 1;
    onayla("tahliye: ikinci tasi ayni kopya", kdl_tahliye_tasi(t, a, sizeof(Dugum), &yeni) == ak && !yeni);
    onayla("tahliye: R disi ziyaret bir kez", kdl_tahliye_ziyaret(t, x) == 0);
    kdl_tahliye_bitir(t);
    kdl_bolge_serbest(r);                                        /* R topluca serbest */
    onayla("tahliye: R serbestten sonra kopya okunur (ASan: UAF yok)",
           ak->deger == 40 && bk->deger == 2 && ak->sonraki->sonraki == ak && x->sonraki == ak);
    kdl_bolge_serbest(r2);
    kdl_bolge_serbest(dis);
}

/* === [D-1066] çok bloklu bölge: kullanım sayacı, tahliyenin blok tablosu ve ekleme, listeyi baştan yürüyen
 * tanımla aynı yanıtı verir === */
#define COK 40
static uint64_t blok_doldur(KdlBolge *b, unsigned char **p, int n, uint64_t boy) {
    uint64_t top = 0;
    for (int i = 0; i < n; i++) {
        uint64_t once = kdl_bolge_kullanim(b);
        p[i] = (unsigned char *)kdl_bolge_ayir(b, boy);
        uint64_t art = kdl_bolge_kullanim(b) - once;
        if (!p[i] || art < boy || art > boy + 96) return 0;   /* artış = tahsis + hiza payı (büyük tampon 64 bayt, D-1711) */
        top += art;
    }
    return top;
}
static void test_cok_blok(void) {
    printf("\n[T9] cok bloklu bolge\n");
    KdlBolge *r = kdl_bolge_olustur(), *dis = kdl_bolge_olustur(), *r2 = kdl_bolge_olustur();
    unsigned char *p[COK], *q[COK], *z[3];
    uint64_t tp = blok_doldur(r, p, COK, 60000), tq = blok_doldur(dis, q, COK, 60000);
    onayla("40 blok: kullanim her tahsiste dogru artar", tp && tp == kdl_bolge_kullanim(r));
    KdlTahliye *t = kdl_tahliye_basla(r, r2);
    int ayni = 1, ic = 0;
    for (int i = 0; i < COK; i++) {
        const unsigned char *s[] = { p[i], p[i] + 59999, p[i] + 60064, p[i] - 64, q[i], q[i] + 59999 };
        for (int k = 0; k < 6; k++) {
            if (kdl_tahliye_icerir(t, s[k]) != kdl_bolge_icerir(r, s[k])) ayni = 0;
            ic += kdl_tahliye_icerir(t, s[k]);
        }
    }
    onayla("tahliye tablosu listeyle ayni yanit", ayni && ic == 2 * COK);
    onayla("tahliye tablosu NULL", !kdl_tahliye_icerir(t, NULL) && !kdl_tahliye_icerir(NULL, p[0]));
    kdl_tahliye_bitir(t);

    uint64_t tz = blok_doldur(r2, z, 3, 60000);
    unsigned char *son = (unsigned char *)kdl_bolge_ayir(r2, 16);
    tz = kdl_bolge_kullanim(r2);
    kdl_bolge_ekle(r2, r);                                  /* dolu üste */
    onayla("ekle: kullanim toplanir", kdl_bolge_kullanim(r2) == tz + tp);
    onayla("ekle: blok sayisi toplanir", kdl_bolge_blok_sayisi(r2) == 3 + COK);
    onayla("ekle: ustun etkin blogu degismez", (unsigned char *)kdl_bolge_ayir(r2, 16) == son + 16);
    KdlBolge *bos = kdl_bolge_olustur();
    kdl_bolge_ekle(bos, dis);                               /* boş üste */
    onayla("ekle: bos uste kullanim", tq && kdl_bolge_kullanim(bos) == tq);
    int hep = 1;
    for (int i = 0; i < COK; i++) if (!kdl_bolge_icerir(r2, p[i]) || !kdl_bolge_icerir(bos, q[i])) hep = 0;
    for (int i = 0; i < 3; i++) if (!kdl_bolge_icerir(r2, z[i])) hep = 0;
    onayla("ekle: hicbir blok kaybolmaz", hep);
    kdl_bolge_serbest(r2);
    kdl_bolge_serbest(bos);
}

/* [D-1064] kdl_bolge_ekle son blogu saklar: hicbir blok kaybolmaz, ust'un etkin blogu degismez ve n ekleme n^2 blok
 * gezmez. */
static void test_ekle(void) {
    for (int yon = 0; yon < 2; yon++) {
        KdlBolge *ust = kdl_bolge_olustur(), *alt = kdl_bolge_olustur();
        KdlBolge *uzun = yon ? alt : ust, *kisa = yon ? ust : alt;
        for (int i = 0; i < 5; i++) memset(kdl_bolge_ayir(uzun, 60000), i, 60000);
        unsigned char *k = (unsigned char *)kdl_bolge_ayir(kisa, 100);
        memset(k, 77, 100);
        unsigned char *son = (unsigned char *)kdl_bolge_ayir(ust, 16);
        uint64_t bayt = kdl_bolge_bayt(ust) + kdl_bolge_bayt(alt);
        kdl_bolge_ekle(ust, alt);
        onayla("ekle: bloklar korunur", kdl_bolge_bayt(ust) == bayt && kdl_bolge_icerir(ust, k) && k[99] == 77);
        onayla("ekle: etkin blok degismez", (unsigned char *)kdl_bolge_ayir(ust, 16) == son + 16);
        onayla("ekle: tasinan bolge ust'tur", kdl_bolge_asil(alt) == ust);
        kdl_bolge_serbest(ust);
    }
    KdlBolge *bos = kdl_bolge_olustur(), *b1 = kdl_bolge_olustur(), *b2 = kdl_bolge_olustur();
    void *p1 = kdl_bolge_ayir(b1, 60000), *p2 = kdl_bolge_ayir(b1, 60000), *p3 = kdl_bolge_ayir(b2, 16);
    kdl_bolge_ekle(bos, b1);
    kdl_bolge_ekle(bos, b2);
    onayla("ekle: bos ust, art arda iki alt", kdl_bolge_icerir(bos, p1) && kdl_bolge_icerir(bos, p2) && kdl_bolge_icerir(bos, p3));
    kdl_bolge_serbest(bos);
    KdlBolge *top = kdl_bolge_olustur();
    kdl_bolge_ayir(top, 16);
    clock_t t0 = clock();
    for (int i = 0; i < 20000; i++) { KdlBolge *b = kdl_bolge_olustur(); kdl_bolge_ayir(b, 16); kdl_bolge_ekle(top, b); }
    double sn = (double)(clock() - t0) / CLOCKS_PER_SEC;
    printf("  20000 ekleme %.3f sn\n", sn);
    onayla("ekle: 20000 ekleme karesel degil", sn < 1.0 && kdl_bolge_bayt(top) >= 20000u * 16u);
    kdl_bolge_serbest(top);
}

int main(void) {
    printf("KEMGU Bolge Arena Allokatoru Birim Testi (F4.0)\n");
    printf("================================================\n");
    test_blok_ici();
    test_buyume();
    test_oversized();
    test_bakiye();
    test_hizalama();
    test_yogun();
    test_kenar();
    test_uzat();
    test_tahliye();   /* [D-828] */
    test_cok_blok();
    test_ekle();
    printf("------------------------------------------------\n");
    printf("Toplam: %d | Basarili: %d | Basarisiz: %d\n", toplam, basarili, basarisiz);
    printf("Sizinti bakiyesi (test sonu): %d (0 beklenir)\n", kdl_bolge_bakiye());
    if (kdl_bolge_bakiye() != 0) { printf("HATA: sizinti bakiyesi 0 degil!\n"); basarisiz++; }
    if (basarisiz == 0) printf("Tum bolge testleri gecti!\n");
    return basarisiz > 0 ? 1 : 0;
}
