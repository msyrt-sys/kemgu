/*
 * KEMGU Dinamik Dizi (heap) — PAYLAŞIMLI implementasyon (kdl_dizi.inc)
 * ===================================================================
 *
 * TEK KAYNAK: host (kdl_runtime.c) ve bare-metal (kdl_bare_heap.c) bu dosyayı
 * `#include` eder → her TU kendi kopyasını derler, ASLA birlikte linklenmez
 * (duplicate-symbol yok). Böylece sınır-kontrollü dizi mantığı iki yerde
 * KOPYALANMAZ (D-069 güvenlik invaryantı tek yerden).
 *
 * Bu .inc'i include eden TU ŞUNLARI sağlamalı (include'tan ÖNCE):
 *   - <stdint.h>, <stddef.h>  (int32/64_t, size_t)
 *   - "kdl_bolge.h"           (KdlBolge, kdl_bolge_ayir)
 *   - memcpy                  (host: <string.h>; bare-metal: kdl_bare_heap.c)
 *   - KdlBolge *kdl_global_bolge_al(void);
 *   - __attribute__((noreturn)) void kdl_panik(const char *);  (panik seam)
 *
 * KdlDizi temsili: { ptr veri, i32 boyut, i32 kapasite, i32 eleman_byte }.
 * Bölge-sahipli (kdl_bolge_ayir) — realloc YOK, büyümede yeni bölge tamponu +
 * canlı kopya (eski tampon bölgede sızar; bölge kapanışında topluca serbest).
 */
#include <stddef.h>
#if __STDC_HOSTED__
#include <string.h>
#endif

typedef struct {
    void *veri;
    int32_t boyut;
    int32_t kapasite;
    int32_t eleman_byte;
    /* [D-770] E4k-A: dizinin OLUSTURULDUGU bolge. Buyume tamponu buradan
     * ayrilir (cagri yerinin rho'sundan DEGIL): tampon omru = baslik omru.
     * Onceden yerel bolgedeki bir dizinin tamponlari cagiranin bolgesine
     * (zincir boyunca main'in = kuresel bolgeye) siziyordu. */
    KdlBolge *bolge;
} KdlDizi;

/* [G211] Derleyici konakta öğe erişimini satır içi yazar (`selfhost/codegen.kem` `ici_yardimcilar`): sınır denetimi bu
 * yerleşimden okunur. Sayılar değişirse iki yer birlikte değişmeli. */
_Static_assert(offsetof(KdlDizi, veri) == 0, "KdlDizi veri: codegen.kem ici_yardimcilar");
_Static_assert(offsetof(KdlDizi, boyut) == 8, "KdlDizi boyut: codegen.kem ici_yardimcilar");
_Static_assert(offsetof(KdlDizi, kapasite) == 12, "KdlDizi kapasite: codegen.kem ici_yardimcilar");
_Static_assert(offsetof(KdlDizi, eleman_byte) == 16, "KdlDizi eleman_byte: codegen.kem ici_yardimcilar");

/* [D-838] E4k-A3a (tasarım §10.2-6): ELLE kurulmuş başlık (`bolge = 0`, ör. fiziksel sayfadaki ağ tabloları)
 * izlenmeyen bellekte durur. Tahliye etkinken büyümesi çağıranın bölgesinden (= döngü bölgesi R) yapılırsa
 * başlık R'ye GİZLİ bir işaretçi tutar (tahliye onu göremez → R serbestinden sonra UAF). Etkinken bu tür
 * başlık küresel bölgeden büyür (küresel taşınmaz → güvenli; sızar ama UAF yok). Bayrak yalnız host'ta
 * (KDL_TAHLIYE_ETKIN_VAR); bare-metal C heap davranışı değişmez. */
