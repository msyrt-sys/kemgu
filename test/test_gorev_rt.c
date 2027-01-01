/*
 * KEMGU Katman 2 (Concurrency / DRF V1) — görev runtime birim testi
 *
 * runtime/kdl_runtime.c'deki kdl_gorev_basla_kapanis / kdl_gorev_birlestir
 * ciftini DOGRUDAN (codegen'den bagimsiz) sinar. Codegen tarafinin uctan uca
 * kaniti ayrica test_llvm.c'dedir; burada runtime SEMANTIGI kanitlanir.
 *
 * NEDEN AYRI BIR TEST: bir gorev testinin "42 dondu" demesi, thread'in
 * gercekten spawn edildigini KANITLAMAZ. Bu dosya o ayrimi (ve S1/S2 bolge
 * sahipligini) sayaclarla acikca olcer.
 *
 * D-296 GUNCELLEMESI: eskiden thread yaratilamazsa gorev SIRALI calistiriliyordu
 * (fallback) ve iki yol AYNI sonucu uretiyordu — ayrimi gormek icin sayaclar
 * sarttir. Fallback artik KALDIRILDI (spawn basarisizligi -> kdl_panik), cunku
 * sirali calistirma bloklayan kanal islemi yapan bir govdede KALICI KILITLENME
 * uretiyordu (olculdu: exit 124). Sayaclar korundu: `kdl_gorev_sirali_sayisi`
 * artik bir INVARYANT TANIGIDIR (daima 0 — test [9]).
 */

/* [D-480] POSIX ozellik-test makrosu — HER #include'DAN ONCE (D-474 ile ayni
 * kural). `-std=c11` kati ISO'dur; onsuz `nanosleep`/`struct timespec` glibc'de
 * GIZLIDIR. Windows'ta tanimlanmaz -> o dal etkilenmez. */
#if !defined(_WIN32) && !defined(_POSIX_C_SOURCE)
#  define _POSIX_C_SOURCE 200112L
#endif

#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include "../runtime/kdl_bolge.h"   /* KDL_SAYAC_T (D-1326) */

#if defined(_WIN32)
  #include <windows.h>
  static void kisa_bekle(int ms) { Sleep((DWORD)ms); }
#else
  /* [D-480] `usleep` DEGIL `nanosleep`.
   *
   * `-std=c11` KATI ISO'dur ve glibc POSIX bildirimlerini gizler; ustelik
   * `usleep`/`useconds_t` POSIX.1-2008'de KALDIRILDI (obsolete) ve glibc'de
   * ancak `_DEFAULT_SOURCE` ile gorunur. Linux'ta olculdu:
   *   error: 'useconds_t' undeclared
   * `nanosleep` POSIX.1-2001'dir ve `_POSIX_C_SOURCE 200112L` ile gorunur --
   * yani kaldirilmis bir API'yi geri acmak yerine GECERLI olani kullanmak
   * hem dogru hem daha az makro gerektiriyor. Windows dali DEGISMEDI.
   * ⚠ `_POSIX_C_SOURCE` DOSYANIN BASINDA tanimli (her #include'dan ONCE);
   * burada tanimlamak GEC KALIRDI -- <stdio.h> zaten islenmis olurdu. */
  #include <time.h>
  static void kisa_bekle(int ms) {
      struct timespec ts;
      ts.tv_sec  = ms / 1000;
      ts.tv_nsec = (long)(ms % 1000) * 1000000L;
      nanosleep(&ts, NULL);
  }
#endif

static int toplam_test = 0;
static int basarili = 0;
static int basarisiz = 0;

static void test_sonuc(const char *ad, int durum) {
    toplam_test++;
    if (durum) {
        basarili++;
        printf("  [%d] %s ... \xe2\x9c\x93\n", toplam_test, ad);
    } else {
        basarisiz++;
        printf("  [%d] %s ... \xe2\x9c\x97\n", toplam_test, ad);
    }
}

