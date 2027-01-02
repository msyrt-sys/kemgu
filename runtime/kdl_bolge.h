/*
 * KEMGU Bölge (Region) Arena Allokatörü — Runtime Arabirimi (kdl_bolge.h)
 * =======================================================================
 *
 * V2 F4 FAZ 0 (D-099). Bölge tabanlı bellek modelinin (KEMGU_Bellek_Modeli.md,
 * Katman 1) runtime tabanı: bir BÖLGE = bir ARENA (malloc'lu blok-listesi +
 * bump pointer). Tahsisler O(1) bump; bölge kapanışında TÜM bloklar tek seferde
 * serbest (O(blok)). GC yok — deterministik serbest.
 *
 * Bu faz SADECE runtime'dır: codegen/checker/IR DEĞİŞMEZ; bu fonksiyonları
 * henüz kimse çağırmaz (F4.1'de lambda env + dizi/metin tahsisi buraya bağlanır;
 * F4.2'de region-passing ABI — bölge `ptr` parametresi olarak geçer).
 *
 *   KdlBolge *b = kdl_bolge_olustur();     // bölge aç
 *   void *p = kdl_bolge_ayir(b, n);        // n bayt (16-hizalı bump)
 *   kdl_bolge_serbest(b);                  // tüm blokları + handle'ı free
 *
 * Handle OPAK (`ptr`): F4.2 region-passing'de gizli bölge parametresi olarak
 * `ptr` taşınır — alan düzeni codegen'e sızmaz.
 *
 * NOT (bare-metal): host'ta malloc/free üstüne kuruludur. KEMGU_BARE_METAL
 * altında ileride kdl page-allocator'a bağlanacak (kdl_bolge.c TODO) — F4.0
 * host hedefini bloklamaz.
 *
 * İPLİK (thread): F4.0 tek-thread host. Sızıntı-tanığı sayaçları atomik DEĞİL;
 * bölge-sahipliği/concurrency Katman 2 işi (gerekince atomik'e taşınır).
 */
#ifndef KDL_BOLGE_H
#define KDL_BOLGE_H

#if defined(__has_feature)
#  if __has_feature(address_sanitizer)
#    define KDL_ASAN 1
#  endif
#elif defined(__SANITIZE_ADDRESS__)
#  define KDL_ASAN 1
#endif
#include <stdint.h>

/* Opak bölge handle'ı (tanım kdl_bolge.c'de). F4.2'de `ptr` param. */
typedef struct KdlBolge KdlBolge;

/* Yeni bölge aç: handle + ilk blok (64 KB) malloc'lanır. Bellek yoksa NULL. */
KdlBolge *kdl_bolge_olustur(void);

/* Bölgeden n bayt ayır (16-bayt hizalı bump-tahsis). Aktif blokta yer yoksa
 * yeni blok malloc'lanır (boyut = max(64KB, n) → oversized'a adanmış blok).
 * Hizalı işaretçi döner. Bölge serbest edilene kadar geçerli — TEK TEK serbest
 * EDİLMEZ (bölge kapanışında topluca).
 * [D-1071] Bellek bitince (ya da bölge hiç açılamadıysa) PANİK: NULL dönüşü dilde
 * görünmüyordu, dizi ve metin sessizce boş kalıyordu. */
void *kdl_bolge_ayir(KdlBolge *b, uint64_t n);

/* Aynısı, ama ayıramazsa NULL: sonucu denetleyen çağıran için. */
void *kdl_bolge_ayir_dene(KdlBolge *b, uint64_t n);

/* Bölgenin TÜM bloklarını + handle'ı free et (O(blok)). NULL güvenli. */
void kdl_bolge_serbest(KdlBolge *b);

/* === Sızıntı-tanığı (T2/T3 runtime kontrolü — Windows'ta LSan yok) ===
 *
 * [D-665] HOSTED DERLEMEDE ATOMİK. Öncesinde düz `uint64_t ++` idi ve
 * görevler (gerçek OS thread'leri) bölgelerini EŞ ZAMANLI oluşturup serbest
 * bırakırken artırmalar KAYBOLUYORDU. Dış inceleme izole testle ölçtü:
 * 8 thread × 25.000 → oluştur 149.717–188.010, serbest 97.643–141.362
 * (beklenen 200.000/200.000). Her thread yalnız KENDİ bölgesini kullanıyordu;
 * yarış bölgelerde değil bu ORTAK sayaçlardaydı.
 * ⚠ Sonuç: sızıntıyı ölçen GÖZLEM MEKANİZMASI yanlış sonuç veriyordu
 * (`kdl_bolge_bakiye` gerçek sızıntı yokken sıfır-dışı dönebilir).
 *
 * ⚠⚠ YALNIZ HOSTED (`__STDC_HOSTED__`), BARE-METAL'DE DEĞİL — bilinçli:
 * bu dosya aarch64/x86 freestanding çekirdeklere de derleniyor. aarch64'te
 * MMU KAPALIYKEN bellek Device sayılır ve özel yükleme/saklama
 * (LDXR/STXR) orada mimariye göre TANIMSIZDIR (D-490'ın konusu). Bare-metal
 * tek çekirdeklidir; yarış orada OLUŞMAZ. Davranış oraya hiç dokunmadan
 * birebir korunur. `_Atomic` üzerinde `++` C11'de atomik RMW'dir. */