#ifdef KDL_TAHLIYE_ETKIN_VAR
static KdlBolge *kdl_dizi_buyume_bolgesi(KdlBolge *rho, const KdlDizi *d) {
    KdlBolge *b = kdl_bolge_asil(d->bolge);
    if (kdl_bolge_bu_is_parcacigi(b)) return b;
    if (!d->bolge && kdl_tahliye_etkin) return kdl_global_bolge_al();
    return rho ? rho : kdl_global_bolge_al();
}
#else
static KdlBolge *kdl_dizi_buyume_bolgesi(KdlBolge *rho, const KdlDizi *d) {
    KdlBolge *b = kdl_bolge_asil(d->bolge);
    return kdl_bolge_bu_is_parcacigi(b) ? b : (rho ? rho : kdl_global_bolge_al());
}
#endif

/* V2-F4.2a: büyüme çağıranın bölgesinden (ρ). ρ NULL ise global bölge. */
/* [D-579] IKI KORUMA. Ikisi de OLCULDU: korumasiz halde `boyut == kapasite
 * == 2^30` iken `kdl_dizi_ekle_tam` ANINDA SEGV veriyordu (dogrudan runtime
 * probe'u, ~1 GB veri GEREKMEDEN).
 *   1. TASMA: cagri yerleri `yk = kapasite * 2` yaziyor ve bu int32'de
 *      2^30'da TASIYOR -> negatif -> `(uint64_t)negatif` ~1.8e19 olur.
 *      Buyume DAIMA artmalidir; artmiyorsa tasma olmustur.
 *   2. TAHSIS BASARISIZLIGI: eski kod `d->veri = NULL` yazip kapasiteyi YINE
 *      DE guncelliyordu; cagiran hemen `d->veri[boyut++]` ile NULL'a yaziyor
 *      ve ustelik ESKI VERI kayboluyordu.
 * ⚠ SESSIZ DUSUS (dokunmadan don) DOGRU DEGIL: cagiran buyutmeden HEMEN
 *   SONRA yaziyor; eski tamponun SONUNA yazardi = HEAP TASMASI. Tek tutarli
 *   cevap TEMIZ PANIK — dizi sinir ihlali (D-069), sifira bolme (D-502),
 *   kaydirma (D-514) ve vektor lane (D-546) ile AYNI politika.
 * ⚠ Kardes islev `kdl_dizi_kapasite_ayarla` tahsis basarisizligini ZATEN
 *   denetliyor; orada sessiz donus DOGRUdur cunku cagiran yazmaz. */
static void kdl_dizi_buyut(KdlBolge *rho, KdlDizi *d, int32_t yeni_kap, size_t eb) {
    if (yeni_kap <= d->kapasite)
        kdl_panik("dizi kapasitesi tasti (buyume int32 sinirini asti)");

    KdlBolge *hb = kdl_dizi_buyume_bolgesi(rho, d);   /* [D-770] [D-838] */
    /* [D-777] Tampon bolgenin en son tahsisiyse yerinde uzat (kopya yok, eski tampon
     * cop olarak KALMAZ). kem_heap.kem kem_dizi_buyut ile ayni kural. */
    if (d->veri && d->kapasite > 0 &&
        kdl_bolge_uzat(hb, d->veri, (uint64_t)d->kapasite * (uint64_t)eb,
                       (uint64_t)yeni_kap * (uint64_t)eb)) {
        d->kapasite = yeni_kap;
        return;
    }
    void *yeni = kdl_bolge_ayir_dene(hb, (uint64_t)yeni_kap * (uint64_t)eb);
    if (!yeni)
        kdl_panik("dizi buyutulemedi (tahsis basarisiz)");
    if (d->veri && d->boyut > 0)
        memcpy(yeni, d->veri, (size_t)d->boyut * eb);
    d->veri = yeni;
    d->kapasite = yeni_kap;
}

KdlDizi *kdl_dizi_olustur(KdlBolge *rho, int32_t eleman_byte) {
    KdlDizi *d = (KdlDizi *)kdl_bolge_ayir(rho ? rho : kdl_global_bolge_al(),
                                          sizeof(KdlDizi));
    if (!d) kdl_panik("bellek bitti");   /* [D-1580] derleyici sonucu `nonnull dereferenceable(32)` bildirir */
    d->veri = NULL;
    d->boyut = 0;
    d->kapasite = 0;
    d->eleman_byte = eleman_byte;
    d->bolge = rho ? rho : kdl_global_bolge_al();   /* [D-770] */
    return d;
}