/* Runtime API (kdl_runtime.c) — codegen'in urettigi `declare`lerle ayni ABI.
 * D-294: donusler int64_t (T genisletme; `görev<metin>` gibi isaretci T'ler
 * icin i32 tasima isaretciyi kirpardi). Bu bildirimler tanimla BIREBIR
 * eslesmeli: ayri derleme birimleri oldugu icin uyusmazligi linker YAKALAMAZ
 * ve test dusuk 32 biti okuyup YANLIS SEBEPLE gecerdi. */
typedef int64_t (*KdlGorevBare)(void *rho);
typedef int64_t (*KdlGorevKapanis)(void *rho, void *env);
typedef struct KdlGorevOpak KdlGorevOpak;

/* D-309: 4. param rho_serbest — codegen'in POZITIF confinement kanitinin
 * sonucu. 0 = kanit yok -> ρ_sahip sizdirilir (eski davranis), 1 = kanitli
 * -> join'de serbest. Bildirim tanimla BIREBIR eslesmeli (yukaridaki not). */
extern KdlGorevOpak *kdl_gorev_basla_kapanis(KdlGorevBare fn_bare,
                                             KdlGorevKapanis fn_kapanis,
                                             void *env, int32_t rho_serbest);
extern int64_t kdl_gorev_birlestir(KdlGorevOpak *g);
extern KDL_SAYAC_T kdl_gorev_thread_sayisi;
extern uint64_t kdl_gorev_sirali_sayisi;
extern int kdl_bolge_bakiye(void);   /* D-309 olcum kapisi: acik bolge sayisi */

/* Katman 2 / R-KANAL runtime */
typedef struct KdlKanalOpak KdlKanalOpak;
extern KdlKanalOpak *kdl_kanal_olustur(int32_t kapasite);
extern void kdl_kanal_gonder(KdlKanalOpak *k, int64_t deger);   /* D-295 */
extern int64_t kdl_kanal_al(KdlKanalOpak *k);                    /* D-295 */
extern void kdl_kanal_serbest(KdlKanalOpak *k);

/* === 1: bare yol (env == NULL) — codegen'in yakalamasiz lambda'si ===
 * Lifted lambda imzasi: i32 @lambda_N(ptr %rho) */
static void *bare_gorulen_rho;
static int64_t isci_bare(void *rho) {
    bare_gorulen_rho = rho;
    return 42;
}

static void test_bare_yol(void) {
    bare_gorulen_rho = NULL;
    KdlGorevOpak *g = kdl_gorev_basla_kapanis(isci_bare, NULL, NULL, 0);
    int64_t r = kdl_gorev_birlestir(g);
    test_sonuc("bare (env=NULL): sonuc 42", r == 42);
    /* R-GÖREV: gorev KENDI ρ_sahip'ini alir -> govdeye NULL olmayan ρ gecer. */
    test_sonuc("bare: gorev govdesine ρ_sahip gecti (NULL degil)",
               bare_gorulen_rho != NULL);
}

/* === 2: kapanis yolu (env != NULL) — yakalamali lambda ===
 * Lifted lambda imzasi: i32 @lambda_N(ptr %rho, ptr %env) */
static int64_t isci_kapanis(void *rho, void *env) {
    (void)rho;
    return *(int32_t *)env + 2;
}

static void test_kapanis_yolu(void) {
    int32_t yakalanan = 40;
    KdlGorevOpak *g = kdl_gorev_basla_kapanis(NULL, isci_kapanis, &yakalanan, 0);
    int64_t r = kdl_gorev_birlestir(g);
    test_sonuc("kapanis (env!=NULL): env okundu, sonuc 42", r == 42);
}

/* [D-1333] Bit 1: ortam gorevindir; birlestirme onu birakir, bit 0'dan bagimsiz.
 * Sizintiyi test/gorev_rho/r25 (LeakSanitizer) olcer. */
static void test_ortam_birakilir(void) {
    int taban = kdl_bolge_bakiye();
    int tamam = 1;
    for (int32_t b = 2; b <= 3; b++) {
        int32_t *o = (int32_t *)malloc(sizeof(int32_t));
        if (!o) { tamam = 0; break; }
        *o = 40;
        KdlGorevOpak *g = kdl_gorev_basla_kapanis(NULL, isci_kapanis, o, b);
        if (kdl_gorev_birlestir(g) != 42) tamam = 0;
    }
    test_sonuc("D-1333: sahipli ortam (bayrak 2 ve 3) okundu, sonuc 42", tamam);
    test_sonuc("D-1333: bayrak 2 rho'yu birakmaz (+1), 3 birakir (+0)",
               kdl_bolge_bakiye() - taban == 1);
}

