/*
 * KEMGU Bölge (Region) Arena Allokatörü — Uygulama (kdl_bolge.c)
 * =============================================================
 *
 * Bkz. kdl_bolge.h. Bölge = malloc'lu blok tek-yönlü listesi + blok-içi bump
 * pointer. Aktif blok = listenin başı (en yeni). Tahsis aktif bloktan bump'lar;
 * yer kalmazsa yeni blok (boyut = max(varsayılan, istek)) eklenir. Bölge
 * kapanışında bloklar baştan sona free edilir.
 *
 * Hizalama: her tahsis 16-bayt hizalı başlar. Esnek dizi (FAM) ofseti platforma
 * göre hizalı OLMAYABİLİR (örn. 64-bit'te header 24 bayt → veri 8-hizalı), bu
 * yüzden hizalama derleme-zamanı ofsetine değil ÇALIŞMA-ZAMANI ADRESİNE göre
 * yapılır → her platformda/header düzeninde doğru.
 *
 * Bare-metal (TODO): KEMGU_BARE_METAL altında malloc/free yerine kdl
 * page-allocator'a (NOTES_TRACK_B bump _heap_start/_heap_end) bağlanacak.
 * F4.0 host hedefi için stdlib malloc/free yeterli — bare-metal bu dosyayı
 * henüz derlemiyor, dolayısıyla şimdilik koşulsuz stdlib kullanılır.
 */
#include "kdl_bolge.h"

#include <stddef.h>   /* offsetof */
#include <stdint.h>
#ifdef KEMGU_BARE_METAL
/* Bare-metal: libc YOK. <stdlib.h> (malloc/free/size_t) aarch64/x86_64
 * -unknown-none hedefinde bulunmaz. size_t için freestanding <stddef.h>;
 * malloc/free sembollerini bare-metal heap (runtime/kdl_bare_heap.c) sağlar —
 * prototipleri burada bildiririz. SIZE_MAX zaten <stdint.h>'den gelir. */
#include <stddef.h>
void *malloc(size_t);
void  free(void *);
void *memcpy(void *, const void *, size_t);   /* [D-828] bare heap sağlar */
void *memset(void *, int, size_t);
#else
#include <stdlib.h>
#include <string.h>
#endif

#define KDL_BOLGE_HIZA       16u               /* tahsis hizalaması (>= max_align_t) */
#define KDL_BOLGE_BUYUK      4096u             /* bu boydan sonra 64 baytlık hizalama */
#define KDL_BOLGE_VARSAYILAN (64u * 1024u)     /* varsayılan blok = 64 KB */

typedef struct KdlBolgeBlok {
    struct KdlBolgeBlok *sonraki;  /* listede bir önceki (daha eski) blok */
    uint64_t kapasite;             /* veri[] toplam bayt kapasitesi */
    uint64_t kullanilan;           /* veri[] içinde tüketilen bayt (hiza payı dahil) */
    unsigned char veri[];          /* C99 esnek dizi — bump alanı */
} KdlBolgeBlok;

/* [D-770] [D-1785] Bölgenin SAHİBİ: ondan kilitsiz ayırabilen tek iş parçacığı. Dizi büyümesi dizinin kendi bölgesini yalnız
 * sahibiyken kullanır (kdl_bolge_bu_is_parcacigi). Kimlik, iş parçacığının sayaç yuvasıdır: yuvayı aynı anda tek iş parçacığı
 * tutar, biten iş parçacığının yuvası (ve artık kimsenin ayırmadığı bölgeleri) `dolu` üzerinden sıralanarak sonrakine geçer.
 * İş parçacığının adresi kimlik olamaz: yeni görev bitenin adresini alabilir, ama yuvasını alan başka bir görev olabilir.
 * Görevin bölgesini başlatan açar, görev sahiplenir, biterken bırakır, birleştiren alır (kdl_bolge_sahiplen/sahipsiz).
 * Çıplak hedef: tek iş parçacığı, hep sahip. */
#ifdef KDL_SAYAC_IP
#  define KDL_IP_IMI _Atomic(const void *)   /* görev biterken bırakır; o sırada kanaldan dizi alan sorabilir */
#else
#  define KDL_IP_IMI const void *
#endif
struct KdlBolge {
    KdlBolgeBlok *bas;             /* aktif blok = en yeni (liste başı) */
    int32_t blok_sayisi;          /* teşhis/test için blok adedi */
    uint32_t ilk_kap;              /* [D-1066] 0 = 64 KB; döngü bölgesinin YALNIZ ilk bloğu bundan küçük olabilir */
    KDL_IP_IMI sahip_ip;           /* [D-770] sahip (SONDA: kem_os ofsetleri korunur) */
    KdlBolge *devir;               /* blokları bu bölgeye eklendi (kdl_bolge_ekle); içindeki diziler artık orada büyür */
    KdlBolge *kabuk;               /* buna eklenmiş bölgelerin kabukları; dizi başlıkları onları gösterebilir */
    uint64_t eski_kul;             /* [D-1066] etkin OLMAYAN blokların kullanılan baytı: kdl_bolge_kullanim her turda O(1) */
    KdlBolgeBlok *son;             /* liste sonu; bas == NULL iken anlamsız */
};

/* Derleyicinin satır içi `@kdl.tur`u bu üç alanı sabit ofsetle okur. */
_Static_assert(sizeof(void *) != 8 || (offsetof(struct KdlBolge, bas) == 0 && offsetof(struct KdlBolge, eski_kul) == 40
    && offsetof(KdlBolgeBlok, kullanilan) == 16), "kdl.tur ofsetleri");