#if __STDC_HOSTED__ && !defined(__STDC_NO_ATOMICS__)
#  include <stdatomic.h>
#  define KDL_SAYAC_T _Atomic uint64_t
#else
#  define KDL_SAYAC_T uint64_t
#endif
/* [D-1009] Aç/kapa sayaçları HOSTED'da İŞ PARÇACIĞI BAŞINA tutulur, okunurken toplanır: ortak atomik artırma her işlev/döngü
 * bölgesinde iki RMW ödüyordu (self derleyicide 12 milyon bölge; işlemci döngüsünün ~%20'si). Okuma, sayılan iş
 * parçacıkları bittikten (join) sonra kesindir — önceden de öyleydi. Bare-metal: düz değişken. */
#if __STDC_HOSTED__ && !defined(__STDC_NO_ATOMICS__) && !defined(__STDC_NO_THREADS__) && !defined(KEMGU_BARE_METAL)
#  define KDL_SAYAC_IP 1
uint64_t kdl_bolge_olustur_toplam(void);
uint64_t kdl_bolge_serbest_toplam(void);
void kdl_bolge_ip_bitti(void);   /* iş parçacığı biterken: sayaç bloğu (ve genel bölgesi) sonraki iş parçacığına kalır */
/* İş parçacığının GENEL bölgesi (hiç serbest bırakılmaz). Tek ortak bölge kilitsizdi: iki görev aynı anda `metin_kes`
 * çağırınca aynı baytları alıyordu (C90-003, sessiz yanlış metin). */
KdlBolge *kdl_ip_genel_bolge(void);
#  define kdl_bolge_olustur_sayisi kdl_bolge_olustur_toplam()
#  define kdl_bolge_serbest_sayisi kdl_bolge_serbest_toplam()
#else
extern KDL_SAYAC_T kdl_bolge_olustur_sayisi;   /* kdl_bolge_olustur çağrı sayısı */
extern KDL_SAYAC_T kdl_bolge_serbest_sayisi;   /* kdl_bolge_serbest çağrı sayısı */
#endif

/* oluştur − serbest. 0 = tüm bölgeler serbest (sızıntı yok). Test/teşhis. */
int kdl_bolge_bakiye(void);

/* Bölgedeki blok adedi (teşhis/test — büyüme doğrulaması). NULL → 0. */
int kdl_bolge_blok_sayisi(const KdlBolge *b);

/* [D-828] E4k-A1a tahliye çekirdeği (kdl_bolge.c): R'deki nesneleri R''ye kopyalar
 * (Cheney yönlendirme; paylaşım/döngü korunur; R dışı asla taşınmaz). */
typedef struct KdlTahliye KdlTahliye;
/* [D-829] tip başına üretilen yürüyücü: (bağlam, değerin adresi) */
typedef void (*KdlTahliyeYuruyucu)(KdlTahliye *t, void *yer);
int kdl_bolge_icerir(const KdlBolge *b, const void *p);
KdlTahliye *kdl_tahliye_basla(KdlBolge *kaynak, KdlBolge *hedef);
void *kdl_tahliye_tasi(KdlTahliye *t, void *p, uint64_t n, int *yeni_mi);
int kdl_tahliye_icerir(KdlTahliye *t, const void *p);   /* p kaynak bölgede mi (blok sayısında O(log)) */
int kdl_tahliye_ziyaret(KdlTahliye *t, const void *p);
void kdl_tahliye_ziyaret_ayir(KdlTahliye *t, uint64_t n);
uint64_t kdl_tahliye_tasinan(const KdlTahliye *t);
void kdl_tahliye_bitir(KdlTahliye *t);
/* [D-829] E4k-A1b: bağlam erişimcileri + iş listesi (kdl_bolge.c); dizi/metin yürüyücüleri ve
 * iş listesini boşaltan kdl_tahliye_isle yalnız host runtime'ında (kdl_runtime.c — KdlDizi orada). */