/* === 3: GERCEK thread mi, sirali fallback mi? ===
 * Sonuc dogrulugu bu ayrimi gostermez — sayac gosterir. */
static void test_gercek_thread(void) {
    uint64_t once_thread = kdl_gorev_thread_sayisi;
    uint64_t once_sirali = kdl_gorev_sirali_sayisi;
    KdlGorevOpak *g = kdl_gorev_basla_kapanis(isci_bare, NULL, NULL, 0);
    (void)kdl_gorev_birlestir(g);
    test_sonuc("GERCEK thread spawn edildi (sirali fallback DEGIL)",
               kdl_gorev_thread_sayisi == once_thread + 1 &&
               kdl_gorev_sirali_sayisi == once_sirali);
}

/* === 3b: D-296 INVARYANTI — sirali fallback ARTIK YOK ===
 * Fallback kaldirildi (spawn basarisizligi -> kdl_panik). Bu sayac bu yuzden
 * PROGRAM BOYUNCA 0 kalmali. Sifirdan farkli okunmasi, fallback'in bir sekilde
 * geri geldigini gosterir — ki o durumda bloklayan kanal islemi yapan bir gorev
 * KILITLENIR (olculdu: exit 124). Bu, ucuz ama gercek bir regresyon bekcisidir. */
static void test_sirali_fallback_yok(void) {
    test_sonuc("D-296: sirali fallback HIC devreye girmedi (sayac 0)",
               kdl_gorev_sirali_sayisi == 0);
}

/* === 4: S1/S2 — her gorev KENDI bolgesini sahiplenir ===
 * S2 (baslangic sahipligi) + S1 (tekil sahiplik): iki ayri gorev ayni ρ'yu
 * PAYLASMAMALI. Paylassalardi iki thread ayni bump-allokatore es zamanli
 * yazardi -> veri yarisi. Bu test o paylasimin OLMADIGINI dogrudan olcer. */
static void *rho_a;
static void *rho_b;
static int64_t isci_a(void *rho) { rho_a = rho; return 1; }
static int64_t isci_b(void *rho) { rho_b = rho; return 2; }

static void test_bolge_ayrikligi(void) {
    rho_a = NULL; rho_b = NULL;
    KdlGorevOpak *ga = kdl_gorev_basla_kapanis(isci_a, NULL, NULL, 0);
    KdlGorevOpak *gb = kdl_gorev_basla_kapanis(isci_b, NULL, NULL, 0);
    int64_t ra = kdl_gorev_birlestir(ga);
    int64_t rb = kdl_gorev_birlestir(gb);
    test_sonuc("iki gorev: sonuclar karismadi (1 ve 2)", ra == 1 && rb == 2);
    test_sonuc("S2: her gorev ρ_sahip aldi (ikisi de NULL degil)",
               rho_a != NULL && rho_b != NULL);
    test_sonuc("S1: iki gorevin ρ_sahip'i AYRI (bolge paylasilmiyor)",
               rho_a != rho_b);
}

/* === 5: cok gorev — sonuc/handle karismasi yok === */
static int64_t isci_sabit_7(void *rho) { (void)rho; return 7; }

static void test_cok_gorev(void) {
    KdlGorevOpak *gs[8];
    int ok = 1;
    for (int i = 0; i < 8; i++)
        gs[i] = kdl_gorev_basla_kapanis(isci_sabit_7, NULL, NULL, 0);
    for (int i = 0; i < 8; i++)
        if (kdl_gorev_birlestir(gs[i]) != 7) ok = 0;
    test_sonuc("8 es zamanli gorev: hepsi 7 dondu", ok);
}