/* [D-778] DAR ELEMAN: `_tam` ailesi `eleman_byte`a duyarli. tam8/dtam8 dizisi 1, tam16/dtam16
 * 2 baytlik yuvada tutulur (onceden her eleman 4 bayt = bayt tamponlari 4x). Deger ABI'si
 * degismez (i32 tasiyici): derleyici okumada `trunc` yaptigi icin ust bitler onemsizdir.
 * Bilinmeyen/4 genislik eski 32 bit yolu. Ayni kural kem_heap.kem'de (cekirdek). */
static int32_t kdl_dizi_skaler_eb(const KdlDizi *d) {
    return (d->eleman_byte == 1 || d->eleman_byte == 2) ? d->eleman_byte : 4;
}
void kdl_dizi_ekle_tam(KdlBolge *rho, KdlDizi *d, int32_t deger) {
    if (!d) return;
    int32_t eb = kdl_dizi_skaler_eb(d);
    if (d->boyut == d->kapasite) {
        int32_t yk = d->kapasite ? d->kapasite * 2 : 4;
        kdl_dizi_buyut(rho, d, yk, (size_t)eb);
    }
    if (eb == 1) ((uint8_t *)d->veri)[d->boyut++] = (uint8_t)deger;
    else if (eb == 2) ((uint16_t *)d->veri)[d->boyut++] = (uint16_t)deger;
    else ((int32_t *)d->veri)[d->boyut++] = deger;
}

void kdl_dizi_ekle_tam64(KdlBolge *rho, KdlDizi *d, int64_t deger) {
    if (!d) return;
    if (d->boyut == d->kapasite) {
        int32_t yk = d->kapasite ? d->kapasite * 2 : 4;
        kdl_dizi_buyut(rho, d, yk, sizeof(int64_t));
    }
    ((int64_t *)d->veri)[d->boyut++] = deger;
}

void kdl_dizi_ekle_ptr(KdlBolge *rho, KdlDizi *d, void *deger) {
    if (!d) return;
    if (d->boyut == d->kapasite) {
        int32_t yk = d->kapasite ? d->kapasite * 2 : 4;
        kdl_dizi_buyut(rho, d, yk, sizeof(void *));
    }
    ((void **)d->veri)[d->boyut++] = deger;
}

/* ===================================================================
 * Dizi sınır-güvenliği (D-069): OOB erişim → temiz PANIC, asla segfault.
 * kdl_panik seam: host = stderr+abort; bare-metal = UART+halt.
 * Mesaj FREESTANDING biçimlenir (snprintf YOK) → host+bare-metal ortak,
 * "(i, boyut)" detayı korunur.
 * =================================================================== */
static char *kdl_dizi_oob_int(char *p, int32_t v) {
    if (v < 0) *p++ = '-';
    /* -INT32_MIN taşmasını 64-bit ile güvenli al */
    uint32_t u = (v < 0) ? (uint32_t)(-(int64_t)v) : (uint32_t)v;
    char tmp[12];
    int n = 0;
    do { tmp[n++] = (char)('0' + (u % 10u)); u /= 10u; } while (u);
    while (n > 0) *p++ = tmp[--n];
    return p;
}

static __attribute__((noreturn)) void kdl_dizi_oob(int32_t i, int32_t boyut) {
    char buf[64];
    char *p = buf;
    const char *pre = "dizi s\xc4\xb1n\xc4\xb1r ihlali (i=";   /* "dizi sınır ihlali (i=" */
    while (*pre) *p++ = *pre++;
    p = kdl_dizi_oob_int(p, i);
    const char *mid = ", boyut=";
    while (*mid) *p++ = *mid++;
    p = kdl_dizi_oob_int(p, boyut);
    *p++ = ')';
    *p = 0;
    kdl_panik(buf);
}