/* === Sızıntı-tanığı sayaçları === */
#ifdef KDL_SAYAC_IP   /* [D-1009] bkz. .h */
typedef struct KdlSayacBlok {
    _Atomic uint64_t olustur, serbest;   /* tek yazar (sahip iş parçacığı); okuyan toplar */
    _Atomic int dolu;
    KdlBolge *genel;                     /* yalnız sahibi dokunur; `dolu` el değiştirmeyi sıralar */
    KdlBolge *havuz;                     /* boş kabuklar (aynı sahiplik) */
    KdlBolge *dilim, *dilim_sonu;        /* [D-1690] ayrılmış, henüz havuza bağlanmamış kabuklar (aynı sahiplik) */
    struct KdlSayacBlok *sonraki;        /* yayımlandıktan sonra değişmez */
} KdlSayacBlok;
static _Atomic(KdlSayacBlok *) kdl_sayac_bas;
static KdlSayacBlok kdl_sayac_yedek;     /* bellek yoksa: ortak (artırma kaybolabilir, yarış yok) */
static void kdl_ayirici_ayarla(void);
static _Thread_local KdlSayacBlok *kdl_sayac_ip;
static KdlSayacBlok *sayac_kur(void) {   /* iş parçacığının ilk bölgesi */
    kdl_ayirici_ayarla();   /* [D-783] */
    for (KdlSayacBlok *k = atomic_load(&kdl_sayac_bas); k; k = k->sonraki) {
        int bos = 0;
        if (atomic_compare_exchange_strong(&k->dolu, &bos, 1)) return kdl_sayac_ip = k;
    }
    KdlSayacBlok *y = (KdlSayacBlok *)malloc(sizeof(KdlSayacBlok));
    if (!y) return kdl_sayac_ip = &kdl_sayac_yedek;
    atomic_init(&y->olustur, 0); atomic_init(&y->serbest, 0); atomic_init(&y->dolu, 1);
    y->genel = y->havuz = y->dilim = y->dilim_sonu = NULL;
    y->sonraki = atomic_load(&kdl_sayac_bas);
    while (!atomic_compare_exchange_weak(&kdl_sayac_bas, &y->sonraki, y)) { }
    return kdl_sayac_ip = y;
}
/* Sıcak yol küçük kalmalı: bölge açma/kapama çağrı yerine gömülürse LLVM hiç kullanılmayan başlığın malloc/free çiftini
 * tümüyle siler (yaprak işlevler); büyüyünce gömülmüyor ve bölge başına ~160 talimat ödeniyordu (ölçüldü). */
static KdlSayacBlok *(*const volatile sayac_kur_yolu)(void) = sayac_kur;   /* soğuk yol gömülmesin (C11'de noinline yok) */
static KdlSayacBlok *sayac_blok(void) {
    KdlSayacBlok *k = kdl_sayac_ip;
    return k ? k : sayac_kur_yolu();
}
#  define SAYAC_BIR(alan) do { KdlSayacBlok *k_ = sayac_blok(); \
    atomic_store_explicit(&k_->alan, atomic_load_explicit(&k_->alan, memory_order_relaxed) + 1, memory_order_relaxed); } while (0)
static uint64_t sayac_topla(int kapa) {
    uint64_t t = atomic_load(kapa ? &kdl_sayac_yedek.serbest : &kdl_sayac_yedek.olustur);
    for (KdlSayacBlok *k = atomic_load(&kdl_sayac_bas); k; k = k->sonraki)
        t += atomic_load_explicit(kapa ? &k->serbest : &k->olustur, memory_order_relaxed);
    return t;
}
uint64_t kdl_bolge_olustur_toplam(void) { return sayac_topla(0); }
uint64_t kdl_bolge_serbest_toplam(void) { return sayac_topla(1); }
KdlBolge *kdl_ip_genel_bolge(void) {
    KdlSayacBlok *k = sayac_blok();
    if (k == &kdl_sayac_yedek) return kdl_bolge_olustur();   /* blok alınamadı: ortak bölge yarış olurdu */
    if (!k->genel) k->genel = kdl_bolge_olustur();
    return k->genel;
}
void kdl_bolge_ip_bitti(void) {
    KdlSayacBlok *k = kdl_sayac_ip;
    kdl_sayac_ip = NULL;
    if (k && k != &kdl_sayac_yedek) atomic_store(&k->dolu, 0);
}
#  define SAYAC_SERBEST() SAYAC_BIR(serbest)
#else
KDL_SAYAC_T kdl_bolge_olustur_sayisi = 0;   /* [D-665] hosted'da atomik — bkz. .h */
KDL_SAYAC_T kdl_bolge_serbest_sayisi = 0;
#  define SAYAC_OLUSTUR() KDL_SAYAC_ART(kdl_bolge_olustur_sayisi)
#  define SAYAC_SERBEST() KDL_SAYAC_ART(kdl_bolge_serbest_sayisi)
#endif

/* K3 (D-261): KEMGU_KEM_MALLOC (kem_os pure-.kem runtime) tanımlıysa region
 * primitifleri (olustur/ayir/serbest + helpers) SAF-.kem'den gelir (kem_heap.kem
 * → çıplak @kdl_bolge_olustur/ayir/serbest, .kem malloc/free ile). Bu dosya o zaman
 * yalnız sızıntı-sayaçları + bakiye/blok_sayisi diagnostiklerini tutar. Diğer
 * kernel'ler bayrağı SET ETMEZ → C region (bu bloğu derler). */
#ifndef KEMGU_KEM_MALLOC

/* x'i 16'ya yukarı yuvarla. Taşarsa 0'dan küçük (wrap) döner → çağıran kontrol. */
static uint64_t hiza_yukari(uint64_t x) {
    return (x + (KDL_BOLGE_HIZA - 1)) & ~(uint64_t)(KDL_BOLGE_HIZA - 1);
}