/* === 6: NULL handle — D-296'da SESSIZ-0 KAPATILDI ===
 * Eskiden burada `kdl_gorev_birlestir(NULL) == 0` iddia ediliyordu ve bu
 * "savunmaci" gorunuyordu; aslinda SESSIZ YANLIS CEVAPTI: donen 0, gercekten
 * 0 donmus bir gorevden ayirt edilemez (D-292'nin bos-kanal hatasiyla ayni
 * sinif). Artik kdl_panik ile GURULTULU olduğu icin bu yol IN-PROCESS test
 * EDILEMEZ (panik abort eder, test kosucusunu de oldururdu).
 * Kapsama: davranis kdl_runtime.c'de belgeli; tetikleyicisi yalnizca OOM
 * (kdl_gorev_basla_kapanis'in malloc/bolge basarisizligi). Ayri-surec testi
 * gerekseydi calistir_* hedefi yazilirdi — maliyeti faydasini asiyor. */

/* ========================================================================
 * KANAL (R-KANAL) — bloklama semantigi
 * ======================================================================== */

/* === 7: BOS kanalda kdl_kanal_al BLOKLAR ===
 * Bu testin ayirt ediciligi kritik: gonderici BILEREK gecikir, boylece alici
 * kesinlikle once kanal_al'a girer. ESKI (bloklamayan) surumde bu DETERMINISTIK
 * olarak 0 donerdi ve o 0, gercekten gonderilmis bir 0'dan ayirt edilemezdi.
 * Bloklayan surumde 42 doner. */
static KdlKanalOpak *kanal_gecikmeli;
static int64_t isci_gecikmeli_gonder(void *rho) {
    (void)rho;
    kisa_bekle(60);                       /* alici once kanal_al'a girsin */
    kdl_kanal_gonder(kanal_gecikmeli, 42);
    return 0;
}

static void test_kanal_al_bos_bloklar(void) {
    kanal_gecikmeli = kdl_kanal_olustur(4);
    KdlGorevOpak *g = kdl_gorev_basla_kapanis(isci_gecikmeli_gonder, NULL, NULL, 0);
    int64_t v = kdl_kanal_al(kanal_gecikmeli);   /* BLOKLAMALI */
    (void)kdl_gorev_birlestir(g);
    test_sonuc("bos kanalda kanal_al BLOKLAR (0 degil, 42 alir)", v == 42);
    kdl_kanal_serbest(kanal_gecikmeli);
}

/* === 8: DOLU kanalda kdl_kanal_gonder BLOKLAR (akis denetimi) ===
 * Kapasite 2, 5 mesaj -> gonderici en az 3 kez dolu-bloklar. Eski surumde
 * tasan mesajlar SESSIZCE DUSERDI -> toplam 15 degil, 3 (1+2) cikardi. */
static KdlKanalOpak *kanal_akis;
static int64_t isci_bes_gonder(void *rho) {
    (void)rho;
    for (int32_t i = 1; i <= 5; i++) kdl_kanal_gonder(kanal_akis, i);
    return 0;
}

static void test_kanal_gonder_dolu_bloklar(void) {
    kanal_akis = kdl_kanal_olustur(2);            /* bilincli kucuk kapasite */
    KdlGorevOpak *g = kdl_gorev_basla_kapanis(isci_bes_gonder, NULL, NULL, 0);
    kisa_bekle(60);                               /* gonderici dolu-bloklasin */
    int64_t toplam = 0;
    int sira_ok = 1;
    for (int32_t i = 1; i <= 5; i++) {
        int64_t v = kdl_kanal_al(kanal_akis);
        if (v != i) sira_ok = 0;                  /* FIFO sirasi korunmali */
        toplam += v;
    }
    (void)kdl_gorev_birlestir(g);
    test_sonuc("dolu kanalda kanal_gonder BLOKLAR (5 mesaj, kap=2, toplam 15)",
               toplam == 15);
    test_sonuc("kanal FIFO sirasi korunur (1,2,3,4,5)", sira_ok);
    kdl_kanal_serbest(kanal_akis);
}

/* === 9: NULL kanal savunmasi === */
static void test_kanal_null(void) {
    kdl_kanal_gonder(NULL, 1);                    /* cokmemeli */
    test_sonuc("kdl_kanal_al(NULL) cokmeden 0 doner", kdl_kanal_al(NULL) == 0);
}