int32_t kdl_dizi_al_tam(KdlDizi *d, int32_t i) {
    if (!d) return 0;
    if (i < 0 || i >= d->boyut) kdl_dizi_oob(i, d->boyut);
    int32_t eb = kdl_dizi_skaler_eb(d);   /* [D-778] */
    if (eb == 1) return (int32_t)((uint8_t *)d->veri)[i];
    if (eb == 2) return (int32_t)((uint16_t *)d->veri)[i];
    return ((int32_t *)d->veri)[i];
}

int64_t kdl_dizi_al_tam64(KdlDizi *d, int32_t i) {
    if (!d) return 0;
    if (i < 0 || i >= d->boyut) kdl_dizi_oob(i, d->boyut);
    return ((int64_t *)d->veri)[i];
}

void *kdl_dizi_al_ptr(KdlDizi *d, int32_t i) {
    if (!d) return NULL;
    if (i < 0 || i >= d->boyut) kdl_dizi_oob(i, d->boyut);
    return ((void **)d->veri)[i];
}

void kdl_dizi_yaz_tam(KdlDizi *d, int32_t i, int32_t deger) {
    if (!d) return;
    if (i < 0 || i >= d->boyut) kdl_dizi_oob(i, d->boyut);
    int32_t eb = kdl_dizi_skaler_eb(d);   /* [D-778] */
    if (eb == 1) ((uint8_t *)d->veri)[i] = (uint8_t)deger;
    else if (eb == 2) ((uint16_t *)d->veri)[i] = (uint16_t)deger;
    else ((int32_t *)d->veri)[i] = deger;
}

void kdl_dizi_yaz_tam64(KdlDizi *d, int32_t i, int64_t deger) {
    if (!d) return;
    if (i < 0 || i >= d->boyut) kdl_dizi_oob(i, d->boyut);
    ((int64_t *)d->veri)[i] = deger;
}

void kdl_dizi_yaz_ptr(KdlDizi *d, int32_t i, void *deger) {
    if (!d) return;
    if (i < 0 || i >= d->boyut) kdl_dizi_oob(i, d->boyut);
    ((void **)d->veri)[i] = deger;
}

/* === D-087: by-value YAPI (struct) elemanlı dizi === */
void kdl_dizi_ekle_yapi(KdlBolge *rho, KdlDizi *d, const void *kaynak) {
    if (!d || !kaynak) return;
    int32_t eb = d->eleman_byte > 0 ? d->eleman_byte : 1;
    if (d->boyut == d->kapasite) {
        int32_t yk = d->kapasite ? d->kapasite * 2 : 4;
        kdl_dizi_buyut(rho, d, yk, (size_t)eb);
    }
    memcpy((char *)d->veri + (size_t)d->boyut * (size_t)eb, kaynak, (size_t)eb);
    d->boyut++;
}

void kdl_dizi_al_yapi(KdlDizi *d, int32_t i, void *dst) {
    if (!d || !dst) return;
    if (i < 0 || i >= d->boyut) kdl_dizi_oob(i, d->boyut);
    int32_t eb = d->eleman_byte > 0 ? d->eleman_byte : 1;
    memcpy(dst, (const char *)d->veri + (size_t)i * (size_t)eb, (size_t)eb);
}

void kdl_dizi_yaz_yapi(KdlDizi *d, int32_t i, const void *kaynak) {
    if (!d || !kaynak) return;
    if (i < 0 || i >= d->boyut) kdl_dizi_oob(i, d->boyut);
    int32_t eb = d->eleman_byte > 0 ? d->eleman_byte : 1;
    memcpy((char *)d->veri + (size_t)i * (size_t)eb, kaynak, (size_t)eb);
}

int32_t kdl_dizi_boyut(KdlDizi *d) {
    return d ? d->boyut : 0;
}

int32_t kdl_dizi_kapasite(KdlDizi *d) {
    return d ? d->kapasite : 0;
}