/* [D-783] E4q: glibc varsayılanı, yığın tepesindeki 128 KB'ı aşan boş alanı her free()'de
 * çekirdeğe iade eder (systrim -> sbrk). Bölge blokları 64 KB'tir ve bölgeler sık açılıp kapanır
 * (rho_yerel/rho_tur): her kapanış bloğu iade eder, her açılış yeniden ister -> brk gidiş-gelişi.
 * Ölçüm: self-host derleyicinin çekirdek biriminde zamanın ~%70'i __brk/malloc içindeydi;
 * eşik 64 MB ile 9,05 -> 4,03 sn, zirve RSS değişmedi (167 MB). Yalnız glibc (bare-metal ve
 * Windows'ta bu blok yok). mallopt idempotent ve iş parçacığı güvenlidir; iş parçacığı başına
 * bayrak, paylaşılan bir bayrağın veri yarışından kaçınır. ASan kendi ayırıcısını kullandığı
 * için orada etkisizdir (UAF tespiti etkilenmez). */
#if defined(__GLIBC__) && !defined(KEMGU_BARE_METAL)
#include <malloc.h>
#define KDL_BOLGE_KIRPMA_ESIGI (64 * 1024 * 1024)
static _Thread_local char kdl_ayirici_ayarli;
static void kdl_ayirici_ayarla(void) {
    if (kdl_ayirici_ayarli) return;
    kdl_ayirici_ayarli = 1;
    (void)mallopt(M_TRIM_THRESHOLD, KDL_BOLGE_KIRPMA_ESIGI);
}
#else
static void kdl_ayirici_ayarla(void) { }
#endif

/* kap baytlık veri kapasiteli yeni blok malloc'la. Taşma/bellek hatasında NULL. */
/* [D-834] canlı blok baytı + tepesi (teşhis/test: döngü bölgesinin BELLEĞİ SINIRLI tuttuğunu tepe
 * ölçer — bitişte ölçülen bayt, işlev dönüşünde serbest kalan ρ_yerel büyümesini GÖREMEZ). */
KDL_SAYAC_T kdl_bolge_canli_bayt = 0;
KDL_SAYAC_T kdl_bolge_tepe_bayt = 0;
/* [D-911] Teshis sayaclari: hosted'da RELAXED atomik (yaris-guvenli, D-665 TSan kapisi korunur; okuma
 * birlestirme/join sonrasi oldugu icin sira gerekmez). Duz `++` _Atomic'te SIRALI TUTARLIDIR ve aarch64'te
 * her islev/dongu turunda acq_rel atomik yardimci cagrisi oduyordu (orneklemenin ~%7'si). */
#if __STDC_HOSTED__ && !defined(__STDC_NO_ATOMICS__)
#  define KDL_SAYAC_ART(x) atomic_fetch_add_explicit(&(x), 1, memory_order_relaxed)
#else
#  define KDL_SAYAC_ART(x) ((x)++)
#endif
static void canli_ekle(uint64_t k) {
#if __STDC_HOSTED__ && !defined(__STDC_NO_ATOMICS__)
    uint64_t v = atomic_fetch_add_explicit(&kdl_bolge_canli_bayt, k, memory_order_relaxed) + k;   /* yalnız sayaç */
    uint64_t t = atomic_load_explicit(&kdl_bolge_tepe_bayt, memory_order_relaxed);
    while (v > t && !atomic_compare_exchange_weak_explicit(&kdl_bolge_tepe_bayt, &t, v,
                                                           memory_order_relaxed, memory_order_relaxed)) { }
#else
    kdl_bolge_canli_bayt += k;
    if (kdl_bolge_canli_bayt > kdl_bolge_tepe_bayt) kdl_bolge_tepe_bayt = kdl_bolge_canli_bayt;
#endif
}

/* [D-1693] BÜYÜK BLOK BÜYÜK SAYFADA. Milyon öğelik bir dizinin ilk dolduruluşunda sürenin yarısı 4 KB'lık sayfa hatalarıydı (20 MB → 5100
 * hata). 2 MB'ı aşan blok 2 MB hizalı ayrılır, yalnız bütünüyle içindeki 2 MB'lık parçalar için öneri verilir (kuyruk 4 KB'lık sayfada
 * kalır). Çekirdek öneriyi tutmayabilir: davranış değişmez, yalnız hız. Hizalı ayırma olmazsa eski yol. */
#if defined(__GLIBC__) && defined(__linux__) && !defined(KEMGU_BARE_METAL) && !defined(KDL_ASAN)
#define KDL_BUYUK_SAYFA ((uint64_t)2 * 1024 * 1024)
extern int madvise(void *, size_t, int);
static void *blok_bellek(uint64_t n) {
    if (n < KDL_BUYUK_SAYFA || n > (uint64_t)SIZE_MAX / 2) return malloc((size_t)n);
    void *p = aligned_alloc((size_t)KDL_BUYUK_SAYFA, (size_t)n);   /* C11 adı: -std=c11 altında posix_memalign bildirilmez */
    if (p == NULL) return malloc((size_t)n);
    (void)madvise(p, (size_t)(n & ~(KDL_BUYUK_SAYFA - 1)), 14 /* MADV_HUGEPAGE */);
    return p;
}
#else
static void *blok_bellek(uint64_t n) { return malloc((size_t)n); }
#endif

static KdlBolgeBlok *blok_olustur(uint64_t kap) {
    /* sizeof(header) + kap size_t'te taşmasın (kap çok büyükse). */
    if (kap > (uint64_t)(SIZE_MAX - sizeof(KdlBolgeBlok))) return NULL;
#ifdef KDL_BUYUK_SAYFA
    /* [D-1710] 1 MB'ı aşan blok bütün bir büyük sayfa olur; kalan yer bölgenin sonraki ayırmalarına kalır. */
    if (kap >= KDL_BUYUK_SAYFA / 2 && kap < KDL_BUYUK_SAYFA - sizeof(KdlBolgeBlok)) kap = KDL_BUYUK_SAYFA - sizeof(KdlBolgeBlok);
#endif
    KdlBolgeBlok *blk = (KdlBolgeBlok *)blok_bellek((uint64_t)sizeof(KdlBolgeBlok) + kap);
    if (!blk) return NULL;
    blk->sonraki = NULL;
    blk->kapasite = kap;
    blk->kullanilan = 0;
    canli_ekle(kap);
    return blk;
}