/* === 10: D-309 — ρ_sahip KOSULLU serbest birakma (OLCUM KAPISI) ===
 * "Serbest biraktik" demek yetmez; ACIK BOLGE SAYISI olculur. kdl_bolge_bakiye()
 * = olusturulan - serbest. Iki gorev ayni govdeyle kosar; tek fark bayrak:
 *   rho_serbest=0 -> bakiye +1 (eski davranis: sizdir)
 *   rho_serbest=1 -> bakiye +0 (ρ_sahip join'de geri verildi)
 * Bayragin ETKISIZ olmasi (ikisi de +1) veya kanitsiz serbest (ikisi de +0)
 * bu testte GURULTULU duser. */
static void test_rho_sahip_serbest(void) {
    int taban = kdl_bolge_bakiye();
    KdlGorevOpak *g0 = kdl_gorev_basla_kapanis(isci_bare, NULL, NULL, 0);
    (void)kdl_gorev_birlestir(g0);
    int sizdiran = kdl_bolge_bakiye() - taban;
    test_sonuc("D-309: kanitsiz gorev (rho_serbest=0) ρ_sahip'i SIZDIRIR (+1)",
               sizdiran == 1);

    int taban2 = kdl_bolge_bakiye();
    KdlGorevOpak *g1 = kdl_gorev_basla_kapanis(isci_bare, NULL, NULL, 1);
    int64_t r = kdl_gorev_birlestir(g1);
    int hapsedilen = kdl_bolge_bakiye() - taban2;
    test_sonuc("D-309: kanitli gorev (rho_serbest=1) ρ_sahip'i GERI VERIR (+0)",
               hapsedilen == 0);
    test_sonuc("D-309: serbest birakma sonucu BOZMADI (42)", r == 42);
}

/* === 11-13: [D-1785] G793 — BÖLGENİN SAHİBİ ===
 * Bölgeden kilitsiz ayıran tek iş parçacığı sahibidir; dizi büyümesi dizinin kendi bölgesini yalnız sahibiyken kullanır.
 * Görevin bölgesini başlatan açar: sahiplik orada kalırsa kanaldan dizi alan başlatan, görevle aynı anda ayırır.
 * Bu testler zamanlamaya bağlı değildir; yarışın kendisini test/gorev_sahip_harness.sh (TSan) ölçer. */
extern void *kdl_dizi_olustur(KdlBolge *rho, int32_t eleman_byte);
extern void kdl_dizi_ekle_tam(KdlBolge *rho, void *d, int32_t deger);
extern int32_t kdl_dizi_al_tam(void *d, int32_t i);
extern int32_t kdl_dizi_boyut(void *d);
extern KdlBolge *kdl_global_bolge_al(void);
extern int64_t kdl_gorev_birlestir_bolge(KdlBolge *rho, KdlGorevOpak *g);

static void bekle_en_az(_Atomic int *s, int n) { while (atomic_load(s) < n) kisa_bekle(1); }
static void *dizi_tamponu(void *d) { return *(void **)d; }   /* KdlDizi.veri ilk alandır (kdl_dizi.inc) */

static _Atomic int sahip_hazir, sahip_devam;
static KdlBolge *sahip_rho;
static void *sahip_dizi;
static int sahip_ic;
static int64_t isci_sahip(void *rho) {
    sahip_rho = (KdlBolge *)rho;
    sahip_ic = kdl_bolge_bu_is_parcacigi(sahip_rho);
    sahip_dizi = kdl_dizi_olustur(sahip_rho, 4);
    atomic_store(&sahip_hazir, 1);
    bekle_en_az(&sahip_devam, 1);
    return 42;
}