KdlBolge *kdl_tahliye_kaynak(const KdlTahliye *t);
KdlBolge *kdl_tahliye_hedef(const KdlTahliye *t);
int kdl_tahliye_is_ekle(KdlTahliye *t, KdlTahliyeYuruyucu f, void *nesne);
int kdl_tahliye_is_al(KdlTahliye *t, KdlTahliyeYuruyucu *f, void **nesne);
/* [D-1638] döngü bölgesi açılırken ulaşılan dizi başlıkları (kdl_bolge.c); al/yuru kdl_runtime.c'de */
typedef struct { void *dizi; KdlTahliyeYuruyucu f; } KdlGoruntuOge;
typedef struct { uint64_t say; KdlGoruntuOge *oge; } KdlGoruntu;
KdlTahliye *kdl_tahliye_goruntu_basla(void);
int kdl_tahliye_goruntu_ekle(KdlTahliye *t, void *dizi, KdlTahliyeYuruyucu f);
KdlGoruntu *kdl_tahliye_goruntu_topla(KdlTahliye *t, KdlBolge *b);
void *kdl_tahliye_goruntu_al(KdlTahliye *t, KdlBolge *b);
void kdl_tahliye_goruntu_yuru(KdlTahliye *t, const void *g);
/* [D-834] E4k-A2b döngü bölgesi (kdl_bolge.c C bölge dalı) */
extern KDL_SAYAC_T kdl_tahliye_sayisi;   /* teşhis/test: başlatılan tahliye sayısı */
extern KDL_SAYAC_T kdl_bolge_canli_bayt;   /* [D-834] canlı blok kapasitesi toplamı */
extern KDL_SAYAC_T kdl_bolge_tepe_bayt;    /* [D-834] onun tepesi */
uint64_t kdl_bolge_kullanim(const KdlBolge *b);
uint64_t kdl_bolge_bayt(const KdlBolge *b);
void kdl_bolge_ekle(KdlBolge *ust, KdlBolge *alt);
/* host (kdl_runtime.c) */
/* [D-834] eşik: ilk = KEMGU_TAHLIYE_ESIK ortam değişkeni (bayt) ya da 512 KB; sonra
 * max(ilk, 2 × hayatta kalan) — duraklama sıklığı ve bellek payı birlikte sınırlı (§9.1). */
uint64_t kdl_tahliye_esik_ilk(void);
uint64_t kdl_tahliye_esik_sonra(const KdlBolge *yeni);
/* [D-840] A3c ham yazımda yükseltme (host) */
void kdl_tahliye_dongu_gir(KdlBolge *R, void *cerceve);
void kdl_tahliye_dongu_cik(void);
KdlBolge *kdl_tahliye_aktif_al(void);
void *kdl_tahliye_ust_al(void);
KdlTahliye *kdl_tahliye_yukselt_basla(void *hedef, void *sp);
void kdl_tahliye_yukselt_bitir(KdlTahliye *t);
extern KDL_SAYAC_T kdl_tahliye_yukseltme_sayisi;
void kdl_tahliye_metin(KdlTahliye *t, void *yer);
void kdl_tahliye_dizi(KdlTahliye *t, void *yer, KdlTahliyeYuruyucu f);
void kdl_tahliye_isle(KdlTahliye *t);
void *kdl_tahliye_dizi_eleman(void *d, int32_t i);   /* [D-841] */
/* [D-770] b'den ayirma hakki bu is parcaciginin mi? (dizi buyumesi icin) */
int kdl_bolge_bu_is_parcacigi(const KdlBolge *b);
/* [D-1785] Görevin bölgesi: gövdeden önce görev sahiplenir, bitince bırakır, birleştiren sahiplenir. */
void kdl_bolge_sahiplen(KdlBolge *b);
void kdl_bolge_sahipsiz(KdlBolge *b);
/* Blokları başka bölgeye eklenmişse (kdl_bolge_ekle) o bölge, değilse kendisi. */
KdlBolge *kdl_bolge_asil(KdlBolge *b);
/* [D-777] p aktif blogun en son tahsisiyse yerinde yeni_n bayta uzat (1) yoksa 0. */
int kdl_bolge_uzat(KdlBolge *b, void *p, uint64_t eski_n, uint64_t yeni_n);

#endif /* KDL_BOLGE_H */