/* Bölge başlıkları iş parçacığına özgü havuzdan gelir. `kdl_bolge_ekle` başlığı saklar; malloc'tan gelen başlık 64 KB'lık
 * blokların arasında kalıp boşluğu böler (ölçüldü: derleyicinin tepesi 114 → 141 MB, canlı bayt aynı). Dilim 128 KB'ı
 * aşar → mmap, blok alanına girmez. ASan'da malloc: bırakılmış başlığa erişim görünür kalsın. */
#if defined(KDL_SAYAC_IP) && !defined(KDL_ASAN)
/* [D-1690] Dilimin tümünü bağlamak 57 sayfaya dokunuyordu (süreç başına ~40 µs): kabuklar bir sayfalık öbeklerle bağlanır. */
static KdlBolge *kabuk_dilimi_ac(KdlSayacBlok *k) {
    enum { N = 4096, OBEK = 64 };   /* N, OBEK'in katı */
    if (k == &kdl_sayac_yedek) return NULL;   /* yedek blok ortaktır: havuzu olamaz */
    if (k->dilim == k->dilim_sonu) {
        KdlBolge *y = (KdlBolge *)malloc(N * sizeof *y);
        if (!y) return NULL;
        k->dilim = y;
        k->dilim_sonu = y + N;
    }
    KdlBolge *t = k->dilim;
    for (int i = 0; i < OBEK; i++) t[i].kabuk = i + 1 < OBEK ? &t[i + 1] : NULL;
    k->dilim = t + OBEK;
    return k->havuz = t;
}
static KdlBolge *(*const volatile kabuk_dilimi_yolu)(KdlSayacBlok *) = kabuk_dilimi_ac;   /* soğuk yol gömülmesin */
static KdlBolge *kabuk_al(KdlSayacBlok *k) {
    KdlBolge *b = k->havuz ? k->havuz : kabuk_dilimi_yolu(k);
    if (b) k->havuz = b->kabuk;
    return b;
}
static void kabuk_ver(KdlBolge *b) {
    KdlSayacBlok *k = sayac_blok();
    if (k == &kdl_sayac_yedek) return;
    b->kabuk = k->havuz;
    k->havuz = b;
}
#else
#ifdef KDL_SAYAC_IP
static KdlBolge *kabuk_al(KdlSayacBlok *k) { (void)k; return (KdlBolge *)malloc(sizeof(KdlBolge)); }
#endif
static void kabuk_ver(KdlBolge *b) { free(b); }
#endif
#ifdef KDL_SAYAC_IP
/* Yedek yuva ortaktır: kimseyi tanıtmaz, onunla açılan bölge sahipsizdir. */
static const void *sahip_kimligi(const KdlSayacBlok *k) { return k == &kdl_sayac_yedek ? NULL : (const void *)k; }
#endif

KdlBolge *kdl_bolge_olustur(void) {
#ifdef KDL_SAYAC_IP
    KdlSayacBlok *k = sayac_blok();
    KdlBolge *b = kabuk_al(k);
#else
    kdl_ayirici_ayarla();   /* [D-783] */
    KdlBolge *b = (KdlBolge *)malloc(sizeof(KdlBolge));
#endif
    if (!b) return NULL;
    /* [D-910] E4e-s (b): TEMBEL blok — ilk kdl_bolge_ayir'da alınır (o yol bas == NULL'u zaten
     * ele alıyor). Tahsis etmeyen işlev/döngü turu artık 64 KB blok malloc/free ödemez. */
    b->bas = NULL;
    b->blok_sayisi = 0;
    b->devir = b->kabuk = NULL;
    b->eski_kul = 0; b->ilk_kap = 0;
#ifdef KDL_SAYAC_IP
    atomic_init(&b->sahip_ip, sahip_kimligi(k));   /* [D-770] */
    atomic_store_explicit(&k->olustur, atomic_load_explicit(&k->olustur, memory_order_relaxed) + 1, memory_order_relaxed);
#else
    b->sahip_ip = NULL;
    SAYAC_OLUSTUR();
#endif
    return b;
}

void *kdl_bolge_ayir_dene(KdlBolge *b, uint64_t n) {
    if (!b) return NULL;
    if (n == 0) n = 1;                       /* 0-bayt → 1 (benzersiz, geçerli ptr) */
    uint64_t hn = hiza_yukari(n);
    if (hn < n) return NULL;                 /* hizalama taşması */

    /* [D-1711] Büyük tampon önbellek satırında başlar: iki satıra bölünen vektör okuması azalır (isi 512: %12). */
    const uint32_t hiza = hn >= KDL_BOLGE_BUYUK ? 64u : KDL_BOLGE_HIZA;

    /* 1) Aktif blokta yer var mı? Başlangıç adresini hizala. */
    KdlBolgeBlok *blok = b->bas;
    if (blok) {
        uintptr_t base = (uintptr_t)blok->veri;
        uintptr_t cur  = base + (uintptr_t)blok->kullanilan;
        uintptr_t ahiz = (cur + (hiza - 1)) & ~(uintptr_t)(hiza - 1);
        uint64_t pad   = (uint64_t)(ahiz - cur);          /* ahiz >= cur */
        uint64_t kalan = blok->kapasite - blok->kullanilan;  /* kullanilan <= kapasite */
        if (pad <= kalan && hn <= kalan - pad) {
            blok->kullanilan += pad + hn;
            return (void *)ahiz;
        }
    }

    /* 2) Yeni blok: hn + en kötü hizalama payı garantili sığsın. */
    uint64_t kap = hn + hiza;
    if (kap < hn) return NULL;                /* taşma */
    uint64_t en_az = b->ilk_kap ? b->ilk_kap : KDL_BOLGE_VARSAYILAN;
    b->ilk_kap = 0;
    if (kap < en_az) kap = en_az;
    KdlBolgeBlok *yeni = blok_olustur(kap);
    if (!yeni) return NULL;
    if (blok) b->eski_kul += blok->kullanilan;
    yeni->sonraki = b->bas;
    if (!b->bas) b->son = yeni;
    b->bas = yeni;
    b->blok_sayisi++;

    uintptr_t base = (uintptr_t)yeni->veri;
    uintptr_t ahiz = (base + (hiza - 1)) & ~(uintptr_t)(hiza - 1);
    uint64_t pad   = (uint64_t)(ahiz - base);             /* < hiza = kap - hn */
    yeni->kullanilan = pad + hn;
    return (void *)ahiz;
}