void kdl_dizi_kapasite_ayarla(KdlBolge *rho, KdlDizi *d, int32_t yeni_kapasite) {
    if (!d || yeni_kapasite <= d->kapasite) return;
    int32_t eb = d->eleman_byte > 0 ? d->eleman_byte : 4;
    KdlBolge *hb = kdl_dizi_buyume_bolgesi(rho, d);   /* [D-770] [D-838] */
    void *yeni = kdl_bolge_ayir_dene(hb, (uint64_t)yeni_kapasite * (uint64_t)eb);
    if (!yeni) return;
    if (d->veri && d->boyut > 0)
        memcpy(yeni, d->veri, (size_t)d->boyut * (size_t)eb);
    d->veri = yeni;
    d->kapasite = yeni_kapasite;
}

/* V2-F4.1: NÖTR (no-op) — d->veri bölge-sahipli (free() YANLIŞ). Bölge
 * kapanışında topluca serbest. Codegen zaten emit etmiyor; imza geriye-uyum. */
void kdl_dizi_serbest(KdlDizi *d) {
    (void)d;
}

/* [H0] metin <-> bayt dizisi (yerleşikler `metin_baytlari`, `metin_baytlardan`).
 * `metin` uzunluk taşımaz (NUL sonlu): `metin_bayt(s, i)` her çağrıda [0, i] aralığında NUL arar, yani
 * bir metni bayt bayt gezmek O(n^2)'dir. Bu çift, metni TEK geçişte `Dizi<tam8>`e çevirir (O(1) bayt
 * erişimi) ve bayt dizisinin bir aralığından yeni metin keser. Tahsis küresel bölgeye (metin_kes gibi);
 * [D-986] `--tahliye`de `_r` varyantları çağıranın bölgesine (D-833 kuralı; ρ NULL ise küresel). */
KdlDizi *kdl_metin_baytlari_r(KdlBolge *rho, const char *s) {
    KdlBolge *b = rho ? rho : kdl_global_bolge_al();
    KdlDizi *d = kdl_dizi_olustur(b, 1);
    if (!d || !s) return d;
    int32_t n = 0;
#if __STDC_HOSTED__
    {   /* [D-1616] strlen sozcuk/vektor adimlidir; bayt dongusu 8 KiB metinde kopyanin 15 kati suruyordu */
        size_t u = strlen(s);
        n = u < (size_t)(INT32_MAX - 1) ? (int32_t)u : INT32_MAX - 1;
    }
#else
    while (s[n] != '\0' && n < INT32_MAX - 1) n++;
#endif
    if (n == 0) return d;
    kdl_dizi_kapasite_ayarla(b, d, n);
    if (d->kapasite < n) kdl_panik("bellek bitti");   /* [D-1071] eskiden sessizce boş dizi */
    memcpy(d->veri, s, (size_t)n);
    d->boyut = n;
    return d;
}
KdlDizi *kdl_metin_baytlari(const char *s) { return kdl_metin_baytlari_r(kdl_global_bolge_al(), s); }
/* Aralık `metin_kes` ile AYNI kırpılır: bas < 0 -> 0, bas > boyut -> boyut; uz < 0 ya da kalandan büyük
 * -> kalan. Dizide 0 baytı varsa metin orada biter (metin NUL sonludur). Eleman genişliği 1 değilse
 * (tip denetimi yalnız Dizi<tam8> kabul eder) boş metin. */
const char *kdl_metin_baytlardan_r(KdlBolge *rho, KdlDizi *d, int32_t bas, int32_t uz) {
    KdlBolge *b = rho ? rho : kdl_global_bolge_al();
    int32_t n = (d && d->eleman_byte == 1) ? d->boyut : 0;
    if (bas < 0) bas = 0;
    if (bas > n) bas = n;
    int32_t kalan = n - bas;
    if (uz < 0 || uz > kalan) uz = kalan;
    char *r = (char *)kdl_bolge_ayir(b, (size_t)uz + 1);
    if (!r) return "";
    if (uz > 0) memcpy(r, (const char *)d->veri + bas, (size_t)uz);
    r[uz] = '\0';
    return r;
}
const char *kdl_metin_baytlardan(KdlDizi *d, int32_t bas, int32_t uz) {
    return kdl_metin_baytlardan_r(kdl_global_bolge_al(), d, bas, uz);
}