static void test_bolge_sahibi(void) {
    KdlBolge *benim = kdl_bolge_olustur();
    atomic_store(&sahip_hazir, 0); atomic_store(&sahip_devam, 0);
    KdlGorevOpak *g = kdl_gorev_basla_kapanis(isci_sahip, NULL, NULL, 0);
    bekle_en_az(&sahip_hazir, 1);
    int disarida = kdl_bolge_bu_is_parcacigi(sahip_rho);
    for (int32_t i = 0; i < 5; i++) kdl_dizi_ekle_tam(benim, sahip_dizi, i);
    int ayri = !kdl_bolge_icerir(sahip_rho, dizi_tamponu(sahip_dizi)) && kdl_bolge_icerir(benim, dizi_tamponu(sahip_dizi));
    atomic_store(&sahip_devam, 1);
    int64_t r = kdl_gorev_birlestir(g);
    test_sonuc("D-1785: gorev kendi bolgesinin sahibi", sahip_ic == 1);
    test_sonuc("D-1785: gorev kosarken baslatan sahip DEGIL", disarida == 0);
    test_sonuc("D-1785: baslatan, gorevin dizisini kendi bolgesinden buyutur", ayri);
    test_sonuc("D-1785: birlestirince bolge birlestirenindir", r == 42 && kdl_bolge_bu_is_parcacigi(sahip_rho));
    for (int32_t i = 5; i < 20; i++) kdl_dizi_ekle_tam(benim, sahip_dizi, i);
    int saglam = kdl_dizi_boyut(sahip_dizi) == 20;
    for (int32_t i = 0; i < 20; i++) if (kdl_dizi_al_tam(sahip_dizi, i) != i) saglam = 0;
    test_sonuc("D-1785: birlestirmeden sonra dizi kendi bolgesinde buyur, icerik korunur",
               saglam && kdl_bolge_icerir(sahip_rho, dizi_tamponu(sahip_dizi)));
    kdl_bolge_serbest(benim);
}

/* Katılan bölge (bit 2) birleştirenin bölgesi olur; sızdıran (0) iki birleştirmede de sahiplenilir. */
static int64_t isci_dizi_ver(void *rho) {
    void *d = kdl_dizi_olustur((KdlBolge *)rho, 4);
    for (int32_t i = 0; i < 6; i++) kdl_dizi_ekle_tam((KdlBolge *)rho, d, i);
    rho_a = rho;
    return (int64_t)(intptr_t)d;
}
static void test_birlestirme_sahibi(void) {
    int tamam = 1;
    for (int32_t bayrak = 0; bayrak <= 4; bayrak += 4) {
        KdlBolge *ust = kdl_bolge_olustur();
        void *d = (void *)(intptr_t)kdl_gorev_birlestir_bolge(ust, kdl_gorev_basla_kapanis(isci_dizi_ver, NULL, NULL, bayrak));
        KdlBolge *asil = kdl_bolge_asil((KdlBolge *)rho_a);
        if (asil != (bayrak ? ust : (KdlBolge *)rho_a) || !kdl_bolge_bu_is_parcacigi(asil)) tamam = 0;
        for (int32_t i = 6; i < 40; i++) kdl_dizi_ekle_tam(NULL, d, i);
        for (int32_t i = 0; i < 40; i++) if (kdl_dizi_al_tam(d, i) != i) tamam = 0;
        if (!kdl_bolge_icerir(asil, dizi_tamponu(d))) tamam = 0;
        kdl_bolge_serbest(ust);
    }
    test_sonuc("D-1785: birlestir_bolge: sizdiran ve katilan bolgenin dizisi birlestirende buyur", tamam);
}

/* Biten görevin yuvasını alan yeni görev, birleştirilmemiş bölgenin sahibi olmamalı: birleştiren de onu sahiplenecek. */
static _Atomic int bitmis_hazir;
static int64_t isci_bitmis(void *rho) {
    rho_a = rho;
    atomic_store(&bitmis_hazir, 1);
    return 0;
}
static int64_t isci_bitmis_sor(void *rho) { (void)rho; return kdl_bolge_bu_is_parcacigi((KdlBolge *)rho_a); }
static void test_bitmis_gorev_sahipsiz(void) {
    int n = 0;
    for (int i = 0; i < 10; i++) {
        atomic_store(&bitmis_hazir, 0);
        KdlGorevOpak *g = kdl_gorev_basla_kapanis(isci_bitmis, NULL, NULL, 0);
        bekle_en_az(&bitmis_hazir, 1);   /* önceki turun bölgesi sorulmasın */
        kisa_bekle(5);   /* yuvası çoğu turda boşalır; boşalmadıysa da beklenen aynıdır */
        n += (int)kdl_gorev_birlestir(kdl_gorev_basla_kapanis(isci_bitmis_sor, NULL, NULL, 1));
        n += kdl_bolge_bu_is_parcacigi((KdlBolge *)rho_a);
        (void)kdl_gorev_birlestir(g);
        n += !kdl_bolge_bu_is_parcacigi((KdlBolge *)rho_a);
    }
    test_sonuc("D-1785: bitmis, birlestirilmemis gorevin bolgesi kimsenin degil", n == 0);
}