/* [D-1071] Bu dosya tek başına da bağlanır (birim testleri) → konakta kdl_panik'e bağımlı değildir. */
#if __STDC_HOSTED__ && !defined(KEMGU_BARE_METAL)
#include <stdio.h>
#ifndef KDL_PANIK_BOSALT
#define KDL_PANIK_BOSALT() ((void)0)
#endif
static void bellek_bitti(void) {
    KDL_PANIK_BOSALT();
    fputs("PANIK: bellek bitti\n", stderr);
    fflush(stderr);
    abort();
}
#else
extern void kdl_panik(const char *);
static void bellek_bitti(void) { kdl_panik("bellek bitti"); }
#endif

void *kdl_bolge_ayir(KdlBolge *b, uint64_t n) {
    void *p = kdl_bolge_ayir_dene(b, n);
    if (!p) bellek_bitti();
    return p;
}

void kdl_bolge_serbest(KdlBolge *b) {
    if (!b) return;
    KdlBolgeBlok *blok = b->bas;
    while (blok) {
        KdlBolgeBlok *eski = blok->sonraki;
#if __STDC_HOSTED__ && !defined(__STDC_NO_ATOMICS__)
        atomic_fetch_sub_explicit(&kdl_bolge_canli_bayt, blok->kapasite, memory_order_relaxed);   /* [D-834] */
#else
        kdl_bolge_canli_bayt -= blok->kapasite;
#endif
        free(blok);
        blok = eski;
    }
    while (b) { KdlBolge *k = b->kabuk; kabuk_ver(b); b = k; }
    SAYAC_SERBEST();
}

int kdl_bolge_bu_is_parcacigi(const KdlBolge *b) {   /* [D-770] */
#ifdef KDL_SAYAC_IP
    const KdlSayacBlok *k = kdl_sayac_ip;   /* yuvasız iş parçacığının bölgesi de yoktur */
    return b && k && atomic_load_explicit(&b->sahip_ip, memory_order_relaxed) == (const void *)k;
#else
    return b != NULL;
#endif
}
/* [D-1785] Sahiplik el değiştirir. Sıralama çağırandadır: görevin başlatılması ve birleştirilmesi. */
void kdl_bolge_sahiplen(KdlBolge *b) {
#ifdef KDL_SAYAC_IP
    if (b) atomic_store_explicit(&b->sahip_ip, sahip_kimligi(sayac_blok()), memory_order_relaxed);
#else
    (void)b;
#endif
}
void kdl_bolge_sahipsiz(KdlBolge *b) {
#ifdef KDL_SAYAC_IP
    if (b) atomic_store_explicit(&b->sahip_ip, (const void *)NULL, memory_order_relaxed);
#else
    (void)b;
#endif
}

/* [D-777] Yerinde uzatma: p aktif blogun EN SON tahsisiyse (eski_n bayt, 16-hizali
 * sonu bump ucuna denk) ve ek alan blokta varsa tahsisi yeni_n bayta uzatir, 1 doner.
 * Degilse hicbir sey yapmaz, 0 doner (cagiran yeni tampon + kopya yoluna gider).
 * Dizi buyumesinde eski tamponun bolgede cop olarak kalmasini onler. */
int kdl_bolge_uzat(KdlBolge *b, void *p, uint64_t eski_n, uint64_t yeni_n) {
    if (!b || !p || !b->bas || yeni_n < eski_n) return 0;
    KdlBolgeBlok *blok = b->bas;
    uint64_t e = hiza_yukari(eski_n), y = hiza_yukari(yeni_n);
    if (e < eski_n || y < yeni_n) return 0;                 /* hizalama tasmasi */
    uintptr_t uc = (uintptr_t)blok->veri + (uintptr_t)blok->kullanilan;
    if ((uintptr_t)p + (uintptr_t)e != uc) return 0;        /* en son tahsis degil */
    if (y - e > blok->kapasite - blok->kullanilan) return 0; /* yer yok */
    blok->kullanilan += y - e;
    return 1;
}
/* ========================================================================
 * [D-828] E4k-A1a — TAHLİYE ÇEKİRDEĞİ (belgeler/KEMGU_E4k_Uzun_Omur_Tasarimi.md §9.1, §9.5).
 * Döngü bölgesi R'deki hayatta kalan nesneler yeni bölge R''ye KOPYALANIR (Cheney):
 *   - kdl_bolge_icerir(R, p): p, R'nin bir bloğunun KULLANILAN aralığında mı?
 *   - kdl_tahliye_tasi(t, p, n, &yeni): p R içindeyse ilk çağrıda n baytı R''ye kopyalar ve
 *     kopyayı döner (*yeni=1 → çağıran kopyanın işaretçi alanlarını izler); sonraki çağrılarda
 *     AYNI kopyayı döner (*yeni=0 → paylaşım ve döngüsel grafik korunur). R dışındaki işaretçi
 *     OLDUĞU GİBİ döner (R dışı asla taşınmaz — §9.1; adres bir tamsayıda gizli olabilir).
 *   - kdl_tahliye_ziyaret(t, p): R DIŞI nesne için ilk ziyarette 1, sonra 0 — R dışı döngüsel
 *     grafikte izlemenin sonlanması için (taşınmaz ama içindeki alanlar güncellenir).
 * Tip başına izleyiciler (A1b) bu ilkelleri çağırır; burada tip bilgisi YOK.
 * İşaretçiler nesne BAŞLANGICINI gösterir (izleyici sözleşmesi). */
struct KdlTahliye {
    KdlBolge *kaynak, *hedef;
    void **eski, **yeni;           /* yönlendirme: açık adresleme (eski → yeni) */
    uint64_t kap, say;
    void **ziy;                    /* R dışı ziyaret kümesi (açık adresleme) */
    uint64_t zkap, zsay;
    KdlTahliyeYuruyucu *is_f;      /* [D-829] iş listesi (yığın): (yürüyücü, nesne) çiftleri */
    void **is_n;
    uint64_t is_kap, is_say;
    const KdlBolgeBlok **blk;      /* [D-1066] kaynağın blokları, adrese göre sıralı (kaynağa tahliye boyunca tahsis yok) */
    uint64_t blk_say;
    const KdlBolgeBlok *son_blk;   /* son isabet: komşu nesneler çoğunlukla aynı bloktadır */
    int gor;                       /* [D-1638] kayıt kipi: gezilen her dizi başlığı `gl`ye yazılır, hiçbir şey taşınmaz */
    KdlGoruntuOge *gl;
    uint64_t gkap, gsay;
};

int kdl_bolge_icerir(const KdlBolge *b, const void *p) {
    if (!b || !p) return 0;
    const unsigned char *q = (const unsigned char *)p;
    for (const KdlBolgeBlok *k = b->bas; k; k = k->sonraki) {
        if (q >= k->veri && q < k->veri + k->kullanilan) return 1;
    }
    return 0;
}

static void *tahliye_sifir(uint64_t n) {   /* freestanding'de sıfırlı ayırıcı yok */
    void *p = malloc((size_t)n);
    if (p) memset(p, 0, (size_t)n);
    return p;
}

static uint64_t tahliye_karma(const void *p) {
    uint64_t x = (uint64_t)(uintptr_t)p;
    x ^= x >> 33; x *= 0xff51afd7ed558ccdULL; x ^= x >> 33;
    return x;
}

static int tahliye_buyut(void ***a, void ***b, uint64_t *kap, uint64_t say) {
    if (say * 2 < *kap) return 1;
    uint64_t yk = *kap ? *kap * 2 : 64;
    void **ya = (void **)tahliye_sifir(yk * sizeof(void *));
    void **yb = b ? (void **)tahliye_sifir(yk * sizeof(void *)) : NULL;
    if (!ya || (b && !yb)) { free(ya); free(yb); return 0; }
    for (uint64_t i = 0; i < *kap; i++) {
        if (!(*a)[i]) continue;
        uint64_t j = tahliye_karma((*a)[i]) & (yk - 1);
        while (ya[j]) j = (j + 1) & (yk - 1);
        ya[j] = (*a)[i];
        if (b) yb[j] = (*b)[i];
    }
    free(*a); *a = ya;
    if (b) { free(*b); *b = yb; }
    *kap = yk;
    return 1;
}

/* [D-1066] Kabuk sıralaması (qsort freestanding'de yok). */
static void tahliye_blok_sirala(const KdlBolgeBlok **a, uint64_t n) {
    uint64_t h = 1;
    while (h < n / 3) h = 3 * h + 1;
    for (; h > 0; h /= 3) {
        for (uint64_t i = h; i < n; i++) {
            const KdlBolgeBlok *x = a[i];
            uint64_t j = i;
            while (j >= h && (uintptr_t)a[j - h] > (uintptr_t)x) { a[j] = a[j - h]; j -= h; }
            a[j] = x;
        }
    }
}

/* [D-1066] p kaynak bölgede mi? `kdl_bolge_icerir` blok listesini baştan yürür: nesne × blok işi canlı durumla KARESEL
 * büyüyordu (800 bin metinde 2 sn). Burada ikili arama. */
int kdl_tahliye_icerir(KdlTahliye *t, const void *p) {
    if (!t || !p) return 0;
    if (!t->blk) return kdl_bolge_icerir(t->kaynak, p);
    uintptr_t q = (uintptr_t)p;
    const KdlBolgeBlok *k = t->son_blk;
    if (k && q >= (uintptr_t)k->veri && q < (uintptr_t)k->veri + k->kullanilan) return 1;
    uint64_t a = 0, z = t->blk_say;            /* başlangıcı q'dan büyük ilk blok */
    while (a < z) {
        uint64_t m = a + (z - a) / 2;
        if ((uintptr_t)t->blk[m]->veri <= q) a = m + 1; else z = m;
    }
    if (a == 0) return 0;
    k = t->blk[a - 1];
    if (q >= (uintptr_t)k->veri + k->kullanilan) return 0;
    t->son_blk = k;
    return 1;
}