/* Yeni görevler bitenlerin iş parçacığı adresini ve sayaç yuvasını FARKLI eşlemeyle alabilir. Bölgenin kimliği adres olsaydı
 * bitenin genel bölgesini iki canlı görev birden kendinin sayardı. */
#define SB_N 6
static KdlBolge *sb_genel[SB_N];
static int sb_iddia[SB_N][SB_N];
static _Atomic int sb_sira, sb_kapi;
static int64_t isci_sb_ilk(void *rho) {
    (void)rho;
    int ben = atomic_fetch_add(&sb_sira, 1);
    sb_genel[ben] = kdl_global_bolge_al();
    atomic_fetch_add(&sb_kapi, 1);
    bekle_en_az(&sb_kapi, SB_N);
    return 0;
}
static int64_t isci_sb_son(void *rho) {
    (void)rho;
    int ben = atomic_fetch_add(&sb_sira, 1);
    for (int i = 0; i < SB_N; i++) if (kdl_bolge_bu_is_parcacigi(sb_genel[i])) sb_iddia[i][ben] = 1;
    atomic_fetch_add(&sb_kapi, 1);
    bekle_en_az(&sb_kapi, SB_N);
    (void)kdl_global_bolge_al();
    atomic_fetch_add(&sb_kapi, 1);
    bekle_en_az(&sb_kapi, 2 * SB_N);
    for (int i = 0; i < SB_N; i++) if (kdl_bolge_bu_is_parcacigi(sb_genel[i])) sb_iddia[i][ben] = 1;
    return 0;
}
static void test_tek_sahip(void) {
    int fazla = 0, sahipli = 0;
    for (int tur = 0; tur < 8; tur++) {
        KdlGorevOpak *g[SB_N];
        KdlGorevBare is[2] = { isci_sb_ilk, isci_sb_son };
        memset(sb_iddia, 0, sizeof sb_iddia);
        for (int f = 0; f < 2; f++) {
            atomic_store(&sb_sira, 0); atomic_store(&sb_kapi, 0);
            for (int i = 0; i < SB_N; i++) g[i] = kdl_gorev_basla_kapanis(is[f], NULL, NULL, 1);
            for (int i = 0; i < SB_N; i++) (void)kdl_gorev_birlestir(g[(i + tur) % SB_N]);
        }
        for (int i = 0; i < SB_N; i++) {
            int n = kdl_bolge_bu_is_parcacigi(sb_genel[i]);
            for (int j = 0; j < SB_N; j++) n += sb_iddia[i][j];
            if (n > 1) fazla++;
            if (n == 1) sahipli++;
        }
    }
    test_sonuc("D-1785: biten gorevin genel bolgesinin en cok BIR sahibi var", fazla == 0);
    test_sonuc("D-1785: genel bolge sonraki goreve kalir (sahipli bolge var)", sahipli > 0);
}

int main(void) {
    printf("=== KEMGU gorev runtime (Katman 2 / DRF V1) testleri ===\n");
    test_bare_yol();
    test_kapanis_yolu();
    test_ortam_birakilir();
    test_gercek_thread();
    test_bolge_ayrikligi();
    test_cok_gorev();
    test_sirali_fallback_yok();
    test_kanal_al_bos_bloklar();
    test_kanal_gonder_dolu_bloklar();
    test_kanal_null();
    test_rho_sahip_serbest();
    test_bolge_sahibi();
    test_birlestirme_sahibi();
    test_bitmis_gorev_sahipsiz();
    test_tek_sahip();
    printf("=== %d/%d test gecti ===\n", basarili, toplam_test);
    return basarisiz == 0 ? 0 : 1;
}