KDL_SAYAC_T kdl_tahliye_sayisi = 0;   /* [D-834] teşhis/test: başlatılan tahliye sayısı */
KdlTahliye *kdl_tahliye_basla(KdlBolge *kaynak, KdlBolge *hedef) {
    KDL_SAYAC_ART(kdl_tahliye_sayisi);
    KdlTahliye *t = (KdlTahliye *)tahliye_sifir(sizeof(KdlTahliye));
    if (!t) return NULL;
    t->kaynak = kaynak;
    t->hedef = hedef;
    if (kaynak && kaynak->blok_sayisi > 4) {   /* az blokta liste yürümek yeter; tablo kurulamazsa da öyle */
        t->blk = (const KdlBolgeBlok **)malloc((size_t)kaynak->blok_sayisi * sizeof(*t->blk));
        if (t->blk) {
            for (const KdlBolgeBlok *k = kaynak->bas; k; k = k->sonraki) t->blk[t->blk_say++] = k;
            tahliye_blok_sirala(t->blk, t->blk_say);
        }
    }
    return t;
}

void *kdl_tahliye_tasi(KdlTahliye *t, void *p, uint64_t n, int *yeni_mi) {
    if (yeni_mi) *yeni_mi = 0;
    if (!t || !p || !kdl_tahliye_icerir(t, p)) return p;   /* R dışı: dokunma */
    if (t->kap) {
        uint64_t j = tahliye_karma(p) & (t->kap - 1);
        while (t->eski[j]) {
            if (t->eski[j] == p) return t->yeni[j];               /* zaten taşındı */
            j = (j + 1) & (t->kap - 1);
        }
    }
    if (!tahliye_buyut(&t->eski, &t->yeni, &t->kap, t->say)) return NULL;
    void *k = kdl_bolge_ayir(t->hedef, n ? n : 1);
    if (!k) return NULL;
    memcpy(k, p, (size_t)n);
    uint64_t j = tahliye_karma(p) & (t->kap - 1);
    while (t->eski[j]) j = (j + 1) & (t->kap - 1);
    t->eski[j] = p; t->yeni[j] = k; t->say++;
    if (yeni_mi) *yeni_mi = 1;
    return k;
}

/* [D-1957] Beklenen sayı belliyse küme baştan o boyda açılır; ayrılamazsa eskisi gibi büyür. */
void kdl_tahliye_ziyaret_ayir(KdlTahliye *t, uint64_t n) {
    if (!t || t->zkap || n < 64) return;
    uint64_t k = 64;
    while (k <= n * 2) k *= 2;
    t->ziy = (void **)tahliye_sifir(k * sizeof(void *));
    if (t->ziy) t->zkap = k;
}

int kdl_tahliye_ziyaret(KdlTahliye *t, const void *p) {
    if (!t || !p) return 0;
    if (!tahliye_buyut(&t->ziy, NULL, &t->zkap, t->zsay)) return 0;
    uint64_t j = tahliye_karma(p) & (t->zkap - 1);
    while (t->ziy[j]) {
        if (t->ziy[j] == p) return 0;
        j = (j + 1) & (t->zkap - 1);
    }
    t->ziy[j] = (void *)(uintptr_t)p; t->zsay++;
    return 1;
}

uint64_t kdl_tahliye_tasinan(const KdlTahliye *t) { return t ? t->say : 0; }

/* [D-834] E4k-A2b döngü bölgesi yardımcıları (tasarım §9.1-9.2).
 *   - kdl_bolge_kullanim(b): blokların KULLANILAN bayt toplamı (tahliye eşiği bununla ölçülür).
 *   - kdl_bolge_bayt(b): blokların KAPASİTE toplamı (testte "ana bölge sınırlı mı" ölçümü).
 *   - kdl_bolge_ekle(ust, alt): `ver` ile döngüden çıkışta R topluca serbest BIRAKILMAZ — dönen değer
 *     R'yi gösterebilir. Alt'ın blok listesi kopyalamadan ust'un listesine, etkin bloğun ARDINA
 *     eklenir (etkin blok değişmez). Alt'ın kabuğu ust ile birlikte bırakılır: taşınan dizi başlıkları onu
 *     gösterir (kdl_bolge_asil). Sayaç dengesi: serbest_sayisi++. */
uint64_t kdl_bolge_kullanim(const KdlBolge *b) {
    return b && b->bas ? b->eski_kul + b->bas->kullanilan : 0;
}

uint64_t kdl_bolge_bayt(const KdlBolge *b) {
    uint64_t n = 0;
    for (const KdlBolgeBlok *k = b ? b->bas : NULL; k; k = k->sonraki) n += k->kapasite;
    return n;
}

void kdl_bolge_ekle(KdlBolge *ust, KdlBolge *alt) {
    if (!alt || alt == ust) return;
    if (!ust || !alt->bas) { kdl_bolge_serbest(alt); return; }   /* üst yok: dönen değer de yok sayılır; boş bölgeyi gösteren yok */
    /* [D-1064] Son blok saklanır: listeyi her eklemede yürümek n eklemede n² idi (n modüllü derlemede sürenin yarısı).
     * Sıra korunur; alt'ın blokları öne alınınca derleyicinin tepe belleği 4 MB arttı. */
    if (ust->bas) { ust->son->sonraki = alt->bas; ust->eski_kul += alt->eski_kul + alt->bas->kullanilan; }
    else { ust->bas = alt->bas; ust->eski_kul = alt->eski_kul; }
    ust->son = alt->son;
    ust->blok_sayisi += alt->blok_sayisi;
    KdlBolge *son_k = alt;
    for (KdlBolge *k = alt; k; k = k->kabuk) { k->devir = ust; son_k = k; }
    son_k->kabuk = ust->kabuk;
    ust->kabuk = alt;
    SAYAC_SERBEST();
}

KdlBolge *kdl_bolge_asil(KdlBolge *b) {
    while (b && b->devir) b = b->devir;
    return b;
}

KdlBolge *kdl_tahliye_kaynak(const KdlTahliye *t) { return t ? t->kaynak : NULL; }
KdlBolge *kdl_tahliye_hedef(const KdlTahliye *t) { return t ? t->hedef : NULL; }

/* [D-829] E4k-A1b iş listesi: dinamik derinlik (Dizi<Dugum> ağacı, döngüsel grafik) ÖZYİNELEMEYLE
 * değil bu yığınla yürünür (§10.3) — uzun bir bağlı yapı C yığınını taşırmaz. Tip başına üretilen
 * yürüyücü yalnız tip iç içeliği kadar derin özyinelenir. Sıra önemsiz (her nesne bir kez girer:
 * R içi → ilk taşımada, R dışı → ilk ziyarette). Tahsis başarısız → 0 (çağıran panikler). */
int kdl_tahliye_is_ekle(KdlTahliye *t, KdlTahliyeYuruyucu f, void *nesne) {
    if (!t || !f || !nesne) return 1;
    if (t->is_say == t->is_kap) {
        uint64_t yk = t->is_kap ? t->is_kap * 2 : 64;
        KdlTahliyeYuruyucu *yf = (KdlTahliyeYuruyucu *)tahliye_sifir(yk * sizeof(KdlTahliyeYuruyucu));
        void **yn = (void **)tahliye_sifir(yk * sizeof(void *));
        if (!yf || !yn) { free(yf); free(yn); return 0; }
        if (t->is_say) {
            memcpy(yf, t->is_f, (size_t)t->is_say * sizeof(KdlTahliyeYuruyucu));
            memcpy(yn, t->is_n, (size_t)t->is_say * sizeof(void *));
        }
        free(t->is_f); free(t->is_n);
        t->is_f = yf; t->is_n = yn; t->is_kap = yk;
    }
    t->is_f[t->is_say] = f;
    t->is_n[t->is_say] = nesne;
    t->is_say++;
    return 1;
}

int kdl_tahliye_is_al(KdlTahliye *t, KdlTahliyeYuruyucu *f, void **nesne) {
    if (!t || !t->is_say) return 0;
    t->is_say--;
    *f = t->is_f[t->is_say];
    *nesne = t->is_n[t->is_say];
    return 1;
}

/* [D-1638] GÖRÜNTÜ: döngü bölgesi R açılırken köklerden ulaşılan bütün dizi başlıkları (hepsi R'den eski, yani R dışı) bir kez
 * kaydedilir; her tahliyede bunlar da köktür. Çağıranın gördüğü iç dizi sonradan kökten koparılsa da (`y[0] = [];`) içindeki R
 * nesneleri taşınır. R dışı bir başlığa R nesnesi ancak kökten ulaşılarak konur: o an ulaşılamayan, sonra da ulaşılamaz. */
KdlTahliye *kdl_tahliye_goruntu_basla(void) {
    KdlTahliye *t = (KdlTahliye *)tahliye_sifir(sizeof(KdlTahliye));
    if (t) t->gor = 1;
    return t;
}
int kdl_tahliye_goruntu_ekle(KdlTahliye *t, void *dizi, KdlTahliyeYuruyucu f) {
    if (!t || !t->gor) return 1;
    if (t->gsay == t->gkap) {
        uint64_t yk = t->gkap ? t->gkap * 2 : 32;
        KdlGoruntuOge *y = (KdlGoruntuOge *)tahliye_sifir(yk * sizeof *y);
        if (!y) return 0;
        if (t->gsay) memcpy(y, t->gl, (size_t)t->gsay * sizeof *y);
        free(t->gl);
        t->gl = y; t->gkap = yk;
    }
    t->gl[t->gsay].dizi = dizi;
    t->gl[t->gsay].f = f;
    t->gsay++;
    return 1;
}
KdlGoruntu *kdl_tahliye_goruntu_topla(KdlTahliye *t, KdlBolge *b) {
    if (!t) return NULL;
    KdlGoruntu *g = (KdlGoruntu *)kdl_bolge_ayir(b, sizeof *g);
    if (g) {
        g->say = t->gsay;
        g->oge = t->gsay ? (KdlGoruntuOge *)kdl_bolge_ayir(b, t->gsay * sizeof *g->oge) : NULL;
        if (t->gsay && !g->oge) return NULL;
        if (t->gsay) memcpy(g->oge, t->gl, (size_t)t->gsay * sizeof *g->oge);
    }
    kdl_tahliye_bitir(t);
    return g;
}

void kdl_tahliye_bitir(KdlTahliye *t) {
    if (!t) return;
    free(t->gl);
    free(t->eski); free(t->yeni); free(t->ziy); free(t->is_f); free(t->is_n); free((void *)t->blk); free(t);
}

#else
/* KEM_MALLOC (kem_os saf-.kem bolgeleri): cekirdek ayiricisi tek baglamli
 * kabul edilir (kem_heap.kem buyumeyi zaten kendi bolgesinden yapar). */
int kdl_bolge_bu_is_parcacigi(const KdlBolge *b) { return b != 0; }
KdlBolge *kdl_bolge_asil(KdlBolge *b) { return b; }   /* yönlendirme kem_dizi_buyut'ta */
/* [D-777] KEM_MALLOC: yerinde uzatma kem_heap.kem'in kem_dizi_buyut'unda yapilir. */
int kdl_bolge_uzat(KdlBolge *b, void *p, uint64_t eski_n, uint64_t yeni_n) {
    (void)b; (void)p; (void)eski_n; (void)yeni_n; return 0;
}

#endif  /* !KEMGU_KEM_MALLOC — region primitifleri .kem'den (kem_os) */

int kdl_bolge_bakiye(void) {
    return (int)(kdl_bolge_olustur_sayisi - kdl_bolge_serbest_sayisi);
}

int kdl_bolge_blok_sayisi(const KdlBolge *b) {
    return b ? b->blok_sayisi : 0;
}
