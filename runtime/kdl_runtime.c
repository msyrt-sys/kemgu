/*
 * KEMGU Standart Kutuphane Runtime (KDL — KEMGU Dil Kutuphanesi)
 * ================================================================
 *
 * KEMGU programlari icin C-tarafi runtime destek fonksiyonlari.
 * LLVM IR icinde `declare` ile bildirilen built-in isimleri burada
 * implement edilir. clang ile birlikte link edilir:
 *
 *   ./build/kemgu --llvm prog.kem > prog.ll
 *   clang prog.ll runtime/kdl_runtime.c -o prog.exe
 *
 * Tum fonksiyonlar `kdl_` prefiksli — KEMGU adlandirma cakismalari
 * onlenir. KEMGU LLVM backend tarafindan otomatik bagimlilik kurulur.
 *
 * Kapsam:
 *   D.1 IO:        yazdir_*, hata_yazdir, oku_tam
 *   D.3 Metin:     metin_uzunluk
 *   D.4 Sayisal:   mutlak, min, maks (signed tam32)
 *
 * Turkce karakter cikti: UTF-8 olarak yazilir. Windows konsolunda
 * dogru goruntulemek icin chcp 65001 (varsayilan Win11) yeterli.
 */

/* ============================================================================
 * [D-474] POSIX OZELLIK-TEST MAKROSU — HER #include'DAN ONCE GELMELI.
 *
 * `-std=c11` KATI ISO demektir: glibc `__STRICT_ANSI__` gorunce POSIX
 * bildirimlerini GIZLER. Sonuc, Linux'ta DERLEME HATASI:
 *   struct addrinfo   -> "storage size ... isn't known"  (netdb.h gizli)
 *   struct timeval    -> ayni
 *   posix_memalign    -> "implicit declaration"
 *
 * ⚠ WINDOWS'TA GORUNMEZ: MinGW bu gizlemeyi YAPMAZ, o yuzden kusur burada
 * derlenirken hicbir uyari vermiyordu. "Benim makinemde derleniyor" capraz
 * platform kodda YETERSIZ KANITTIR -- bu dosya WSL'de ILK derlendiginde
 * ANINDA patladi.
 *
 * ⚠ KUSUR YENI DEGIL: `posix_memalign` SIMD artimindan beri buradaydi (git
 * ile dogrulandi), yani Linux derlemesi UZUN SUREDIR kirikti ve hicbir olcum
 * bunu gostermiyordu -- cunku Linux'ta HIC DERLENMEMISTI.
 *
 * 200112L = POSIX.1-2001: `posix_memalign`, `getaddrinfo`, `struct addrinfo`
 * ve `SO_RCVTIMEO` icin yeterli. Windows dallarini ETKILEMEZ. */
#if !defined(_WIN32) && !defined(_POSIX_C_SOURCE)
#  define _POSIX_C_SOURCE 200112L
#endif

#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include <limits.h>
#include <errno.h>       /* ERANGE — strtoll tasmasi (her platformda) */
#include <locale.h>      /* [D-457] localeconv() — ondalik ayiracini olcmek icin */
#ifdef _WIN32
#include <fcntl.h>       /* [D-1008] _O_BINARY — standart akis ikili kipte */
#include <io.h>          /* _setmode */
#endif
#include "kdl_bolge.h"   /* V2-F4.1: bölge (region) arena allokatörü (F4.0/D-099) */
#ifdef KDL_ASAN
#include <sanitizer/asan_interface.h>
#endif

/* === V2-F4.1 (D-100): sızan tahsisleri global bölgeye yönlendir ===
 * array (KdlDizi descriptor + büyüme) ve yeni-metin döndüren kdl_metin_*
 * tahsisleri ÇAĞIRANA döner ve hiç free EDİLMEZ (sızar). Bunları global
 * bölgeye al → program ömrü boyunca canlı, çağıran güvenle kullanır. Bölge
 * HİÇ serbest bırakılmaz (status-quo leak — dizi/metin zaten sızıyordu;
 * deterministik toplu serbest = F4.4). Codegen DEĞİŞMEZ → IR/FIXPOINT
 * byte-identik. F4.0 allokatörü kdl_runtime.o içine GÖMÜLÜR (dosya sonundaki
 * `#include "kdl_bolge.c"`) → harness link satırları DEĞİŞMEZ. */
#ifdef KDL_SAYAC_IP
#  define KDL_IP _Thread_local   /* her görevin kendi kopyası */
KdlBolge *kdl_global_bolge_al(void) { return kdl_ip_genel_bolge(); }
#else
#  define KDL_IP
static KdlBolge *kdl_global_bolge = NULL;
KdlBolge *kdl_global_bolge_al(void) {
    if (!kdl_global_bolge) kdl_global_bolge = kdl_bolge_olustur();
    return kdl_global_bolge;
}
#endif
/* [D-1080] `metin_uzunluk` tam32'dir: 2^31 bayta varan metin eksi uzunluk bildiriyor, `metin_kes` boş metin veriyordu.
 * Metni büyüten her işlem sonucun boyunu buradan geçirir. */
__attribute__((noreturn)) void kdl_panik(const char *mesaj);
static size_t kdl_metin_boyu(size_t n) {
    if (n >= (size_t)INT32_MAX) kdl_panik("metin cok uzun (2^31 bayt siniri)");
    return n;
}
/* B2 (genisletilmis): Gercek thread bind — Windows + POSIX (Linux/macOS/ARM64) */
/* [D-466] TCP ISTEMCI soketleri. Thread makrolarindan AYRI tutuluyor: bir
 * platformda thread olup soket olmamasi (ya da tersi) mumkun. Bare-metal'de
 * ikisi de tanimsizdir ve tum soket cagrilari GUVENLI HATA doner -- sessizce
 * "basarili" demezler.
 *
 * ⚠ SIRA ONEMLI: `winsock2.h` `windows.h`ten ONCE gelmeli. Tersi durumda
 * windows.h eski `winsock.h` (v1) cekiyor ve derleyici acikca uyariyor
 * ("Please include winsock2.h before windows.h") -- olculdu. Bu yuzden soket
 * blogu thread blogunun USTUNDE duruyor; yer degistirirse uyari geri gelir. */
#ifdef _WIN32
#include <winsock2.h>
#include <ws2tcpip.h>
#define KDL_SOKET_WIN 1
#define KDL_SOKET_VAR 1
#elif defined(__linux__) || defined(__APPLE__) || defined(__unix__)
#include <sys/socket.h>
#include <netdb.h>
#include <netinet/in.h>
/* [D-474] `struct timeval` (SO_RCVTIMEO icin) BURADAN gelir. `sys/socket.h`in
 * onu getirecegini VARSAYMISTIM -- katı POSIX'te GETIRMEZ ve Linux'ta
 * "storage size of 'tv' isn't known" verir. Varsayim yerine acik include. */
#include <sys/time.h>
/* [D-470] `errno` (EAGAIN/EWOULDBLOCK = okuma zaman asimi) POSIX dalinda
 * kullaniliyor. ⚠ Bu eksiklik Windows'ta GIZLI KALIRDI: o dal `#ifdef` ile
 * disarida oldugu icin burada derleme HATA VERMEZ, Linux'ta ise VERIRDI.
 * Capraz-platform kodda "benim makinemde derleniyor" YETERSIZ KANITTIR. */
#include <errno.h>
#include <unistd.h>
#define KDL_SOKET_POSIX 1
#define KDL_SOKET_VAR 1
#endif

#ifdef _WIN32
#include <windows.h>
#define KDL_THREAD_VAR 1
#define KDL_THREAD_WIN 1
#elif defined(__linux__) || defined(__APPLE__) || defined(__unix__)
#include <pthread.h>
#define KDL_THREAD_VAR 1
#define KDL_THREAD_POSIX 1
#endif

/* ============================================================================
 * [D-1205] NESİLLİ TUTAMAÇ (G227): kilit, semafor, bariyer, dosya, soket.
 *
 * Tutamaç işaretçi değildir: (yuva sırası 32 bit | nesil 32 bit). Yuvalar parça parça ayrılır, taşınmaz ve geri verilmez;
 * kapanan yuva serbest listesinden yeniden kullanılır. Açık yuvanın nesli TEKtir; açma ve kapama nesli bir artırır. Kapatılmış
 * tutamacın nesli tutmaz: kullanım panik verir (öncesinde use-after-free / çift free). Nesli dolan yuva bir daha verilmez.
 * 0 hiçbir zaman geçerli değildir (nesil tek olamaz).
 *
 * Yuvanın muteksi ve koşulu yuva ilk kullanıldığında bir kez kurulur, hiç yok edilmez: aramadan sonra yuva başkasına geçse bile
 * geç kalan görev geçerli bir muteks alır ve nesli yeniden sorunca panik verir.
 * ========================================================================= */
enum { KDL_TUT_KILIT = 1, KDL_TUT_SEMAFOR, KDL_TUT_BARIYER, KDL_TUT_DOSYA, KDL_TUT_SOKET };
#define KDL_YUVA_PARCA 1024u   /* parçadaki yuva */
#define KDL_YUVA_DIZIN 4096u   /* parça sayısı tavanı: 4 milyon eşzamanlı açık tutamaç */

#ifdef KDL_THREAD_WIN
typedef SRWLOCK KdlMtx;
typedef CONDITION_VARIABLE KdlKosul;
#define KDL_MTX_ILK SRWLOCK_INIT
static int kdl_mtx_kur(KdlMtx *m, KdlKosul *c) { InitializeSRWLock(m); InitializeConditionVariable(c); return 1; }
static int kdl_mtx_dene(KdlMtx *m) { return TryAcquireSRWLockExclusive(m) != 0; }
static void kdl_mtx_al(KdlMtx *m) { AcquireSRWLockExclusive(m); }
static void kdl_mtx_birak(KdlMtx *m) { ReleaseSRWLockExclusive(m); }
static void kdl_kosul_bekle(KdlKosul *c, KdlMtx *m) { SleepConditionVariableSRW(c, m, INFINITE, 0); }
static void kdl_kosul_bir(KdlKosul *c) { WakeConditionVariable(c); }
static void kdl_kosul_hep(KdlKosul *c) { WakeAllConditionVariable(c); }
#elif defined(KDL_THREAD_POSIX)
typedef pthread_mutex_t KdlMtx;
typedef pthread_cond_t KdlKosul;
#define KDL_MTX_ILK PTHREAD_MUTEX_INITIALIZER
static int kdl_mtx_kur(KdlMtx *m, KdlKosul *c) { return pthread_mutex_init(m, NULL) == 0 && pthread_cond_init(c, NULL) == 0; }
static int kdl_mtx_dene(KdlMtx *m) { return pthread_mutex_trylock(m) == 0; }
static void kdl_mtx_al(KdlMtx *m) { pthread_mutex_lock(m); }
static void kdl_mtx_birak(KdlMtx *m) { pthread_mutex_unlock(m); }
static void kdl_kosul_bekle(KdlKosul *c, KdlMtx *m) { pthread_cond_wait(c, m); }
static void kdl_kosul_bir(KdlKosul *c) { pthread_cond_signal(c); }
static void kdl_kosul_hep(KdlKosul *c) { pthread_cond_broadcast(c); }
#else   /* tek görev: kilit işlemsizdir */
typedef int KdlMtx;
typedef int KdlKosul;
#define KDL_MTX_ILK 0
static int kdl_mtx_kur(KdlMtx *m, KdlKosul *c) { *m = 0; *c = 0; return 1; }
static int kdl_mtx_dene(KdlMtx *m) { (void)m; return 1; }
static void kdl_mtx_al(KdlMtx *m) { (void)m; }
static void kdl_mtx_birak(KdlMtx *m) { (void)m; }
static void kdl_kosul_bir(KdlKosul *c) { (void)c; }
static void kdl_kosul_hep(KdlKosul *c) { (void)c; }
#endif

typedef struct {
    _Atomic uint32_t nesil;      /* tek = açık */
    _Atomic uint32_t tur;        /* KDL_TUT_*; açılırken yazılır */
    _Atomic uint32_t kullanan;   /* dosya/soket: süren işlem */
    _Atomic uint64_t tutan;      /* kilidi alan görevin kimliği; 0 = alınmamış */
    uint32_t sonraki;            /* serbest listesi (sıra + 1; 0 = son) */
    int32_t kurulu;              /* muteks/koşul kuruldu mu */
    int32_t sayac;               /* semafor izni; bariyer hedefi */
    int32_t vardi;               /* semafor/bariyer: bekleyen (muteks altında) */
    int32_t uyuyan;              /* bariyer: bekleme çağrısından henüz çıkmamış (muteks altında) */
    uint32_t gecis;              /* bariyer turu; yeniden kullanımda sıfırlanmaz */
    void *nesne;                 /* FILE * ya da KdlSoket * */
    KdlMtx mtx;
    KdlKosul kosul;
} KdlYuva;

static _Atomic(KdlYuva *) kdl_yuva_parca[KDL_YUVA_DIZIN];
static KdlMtx kdl_yuva_mtx = KDL_MTX_ILK;   /* aşağıdaki ikisi */
static uint32_t kdl_yuva_serbest;           /* sıra + 1; 0 = boş liste */
static uint32_t kdl_yuva_sayi;              /* bugüne dek açılmış yuva */

static KdlYuva *kdl_yuva_yer(uint32_t sira) {
    if (sira >= KDL_YUVA_PARCA * KDL_YUVA_DIZIN) return NULL;
    KdlYuva *b = atomic_load_explicit(&kdl_yuva_parca[sira / KDL_YUVA_PARCA], memory_order_acquire);
    return b ? &b[sira % KDL_YUVA_PARCA] : NULL;
}

/* Kapalı bir yuva verir; açan `kdl_yuva_ac`tır. NULL: bellek ya da tavan bitti. */
static KdlYuva *kdl_yuva_al(uint32_t *sira) {
    KdlYuva *y = NULL;
    kdl_mtx_al(&kdl_yuva_mtx);
    if (kdl_yuva_serbest) {
        *sira = kdl_yuva_serbest - 1;
        y = kdl_yuva_yer(*sira);
        kdl_yuva_serbest = y->sonraki;
    } else if (kdl_yuva_sayi < KDL_YUVA_PARCA * KDL_YUVA_DIZIN) {
        *sira = kdl_yuva_sayi;
        if (*sira % KDL_YUVA_PARCA == 0) {
            KdlYuva *b = (KdlYuva *)calloc(KDL_YUVA_PARCA, sizeof(KdlYuva));
            if (b) atomic_store_explicit(&kdl_yuva_parca[*sira / KDL_YUVA_PARCA], b, memory_order_release);
        }
        y = kdl_yuva_yer(*sira);
        if (y && !y->kurulu) {
            if (kdl_mtx_kur(&y->mtx, &y->kosul)) y->kurulu = 1;
            else y = NULL;
        }
        if (y) kdl_yuva_sayi++;
    }
    kdl_mtx_birak(&kdl_yuva_mtx);
    return y;
}

static uint64_t kdl_yuva_ac(KdlYuva *y, uint32_t sira, uint32_t tur) {
    uint32_t n = atomic_load_explicit(&y->nesil, memory_order_relaxed) + 1u;
    atomic_store_explicit(&y->tur, tur, memory_order_relaxed);
    atomic_store(&y->nesil, n);
    return ((uint64_t)sira << 32) | n;
}

/* Nesli artırılmış (kapanmış) yuvayı listeye koyar. */
static void kdl_yuva_ver(KdlYuva *y, uint32_t sira) {
    if (atomic_load_explicit(&y->nesil, memory_order_relaxed) == UINT32_MAX - 1u) return;   /* nesil doldu: emekli */
    kdl_mtx_al(&kdl_yuva_mtx);
    y->sonraki = kdl_yuva_serbest;
    kdl_yuva_serbest = sira + 1;
    kdl_mtx_birak(&kdl_yuva_mtx);
}

static void kdl_yuva_kapali(void) { kdl_panik("kapatilmis tutamac kullanildi"); }

static KdlYuva *kdl_yuva_yeri(uint64_t h) {
    KdlYuva *y = kdl_yuva_yer((uint32_t)(h >> 32));
    if (h == 0 || !y) kdl_panik("gecersiz tutamac");
    return y;
}
static void kdl_yuva_sor(KdlYuva *y, uint64_t h, uint32_t tur) {
    if (!(h & 1u)) kdl_panik("gecersiz tutamac");   /* [D-1206] çift nesil kapalı yuvanınkidir */
    if (atomic_load(&y->nesil) != (uint32_t)h) kdl_yuva_kapali();
    if (atomic_load_explicit(&y->tur, memory_order_relaxed) != tur) kdl_panik("tutamacin turu uymuyor");
}
/* Açık ve beklenen türde yuva; değilse panik. */
static KdlYuva *kdl_yuva_bul(uint64_t h, uint32_t tur) {
    KdlYuva *y = kdl_yuva_yeri(h);
    kdl_yuva_sor(y, h, tur);
    return y;
}

/* Dosya ve soket: işlem sürerken kapatılamaz. Giren önce sayaçta görünür, sonra nesli sorar; kapatan önce nesli artırır, sonra
 * sayaca bakar (ikisi de sıralı tutarlı): ya giren kapandığını görür ya kapatan işlemi. */
static KdlYuva *kdl_yuva_gir(uint64_t h, uint32_t tur) {
    KdlYuva *y = kdl_yuva_yeri(h);
    atomic_fetch_add(&y->kullanan, 1u);
    kdl_yuva_sor(y, h, tur);
    return y;
}
static void kdl_yuva_cik(KdlYuva *y) { atomic_fetch_sub_explicit(&y->kullanan, 1u, memory_order_release); }
static void *kdl_yuva_kapat(uint64_t h, uint32_t tur) {
    KdlYuva *y = kdl_yuva_yeri(h);
    uint32_t n = (uint32_t)h;
    void *nesne;
    if (!(h & 1u)) kdl_panik("gecersiz tutamac");
    if (!atomic_compare_exchange_strong(&y->nesil, &n, (uint32_t)h + 1u)) kdl_yuva_kapali();
    if (atomic_load_explicit(&y->tur, memory_order_relaxed) != tur) kdl_panik("tutamacin turu uymuyor");
    if (atomic_load(&y->kullanan) != 0) kdl_panik("islem surerken tutamac kapatildi");
    nesne = y->nesne;
    y->nesne = NULL;
    kdl_yuva_ver(y, (uint32_t)(h >> 32));
    return nesne;
}
static int32_t kdl_yuva_acik(uint64_t h, uint32_t tur) {   /* `dosya_gecerli`, `soket_gecerli` */
    KdlYuva *y = h ? kdl_yuva_yer((uint32_t)(h >> 32)) : NULL;
    return y && (h & 1u) && atomic_load_explicit(&y->nesil, memory_order_acquire) == (uint32_t)h
        && atomic_load_explicit(&y->tur, memory_order_relaxed) == tur;
}

/* === D.1 IO === */

/* [D-1325] `yazdir`: gecersiz metin (NULL) cokmez. Tek `puts`: gorevler arasi satir bolunmez. */
int32_t kdl_yazdir_puts(const char *s) { return (int32_t)puts(s ? s : "(bos)"); }

void kdl_yazdir_metin(const char *s) {
    if (s) {
        fputs(s, stdout);
        fputc('\n', stdout);
    } else {
        fputs("(bos)\n", stdout);
    }
}

/* [D-450] STDERR yazicisi — `kdl_yazdir_metin`in birebir aynasi, yalniz
 * akis stderr. Tanilar stdout'u KIRLETMEMELI: derleyici ciktisi (IR) ve
 * tani mesajlari ayri akislara gitmeli, aksi halde `--llvm | clang` boru
 * hatti tani metnini IR sanip patlar. `kdl_hata_yazdir` zaten vardi ama
 * HICBIR derleyicide KEMGU yerlesigi olarak acilmamisti; bu ad
 * `yazdir_` onek ailesine katilir (self-host esleme ONEK tabanli). */
void kdl_yazdir_hata(const char *s) {
    if (s) {
        fputs(s, stderr);
        fputc('\n', stderr);
    } else {
        fputs("(bos)\n", stderr);
    }
}

void kdl_yazdir_tam(int32_t n) {
    printf("%d\n", n);
}

void kdl_yazdir_tam64(int64_t n) {
    printf("%lld\n", (long long)n);
}

void kdl_yazdir_kesirli(double x) {
    printf("%g\n", x);
}

void kdl_yazdir_mantiksal(_Bool b) {
    /* _Bool: LLVM i1 ABI ile birebir esler (Clang zeroext + 1 byte storage).
     * "do\xc4\x9fru" / "yanl\xc4\xb1\xc5\x9f" — Turkce UTF-8 */
    fputs(b ? "do\xc4\x9f" "ru" : "yanl\xc4\xb1" "\xc5\x9f", stdout);
    fputc('\n', stdout);
}

/* karakter -> UTF-8 byte dizisi (1-4 bayt). KEMGU 'karakter' tipi i32 (Unicode code point).
 * [D-1165] G130: kod noktasi olmayan deger (eksi, U+10FFFF ustu, vekil) U+FFFD yazilir; cekirdek
 * esi `kdl_runtime_yazdir_bare.c` ayni kurali uygular. */
static int kdl_utf8_kodla(int32_t cp, unsigned char buf[4]) {
    uint32_t c = (uint32_t)cp;
    if (c > 0x10FFFFu || (c >= 0xD800u && c <= 0xDFFFu)) c = 0xFFFDu;
    if (c < 0x80u) {
        buf[0] = (unsigned char)c;
        return 1;
    }
    if (c < 0x800u) {
        buf[0] = (unsigned char)(0xC0u | (c >> 6));
        buf[1] = (unsigned char)(0x80u | (c & 0x3Fu));
        return 2;
    }
    if (c < 0x10000u) {
        buf[0] = (unsigned char)(0xE0u | (c >> 12));
        buf[1] = (unsigned char)(0x80u | ((c >> 6) & 0x3Fu));
        buf[2] = (unsigned char)(0x80u | (c & 0x3Fu));
        return 3;
    }
    buf[0] = (unsigned char)(0xF0u | (c >> 18));
    buf[1] = (unsigned char)(0x80u | ((c >> 12) & 0x3Fu));
    buf[2] = (unsigned char)(0x80u | ((c >> 6) & 0x3Fu));
    buf[3] = (unsigned char)(0x80u | (c & 0x3Fu));
    return 4;
}

void kdl_yazdir_karakter(int32_t cp) {
    unsigned char buf[4];
    fwrite(buf, 1, (size_t)kdl_utf8_kodla(cp, buf), stdout);   /* [D-1081] fputs 0 baytını düşürüyordu */
    fputc('\n', stdout);
}

void kdl_yazdir_satir(void) {
    fputc('\n', stdout);
}

/* Track B C1: isaretsiz + onaltilik formatlar (host paralel kayit). */
void kdl_yazdir_isaretsiz_tam(uint32_t n) {
    printf("%u\n", (unsigned)n);
}

void kdl_yazdir_isaretsiz_tam64(uint64_t n) {
    printf("%llu\n", (unsigned long long)n);
}

void kdl_yazdir_onaltilik(uint64_t n) {
    printf("0x%llx\n", (unsigned long long)n);
}

void kdl_yaz_onaltilik(uint64_t n) {
    printf("0x%llx", (unsigned long long)n);
}

/* Track B D1: kdl_yaz_karakter zaten asagida tanimli (mevcut host runtime
 * kdl_yaz_karakter satir 175 civari) — yeniden tanim cakismayi onlemek
 * icin burayi atla. */

/* Track B D2: oku_karakter host — getchar wrapper */
int32_t kdl_oku_karakter(void) {
    int c = fgetc(stdin);
    if (c == EOF) return -1;
    return (int32_t)(c & 0xFF);
}

/* Track B D3: oku_metin host — fgets benzeri ama CR/LF normalize */
int32_t kdl_oku_metin(char *buf, int32_t max) {
    if (!buf || max <= 1) {
        if (buf && max > 0) buf[0] = '\0';
        return 0;
    }
    int32_t n = 0;
    while (n < max - 1) {
        int c = fgetc(stdin);
        if (c == EOF) break;
        if (c == '\r') continue;
        if (c == '\n') break;
        buf[n++] = (char)(c & 0xFF);
    }
    buf[n] = '\0';
    return n;
}

/* yazdir_* versiyonlari satir sonu eklemez */
void kdl_yaz_metin(const char *s) {
    if (s) fputs(s, stdout);
}

void kdl_yaz_tam(int32_t n) {
    printf("%d", n);
}

void kdl_yaz_tam64(int64_t n) {
    printf("%lld", (long long)n);
}

/* yaz_bayt: HAM bayt (düşük 8 bit) — putchar. yaz_karakter UTF-8 codepoint
 * encode eder; bu ise ham byte yazar (self-host parser UTF-8 değer dump'ı). */
void kdl_yaz_bayt(int32_t b) {
    putchar(b & 0xFF);
}

/* ondalik_bicimle: float lexeme'i ('_' ayraçlı) C parser gibi strtod + "%g"
 * ile biçimle (self-host parser KESIRLI dump'ı ast_duz_yaz ile birebir). */
static const char *ondalik_bicimle_b(KdlBolge *b, const char *lex) {
    if (!lex) return "0";
    /* [D-633] Tampon LEXEME boyunda: eskiden sabit 64 bayt + `j < 63` kirpmasi
     * uzun literalin USSUNU dusuruyordu (`1.000...0e10` -> 1.0; C ayristiricisiyla
     * AYNI kusur, ikisi birlikte onarildi -- SESSIZ YANLIS DEGER). */
    size_t ln = strlen(lex);
    char *buf = (char *)malloc(ln + 1);
    if (!buf) return "0";
    size_t j = 0;
    for (size_t i = 0; i < ln; i++) {
        if (lex[i] != '_') buf[j++] = lex[i];
    }
    buf[j] = '\0';
    double d = strtod(buf, NULL);
    free(buf);
    char *out = (char *)kdl_bolge_ayir(b, 64);
    /* [D-457] "%g" ALTI anlamli basamak verir -> self-host, kesirli LEXEME'i
     * `3.14159265358979` -> `3.14159` yapiyordu; bu deger hem `--ast` dokumune
     * hem LLVM IR'ina gidiyor, yani DERLEME ZAMANINDA SESSIZ VERI KAYBIYDI.
     * C oracle'in `kesirli_kisa_bicimle`'siyle AYNI kural (kisa gidis-donus). */
    {
        int p;
        for (p = 15; p <= 17; p++) {
            snprintf(out, 64, "%.*g", p, d);
            if (strtod(out, NULL) == d) break;
        }
    }
    return out;
}
const char *kdl_ondalik_bicimle(const char *lex) { return ondalik_bicimle_b(kdl_global_bolge_al(), lex); }
const char *kdl_ondalik_bicimle_r(KdlBolge *rho, const char *lex) { return ondalik_bicimle_b(rho ? rho : kdl_global_bolge_al(), lex); }

void kdl_yaz_karakter(int32_t cp) {
    unsigned char buf[4];
    fwrite(buf, 1, (size_t)kdl_utf8_kodla(cp, buf), stdout);
}

/* === D.3 Metin === */

int32_t kdl_metin_uzunluk(const char *s) {
    return s ? (int32_t)kdl_metin_boyu(strlen(s)) : 0;   /* [D-1600] derleyici eksi boyda durur */
}

/* metin_bayt: s'in i. HAM BAYT'ı (UTF-8 byte; ASCII'de = karakter).
 * Sınır dışı (i<0 veya i>=uzunluk) veya NULL → 0 — tokenizer döngüsü için
 * güvenli sentinel (sınır taşması imkansız, KEMGU güvenlik hedefi). */
int8_t kdl_metin_bayt(const char *s, int32_t i) {
    if (!s || i < 0) return 0;
    /* [H0] strlen(s) yerine yalniz [0, i] araliginda NUL aranir: ayni sonuc (NUL i'de ya da
     * oncesindeyse i >= uzunluk -> 0), maliyet O(uzunluk) yerine O(i). C11 7.24.5.1: memchr
     * eslesmede durur gibi davranir -> dizgi sonunu asmaz. Bayt bayt okuyan dongu (sozcuk
     * cozumleyici, ozet) toplam maliyeti yariya iner. */
    if (i < 8) {   /* [D-987] kısa önekte çağrısız */
        for (int k = 0; k <= i; k++) if (s[k] == '\0') return 0;
        return (int8_t)(unsigned char)s[i];
    }
    if (memchr(s, 0, (size_t)i + 1) != NULL) return 0;
    return (int8_t)(unsigned char)s[i];
}

/* metin_esit: iki metin byte-byte aynı mı (strcmp == 0). NULL güvenli. */
_Bool kdl_metin_esit(const char *a, const char *b) {
    if (a == b) return 1;
    if (!a || !b) return 0;
    if (*a != *b) return 0;   /* [D-987] çoğu karşılaştırma ilk baytta ayrışır; LTO bunu içe gömer */
    return strcmp(a, b) == 0;
}

/* [D-596] D.4 Sayisal (kdl_mutlak/min/maks + 64) ve kdl_hata_yazdir/
 * kdl_oku_tam/kdl_kanal_bos_mu SILINDI: hicbir derleyici eslemiyordu, depoda
 * referans 0 (olculdu, D-595). kdl_mutlak(INT_MIN) ayrica tanimsiz
 * davranisti. Saf karsiliklar stdlib/temel/matematik.kem'de. */

/* === J: Metin islemleri (heap alloc) === */

/* Yeni metin allocate eder, kaynaktan kopyalar. NUL-terminator dahil. */
static const char *kdl_metin_kopya_b(KdlBolge *kdl_b, const char *s) {
    if (!s) return NULL;
    size_t n = strlen(s);
    char *yeni = (char *)kdl_bolge_ayir(kdl_b, n + 1);  /* V2-F4.1: sızan → bölge */
    if (!yeni) return NULL;
    memcpy(yeni, s, n + 1);
    return yeni;
}
/* [D-833] E4k-A2a: tahsis bolgesi parametreli govde (_b); eski ad kuresel bolgeyle, _r verilen
 * bolgeyle (--tahliye: cagiranin %rho'su). */
const char *kdl_metin_kopya(const char *s) { return kdl_metin_kopya_b(kdl_global_bolge_al(), s); }
const char *kdl_metin_kopya_r(KdlBolge *rho, const char *s) { return kdl_metin_kopya_b(rho ? rho : kdl_global_bolge_al(), s); }

/* Iki metni birlestirir (heap). Sonuc free edilmeli — su an leak OK. */
static const char *kdl_metin_birlestir_b(KdlBolge *kdl_b, const char *a, const char *b) {
    if (!a) a = "";
    if (!b) b = "";
    size_t na = strlen(a);
    size_t nb = strlen(b);
    char *yeni = (char *)kdl_bolge_ayir(kdl_b, kdl_metin_boyu(na + nb) + 1);  /* V2-F4.1: sızan → bölge */
    if (!yeni) return NULL;
    memcpy(yeni, a, na);
    memcpy(yeni + na, b, nb);
    yeni[na + nb] = '\0';
    return yeni;
}
/* [D-833] E4k-A2a: tahsis bolgesi parametreli govde (_b); eski ad kuresel bolgeyle, _r verilen
 * bolgeyle (--tahliye: cagiranin %rho'su). */
const char *kdl_metin_birlestir(const char *a, const char *b) { return kdl_metin_birlestir_b(kdl_global_bolge_al(), a, b); }
const char *kdl_metin_birlestir_r(KdlBolge *rho, const char *a, const char *b) { return kdl_metin_birlestir_b(rho ? rho : kdl_global_bolge_al(), a, b); }

/* Derleyicinin tek ayırmaya indirdiği `birlestir(birlestir(a, b), c)` ve dörtlüsü (codegen.kem `birles_uret`); `n` 3 ya da 4.
 * Boy denetimi iç içe çağrıların sırasıyla yapılır: aynı ileti, aynı eşik. */
static const char *metin_cok(KdlBolge *rho, const char *const *v, int n) {
    size_t boy[4], t = 0;
    char *r, *w;
    for (int i = 0; i < n; i++) { boy[i] = v[i] ? strlen(v[i]) : 0; t += boy[i]; if (i) t = kdl_metin_boyu(t); }
    r = (char *)kdl_bolge_ayir(rho ? rho : kdl_global_bolge_al(), t + 1);
    if (!r) return NULL;
    w = r;
    for (int i = 0; i < n; i++) if (boy[i]) { memcpy(w, v[i], boy[i]); w += boy[i]; }
    *w = '\0';
    return r;
}
const char *kdl_metin_uc_r(KdlBolge *rho, const char *a, const char *b, const char *c) { const char *v[3] = { a, b, c }; return metin_cok(rho, v, 3); }
const char *kdl_metin_dort_r(KdlBolge *rho, const char *a, const char *b, const char *c, const char *d) { const char *v[4] = { a, b, c, d }; return metin_cok(rho, v, 4); }

/* [D-1135] `s = metin_birlestir(s, x)`: derleyici `d->kap`i yalniz `s` bu islevin eklemesinden cikan tamponu gosteriyor
 * ve baska yerden gorulemiyorsa sifirdan farkli birakir (codegen.kem `br_topla`). O zaman x sona yazilir; tampon dolunca
 * eski boyu kadar pay birakilir. Bolge ya da adres tutmuyorsa sahiplik yoktur: tam boy kopya (kdl_metin_birlestir ile ayni). */
typedef struct { uint64_t kap, boy; KdlBolge *bolge; const char *adres; } KdlBirikim;
const char *kdl_metin_biriktir(KdlBolge *rho, KdlBirikim *d, const char *s, const char *x) {
    KdlBolge *b = rho ? rho : kdl_global_bolge_al();
    int sahip = d->kap != 0 && d->bolge == b && d->adres == s;
    if (!s) s = "";
    if (!x) x = "";
    size_t ns = sahip ? (size_t)d->boy : strlen(s);
    size_t nx = strlen(x);
    size_t n = kdl_metin_boyu(ns + nx);
    char *t;
    if (sahip && n < d->kap) {
        t = (char *)(uintptr_t)s;
    } else {
        uint64_t kap = (uint64_t)n + 1;
#ifdef KDL_ASAN   /* sik tasinir; birakilan tampon ve yeni tamponun sonu zehirlenir: eski degeri okuyan ya da tasan yazma yakalanir */
        if (sahip) kap += 8;
        t = (char *)kdl_bolge_ayir(b, kap + 32);
        __asan_poison_memory_region(t + kap, 16);
        memcpy(t, s, ns);
        if (sahip) __asan_poison_memory_region(s, d->kap);
#else
        if (sahip) kap += ns;   /* en az iki kat; yerinde uzayinca tepe eski yolun (birakilan ns + yeni n) toplamini asmaz */
        if (sahip && kdl_bolge_uzat(b, (void *)(uintptr_t)s, d->kap, kap)) {
            t = (char *)(uintptr_t)s;
        } else {
            t = (char *)kdl_bolge_ayir(b, kap);
            if (!t) return NULL;
            memcpy(t, s, ns);
        }
#endif
        d->kap = kap;
    }
    memcpy(t + ns, x, nx);
    t[n] = '\0';
    d->boy = n;
    d->bolge = b;
    d->adres = t;
    return t;
}

/* [D-459] `kdl_metin_to_tam` KALDIRILDI: hicbir cagricisi yoktu (olculdu, iki
 * derleyicide de yerlesik olarak acilmamisti) ve `atoi` sarmali oldugu icin
 * BASARISIZLIGI SESSIZDI. Yerine `kdl_metin_tam` + `kdl_metin_tam_gecerli`
 * (asagida). Olu kodu birakmak, sonraki bir okuyucunun onu "hazir primitif"
 * sanip sessiz-basarisiz yolu yeniden acmasina davetiye olurdu. */

/* ============================================================================
 * [D-459] tam64 <-> metin.
 *
 * ⚠ ESKI `kdl_tam_to_metin` (int32_t, "%d") BUNUNLA DEGISTIRILDI: hicbir
 * cagricisi yoktu (olculdu) ve `tam32` genisligi JSON icin YETMEZ --
 * `JsonDeger::Sayi` `tam64` tasir ve KEMGU'da ORTUK DONUSUM YOKTUR, yani
 * `tam32` alan bir yerlesik o yoldan cagrilamazdi. `tam32` cagiranlar acik
 * `olarak tam64` yazar.
 *
 * `kdl_metin_tam` ESKI `kdl_metin_to_tam`in yerini alir; o `atoi` sarmaliydi
 * ve BASARISIZLIGI SESSIZDI (`metin_tam("abc")` -> 0, gercek bir "0"dan
 * AYIRT EDILEMEZ). Burada ayrik bir yuklem (`kdl_metin_tam_gecerli`) disa
 * verilir ki cagiran ACIK hata uretebilsin (D-449/D-458 deseni).
 * Gecerlilik kurali: istege bagli isaret + EN AZ BIR rakam + bastan sona
 * TAMAMEN tuketilmis olmali (bastaki/sondaki bosluk KABUL EDILMEZ; "12ab"
 * GECERSIZDIR -- strtoll tek basina bunu kabul ederdi).
 * ========================================================================= */
// İşaretten sonra en çok dokuz ASCII basamak. Bu aralıkta tam32 bile taşmaz.
static int kdl_kisa_sayi(const char *s, int arti, int64_t *n) {
    if (!s) return 0;
    int eksi = *s == '-';
    if (eksi || (arti && *s == '+')) ++s;
    int64_t v = 0;
    int i = 0;
    while (i < 9 && s[i] >= '0' && s[i] <= '9') {
        v = v * 10 + (s[i] - '0');
        ++i;
    }
    if (!i || s[i]) return 0;
    *n = eksi ? -v : v;
    return 1;
}

// Çağıran büyüklüğü denetler. Sıfırın kesirli yazımı eski yoldadır.
static void kdl_kisa_yaz(char *out, int64_t n, int eksi) {
    char ters[9];
    int i = 0;
    if (eksi) *out++ = '-';
    if (n < 0) n = -n;
    do {
        ters[i++] = (char)('0' + n % 10);
        n /= 10;
    } while (n);
    while (i) *out++ = ters[--i];
    *out = 0;
}

static const char *kdl_tam_metin_b(KdlBolge *kdl_b, int64_t n) {
    char *buf = (char *)kdl_bolge_ayir(kdl_b, 24);  /* V2-F4.1: sızan → bölge */
    if (!buf) return NULL;
    if (n >= -999999999 && n <= 999999999) {
        kdl_kisa_yaz(buf, n, n < 0);
        return buf;
    }
    snprintf(buf, 24, "%lld", (long long)n);
    return buf;
}
/* [D-833] E4k-A2a: tahsis bolgesi parametreli govde (_b); eski ad kuresel bolgeyle, _r verilen
 * bolgeyle (--tahliye: cagiranin %rho'su). */
const char *kdl_tam_metin(int64_t n) { return kdl_tam_metin_b(kdl_global_bolge_al(), n); }
const char *kdl_tam_metin_r(KdlBolge *rho, int64_t n) { return kdl_tam_metin_b(rho ? rho : kdl_global_bolge_al(), n); }

int32_t kdl_metin_tam_gecerli(const char *s) {
    int64_t kisa;
    if (kdl_kisa_sayi(s, 1, &kisa)) {
        errno = 0;
        return 1;
    }
    const char *p = s;
    int rakam = 0;
    if (!s) return 0;
    if (*p == '+' || *p == '-') p++;
    while (*p >= '0' && *p <= '9') { p++; rakam = 1; }
    if (!rakam || *p != '\0') return 0;
    errno = 0;   /* tam64'e sigmayan sayi gecersizdir: metin_tam onu sinira doyuruyordu */
    (void)strtoll(s, NULL, 10);
    return errno == ERANGE ? 0 : 1;
}

int64_t kdl_metin_tam(const char *s) {
    int64_t kisa;
    if (kdl_kisa_sayi(s, 1, &kisa)) {
        errno = 0;
        return kisa;
    }
    if (!kdl_metin_tam_gecerli(s)) return 0;
    return (int64_t)strtoll(s, NULL, 10);
}

/* [D-460] metin -> kesirli64. `kdl_metin_tam`in SIMETRIGI, ayni gerekce:
 * basarisizlik SESSIZ OLMASIN diye ayrik yuklem disa verilir.
 *
 * NEDEN SAF KEMGU'DA TOPLAMA YAPILMADI: basamaklari `tam + kesir/10^k` diye
 * biriktirmek uzun ondalıklarda DOGRU-YUVARLANMIS sonucu kacirir ve D-457'nin
 * kurdugu GIDIS-DONUS garantisini bozar (`kesirli_metin(metin_kesirli(x))`
 * artik x'e donmezdi). `strtod` dogru yuvarlar.
 *
 * Gecerlilik JSON sayi dilbilgisidir: [-]rakam+[.rakam+][(e|E)[+|-]rakam+]
 * ve bastan sona TAMAMEN tuketilmis olmali. `strtod` tek basina "0x10", "inf",
 * "nan" ve bastaki boslugu KABUL EDERDI -- JSON bunlari kabul ETMEZ. */
static int kdl_kesirli_yazimi(const char *s) {
    const char *p = s;
    if (!s) return 0;
    if (*p == '-') p++;                       /* JSON: `+` YOK, yalniz `-` */
    if (!(*p >= '0' && *p <= '9')) return 0;
    while (*p >= '0' && *p <= '9') p++;
    if (*p == '.') {
        p++;
        if (!(*p >= '0' && *p <= '9')) return 0;   /* "1." GECERSIZ */
        while (*p >= '0' && *p <= '9') p++;
    }
    if (*p == 'e' || *p == 'E') {
        p++;
        if (*p == '+' || *p == '-') p++;
        if (!(*p >= '0' && *p <= '9')) return 0;
        while (*p >= '0' && *p <= '9') p++;
    }
    return (*p == '\0') ? 1 : 0;
}
int32_t kdl_metin_kesirli_gecerli(const char *s) {
    int64_t kisa;
    if (kdl_kisa_sayi(s, 0, &kisa)) {
        return 1;
    }
    double v;
    if (!kdl_kesirli_yazimi(s)) return 0;
    v = strtod(s, NULL);   /* [D-1082] "1e999" sonsuza yuvarlanıyordu; `metin_tam_gecerli`nin taşma kuralı */
    return v >= -1.7976931348623157e308 && v <= 1.7976931348623157e308;
}

double kdl_metin_kesirli(const char *s) {
    int64_t kisa;
    if (kdl_kisa_sayi(s, 0, &kisa)) {
        return *s == '-' && !kisa ? -0.0 : (double)kisa;
    }
    /* [D-1326] Tasan yazim 0'dir (`metin_kesirli_gecerli` yanlis, `metin_tam` gibi); sonsuz donmez. */
    return kdl_metin_kesirli_gecerli(s) ? strtod(s, NULL) : 0.0;
}

/* ============================================================================
 * [D-466] TCP ISTEMCI soketleri (yalniz istemci; dinleyici ve TLS V1'de YOK).
 *
 * SOZLESME -- her cagri ya BASARILI olur ya da HATA doner; sessiz basarisizlik
 * YOK. Hata yolu KEMGU tarafinda `sonuc<T, metin>` ile temsil edilir; buradaki
 * donusler o sarmalayicinin okudugu ham degerlerdir:
 *   kdl_soket_baglan -> handle (void*) ya da NULL
 *   kdl_soket_gonder -> gonderilen BAYT sayisi ya da -1
 *   kdl_soket_al     -> okunan metin ya da NULL  (0 bayt = baglanti kapandi,
 *                       bos dizgi olarak doner -- NULL'dan AYRI)
 *
 * ⚠ WINSOCK BASLATMA: Windows'ta soket kullanmadan once WSAStartup SART.
 * Tembel (ilk kullanimda) yapilir; WSACleanup CAGRILMAZ -- surec omru boyunca
 * acik kalmasi dogrudur ve erken temizlik baska bir kutuphanenin soketlerini
 * KIRARDI (runtime baska bir programa gomulebilir, D-457'nin locale dersinin
 * ayni sinifi).
 *
 * ⚠ Handle icin `int` DEGIL ayri bir yapi kullaniliyor: Windows'ta SOCKET
 * `UINT_PTR`tir (64-bit) ve `int`e sigdirmak 64-bit'te BILGI KAYBIDIR. Ayrica
 * KEMGU tarafinda handle `yapi tekkez Baglanti` icinde tasindigi icin opak
 * kalmasi ZATEN gerekiyor.
 * ========================================================================= */
#ifdef KDL_SOKET_VAR
typedef struct {
#ifdef KDL_SOKET_WIN
    SOCKET s;
#else
    int s;
#endif
} KdlSoket;

#ifdef KDL_SOKET_WIN
/* ⚠⚠ WINSOCK CALISMA-ZAMANINDA YUKLENIR (LoadLibrary/GetProcAddress), BAGLAMA
 * ZAMANINDA DEGIL. Gerekce OLCULDU: `ws2_32`ye baglanma zamani bagimliligi
 * eklemek, kdl_runtime.o'yu kullanan HER programin link satirini bozuyordu --
 * depoda 41 Makefile + 18 harness = ~59 baglama noktasi, ustelik bare-metal
 * yollari ws2_32 ALMAMALI. Olculdu: `-lws2_32` olmadan EN BASIT program bile
 * "undefined symbol: WSAStartup" ile dusuyor.
 *
 * ILKE: yeni bir yetenek, onu KULLANMAYAN programlarin baglama sozlesmesini
 * DEGISTIRMEMELI. Dinamik yukleme bunu saglar; link yuzeyi hic degismez.
 *
 * DLL bulunamazsa tum soket cagrilari GUVENLI HATA doner (sessiz basari YOK). */
typedef int (WSAAPI *KdlFnWSAStartup)(WORD, LPWSADATA);
typedef int (WSAAPI *KdlFnGetaddrinfo)(const char *, const char *,
                                       const struct addrinfo *,
                                       struct addrinfo **);
typedef void (WSAAPI *KdlFnFreeaddrinfo)(struct addrinfo *);
typedef SOCKET (WSAAPI *KdlFnSocket)(int, int, int);
typedef int (WSAAPI *KdlFnConnect)(SOCKET, const struct sockaddr *, int);
typedef int (WSAAPI *KdlFnSend)(SOCKET, const char *, int, int);
typedef int (WSAAPI *KdlFnRecv)(SOCKET, char *, int, int);
typedef int (WSAAPI *KdlFnClosesocket)(SOCKET);
typedef int (WSAAPI *KdlFnSetsockopt)(SOCKET, int, int, const char *, int);
/* ⚠ [D-470] `WSAGetLastError` de DINAMIK yuklenmeli. Dogrudan cagirmak
 * ws2_32'ye BAGLAMA ZAMANI bagimliligi getirir ve D-466'da kurulan ilkeyi
 * ciger: "yeni bir yetenek, onu KULLANMAYAN programlarin baglama sozlesmesini
 * DEGISTIRMEMELI". Ilk yazimda dogrudan cagirdim ve link ANINDA kirildi
 * ("undefined symbol: WSAGetLastError") -- ilke kendi ihlalini yakaladi. */
typedef int (WSAAPI *KdlFnWSAGetLastError)(void);

static int kdl_wsa_durum = 0;   /* 0=denenmedi 1=hazir -1=yok */
static KdlFnGetaddrinfo   kdl_p_getaddrinfo;
static KdlFnFreeaddrinfo  kdl_p_freeaddrinfo;
static KdlFnSocket        kdl_p_socket;
static KdlFnConnect       kdl_p_connect;
static KdlFnSend          kdl_p_send;
static KdlFnRecv          kdl_p_recv;
static KdlFnClosesocket   kdl_p_closesocket;
static KdlFnSetsockopt    kdl_p_setsockopt;   /* [D-470] zaman asimi */
static KdlFnWSAGetLastError kdl_p_wsalasterr;   /* [D-470] */

static int kdl_wsa_baslat(void) {
    HMODULE m;
    KdlFnWSAStartup p_start;
    WSADATA wd;
    if (kdl_wsa_durum != 0) return kdl_wsa_durum == 1;
    kdl_wsa_durum = -1;                    /* basarisiz varsay; ancak hepsi
                                            * cozulurse 1'e cikar */
    m = LoadLibraryA("ws2_32.dll");
    if (!m) return 0;
    /* ⚠ CAST ZINCIRI OLCULEREK SECILDI (sifir-uyari hedefi):
     *   (Fn)(void*)GetProcAddress(..)      -> -Wpedantic: ISO C islev<->nesne
     *                                         isaretcisi donusumunu yasaklar
     *   (Fn)GetProcAddress(..)             -> -Wcast-function-type: FARPROC
     *                                         ile imza uyusmuyor
     *   (Fn)(void (*)(void))GetProcAddress -> TEMIZ (GCC'nin belgeledigi yol)
     * Ilk iki bicim 16 ve 7 uyari uretti; ucuncusu 0. */
    p_start            = (KdlFnWSAStartup)(void (*)(void))GetProcAddress(m, "WSAStartup");
    kdl_p_getaddrinfo  = (KdlFnGetaddrinfo)(void (*)(void))GetProcAddress(m, "getaddrinfo");
    kdl_p_freeaddrinfo = (KdlFnFreeaddrinfo)(void (*)(void))GetProcAddress(m, "freeaddrinfo");
    kdl_p_socket       = (KdlFnSocket)(void (*)(void))GetProcAddress(m, "socket");
    kdl_p_connect      = (KdlFnConnect)(void (*)(void))GetProcAddress(m, "connect");
    kdl_p_send         = (KdlFnSend)(void (*)(void))GetProcAddress(m, "send");
    kdl_p_recv         = (KdlFnRecv)(void (*)(void))GetProcAddress(m, "recv");
    kdl_p_closesocket  = (KdlFnClosesocket)(void (*)(void))GetProcAddress(m, "closesocket");
    kdl_p_setsockopt   = (KdlFnSetsockopt)(void (*)(void))GetProcAddress(m, "setsockopt");
    kdl_p_wsalasterr   = (KdlFnWSAGetLastError)(void (*)(void))GetProcAddress(m, "WSAGetLastError");
    if (!p_start || !kdl_p_getaddrinfo || !kdl_p_freeaddrinfo ||
        !kdl_p_socket || !kdl_p_connect || !kdl_p_send ||
        !kdl_p_recv || !kdl_p_closesocket || !kdl_p_setsockopt || !kdl_p_wsalasterr) {
        return 0;   /* eksik sembol -> guvenli hata */
    }
    if (p_start(MAKEWORD(2, 2), &wd) != 0) return 0;
    /* WSACleanup CAGRILMAZ: surec omru boyunca acik kalmasi dogrudur; erken
     * temizlik ayni surecteki BASKA bir kutuphanenin soketlerini kirardi
     * (runtime baska bir programa gomulebilir -- D-457'nin locale dersi). */
    kdl_wsa_durum = 1;
    return 1;
}
#endif

/* Cagri yerleri TEK BICIM kalsin diye makro katmani: Windows'ta calisma-zamani
 * isaretcisi, POSIX'te dogrudan libc cagrisi. */
#ifdef KDL_SOKET_WIN
#define KDL_GETADDRINFO   kdl_p_getaddrinfo
#define KDL_FREEADDRINFO  kdl_p_freeaddrinfo
#define KDL_SOCKET        kdl_p_socket
#define KDL_CONNECT       kdl_p_connect
#define KDL_SEND          kdl_p_send
#define KDL_RECV          kdl_p_recv
#define KDL_KAPAT_SOKET   kdl_p_closesocket
#define KDL_SETSOCKOPT    kdl_p_setsockopt
#elif defined(KDL_SOKET_POSIX)
#define KDL_GETADDRINFO   getaddrinfo
#define KDL_FREEADDRINFO  freeaddrinfo
#define KDL_SOCKET        socket
#define KDL_CONNECT       connect
#define KDL_SEND          send
#ifndef MSG_NOSIGNAL
#define MSG_NOSIGNAL 0
#endif
#define KDL_RECV          recv
#define KDL_KAPAT_SOKET   close
#define KDL_SETSOCKOPT    setsockopt
#endif

/* ----------------------------------------------------------------------------
 * [D-470] OKUMA ZAMAN ASIMI.
 *
 * NEDEN: `recv` SINIRSIZ bloklar. Olu bir karsi tarafla konusan program
 * SONSUZA DEK bekler -- ve bu, D-296'da acikca REDDEDILEN sinifin ta kendisi
 * ("safety korunuyor, liveness kayboluyor"). Cokmezlik vaat eden bir dilin
 * stdlib'i asilamaz. `connect`in ISLETIM SISTEMINDE zaten bir ust siniri var
 * (~20 sn), yani asilma riski YALNIZCA `recv`de -- olculdu, bu yuzden V1
 * kapsami okuma zaman asimidir.
 *
 * ⚠ PLATFORM FARKI OLCULDU: ayni sabit adi (`SO_RCVTIMEO`) iki farkli ARGUMAN
 * TIPI ister -- Windows DWORD MILISANIYE, POSIX `struct timeval`. Yanlis tipi
 * gecirmek SESSIZCE cop bir zaman asimi kurar (derleyici sikayet etmez, cunku
 * ikisi de `const char *`e cast edilir). Iki dal AYRI yazildi.
 *
 * ms <= 0  -> zaman asimini KALDIR (sonsuz bekleme). Kullanicinin acikca
 *             isteyebilecegi mesru bir secim; varsayilan DEGIL.
 * -------------------------------------------------------------------------- */
static int kdl_soket_zaman_uygula(KdlSoket *k, int32_t ms) {
#ifdef KDL_SOKET_WIN
    {
        DWORD t = (ms > 0) ? (DWORD)ms : 0;   /* 0 = sonsuz (Winsock) */
        if (KDL_SETSOCKOPT(k->s, SOL_SOCKET, SO_RCVTIMEO,
                           (const char *)&t, (int)sizeof(t)) != 0) return -1;
    }
#else
    {
        struct timeval tv;
        tv.tv_sec  = (ms > 0) ? (ms / 1000) : 0;
        tv.tv_usec = (ms > 0) ? ((ms % 1000) * 1000) : 0;   /* 0/0 = sonsuz */
        if (KDL_SETSOCKOPT(k->s, SOL_SOCKET, SO_RCVTIMEO,
                           (const char *)&tv, (socklen_t)sizeof(tv)) != 0) return -1;
    }
#endif
    return 0;
}
#endif  /* KDL_SOKET_VAR */

/* [D-470] Son `al` cagrisi ZAMAN ASIMI yuzunden mi basarisiz oldu?
 * Ayri bir yuklem, cunku `sonuc<metin, metin>` sarmalayicisinin DOGRU HATA
 * MESAJINI uretebilmesi icin sebebi bilmesi gerekiyor. */
static KDL_IP int kdl_soket_zaman_asti_bayrak = 0;

int32_t kdl_soket_zaman_asti(void) { return kdl_soket_zaman_asti_bayrak; }

int32_t kdl_soket_zaman_asimi(uint64_t h, int32_t ms) {
#ifdef KDL_SOKET_VAR
    KdlYuva *y;
    int r;
    if (!h) return -1;
    y = kdl_yuva_gir(h, KDL_TUT_SOKET);
    r = kdl_soket_zaman_uygula((KdlSoket *)y->nesne, ms);
    kdl_yuva_cik(y);
    return r;
#else
    (void)h; (void)ms;
    return -1;
#endif
}

#ifdef KDL_SOKET_VAR
static uint64_t kdl_soket_tutamac(KdlSoket *k) {
    uint32_t sira;
    KdlYuva *y = kdl_yuva_al(&sira);
    if (!y) { KDL_KAPAT_SOKET(k->s); free(k); return 0; }
    y->nesne = k;
    return kdl_yuva_ac(y, sira, KDL_TUT_SOKET);
}
#endif

uint64_t kdl_soket_baglan(const char *host, int32_t port) {
#ifdef KDL_SOKET_VAR
    struct addrinfo ipucu, *sonuc = NULL, *it;
    char pbuf[16];
    KdlSoket *k;
    if (!host || port <= 0 || port > 65535) return 0;
#ifdef KDL_SOKET_WIN
    if (!kdl_wsa_baslat()) return 0;
#endif
    snprintf(pbuf, sizeof(pbuf), "%d", (int)port);
    memset(&ipucu, 0, sizeof(ipucu));
    ipucu.ai_family = AF_UNSPEC;      /* IPv4 ve IPv6 ikisi de */
    ipucu.ai_socktype = SOCK_STREAM;  /* TCP */
    if (KDL_GETADDRINFO(host, pbuf, &ipucu, &sonuc) != 0) return 0;
    /* Adres listesindeki HER adayi dene: getaddrinfo birden fazla dondurur ve
     * ilkinin basarisiz olmasi hosta ulasilamadigi anlamina GELMEZ (IPv6-only
     * ilk aday cok yaygin). */
    for (it = sonuc; it != NULL; it = it->ai_next) {
#ifdef KDL_SOKET_WIN
        SOCKET s = KDL_SOCKET(it->ai_family, it->ai_socktype, it->ai_protocol);
        if (s == INVALID_SOCKET) continue;
        if (KDL_CONNECT(s, it->ai_addr, (int)it->ai_addrlen) == 0) {
            KDL_FREEADDRINFO(sonuc);
            k = (KdlSoket *)calloc(1, sizeof(KdlSoket));
            if (!k) { KDL_KAPAT_SOKET(s); return 0; }
            k->s = s;
            return kdl_soket_tutamac(k);
        }
        KDL_KAPAT_SOKET(s);
#else
        int s = KDL_SOCKET(it->ai_family, it->ai_socktype, it->ai_protocol);
        if (s < 0) continue;
        if (KDL_CONNECT(s, it->ai_addr, it->ai_addrlen) == 0) {
            KDL_FREEADDRINFO(sonuc);
            k = (KdlSoket *)calloc(1, sizeof(KdlSoket));
            if (!k) { KDL_KAPAT_SOKET(s); return 0; }
            k->s = s;
            return kdl_soket_tutamac(k);
        }
        KDL_KAPAT_SOKET(s);
#endif
    }
    KDL_FREEADDRINFO(sonuc);
    return 0;
#else
    (void)host; (void)port;
    return 0;   /* soket yok -> GUVENLI HATA (sessiz basari DEGIL) */
#endif
}

#ifdef KDL_SOKET_VAR
static int32_t kdl_soket_gonder_k(KdlSoket *k, const char *veri) {
    size_t n, yazilan = 0;
    n = strlen(veri);
    /* ⚠ send() KISMI yazabilir. Tek cagriyla yetinmek sessiz veri KAYBIDIR;
     * tamami yazilana dek donguye girilir. */
    while (yazilan < n) {
#ifdef KDL_SOKET_WIN
        int r = KDL_SEND(k->s, veri + yazilan, (int)(n - yazilan), 0);
        if (r == SOCKET_ERROR) return -1;
#else
        /* [D-1083] Karşı taraf kapattıysa SIGPIPE süreci tanısız öldürüyordu; sözleşme -1'dir. */
        ssize_t r = KDL_SEND(k->s, veri + yazilan, n - yazilan, MSG_NOSIGNAL);
        if (r < 0) return -1;
#endif
        if (r == 0) return -1;
        yazilan += (size_t)r;
    }
    return (int32_t)yazilan;
}
#endif
int32_t kdl_soket_gonder(uint64_t h, const char *veri) {
#ifdef KDL_SOKET_VAR
    KdlYuva *y;
    int32_t r;
    if (!h) return -1;
    y = kdl_yuva_gir(h, KDL_TUT_SOKET);   /* [D-1206] önce tutamaç, sonra argüman */
    r = veri ? kdl_soket_gonder_k((KdlSoket *)y->nesne, veri) : -1;
    kdl_yuva_cik(y);
    return r;
#else
    (void)h; (void)veri;
    return -1;
#endif
}

#ifdef KDL_SOKET_VAR
static const char *kdl_soket_al_k(KdlBolge *kdl_b, KdlSoket *k, int32_t azami) {
    char *buf;
    if (azami > 1048576) azami = 1048576;   /* 1 MiB tavan */
    buf = (char *)kdl_bolge_ayir(kdl_b, (size_t)azami + 1);
    if (!buf) return NULL;
    kdl_soket_zaman_asti_bayrak = 0;   /* [D-470] her okumada sifirla */
#ifdef KDL_SOKET_WIN
    {
        int r = KDL_RECV(k->s, buf, azami, 0);
        if (r == SOCKET_ERROR) {
            /* [D-470] ZAMAN ASIMI ile GERCEK HATA ayrilmali. Ayirmadan
             * ikisi de "okuma basarisiz" gorunurdu ve cagiran yeniden mi
             * denemeli yoksa baglantiyi mi birakmali BILEMEZDI. */
            if (kdl_p_wsalasterr() == WSAETIMEDOUT) kdl_soket_zaman_asti_bayrak = 1;
            return NULL;
        }
        buf[r] = '\0';
    }
#else
    {
        ssize_t r = KDL_RECV(k->s, buf, (size_t)azami, 0);
        if (r < 0) {
            if (errno == EAGAIN || errno == EWOULDBLOCK)
                kdl_soket_zaman_asti_bayrak = 1;
            return NULL;
        }
        buf[r] = '\0';
    }
#endif
    /* r == 0 -> karsi taraf kapatti; BOS DIZGI doner (NULL'dan AYRI).
     * ⚠ metin NUL-sonlandirmalidir (D-458): gomulu NUL iceren ikili veri
     * KIRPILIR. V1 bilincli olarak METIN protokolleri icindir. */
    return buf;
}
#endif
static const char *kdl_soket_al_b(KdlBolge *kdl_b, uint64_t h, int32_t azami) {
#ifdef KDL_SOKET_VAR
    KdlYuva *y;
    const char *r;
    if (!h) return NULL;
    y = kdl_yuva_gir(h, KDL_TUT_SOKET);
    r = azami > 0 ? kdl_soket_al_k(kdl_b, (KdlSoket *)y->nesne, azami) : NULL;
    kdl_yuva_cik(y);
    return r;
#else
    (void)kdl_b; (void)h; (void)azami;
    return NULL;
#endif
}
/* [D-833] E4k-A2a: tahsis bolgesi parametreli govde (_b); eski ad kuresel bolgeyle, _r verilen
 * bolgeyle (--tahliye: cagiranin %rho'su). */
const char *kdl_soket_al(uint64_t h, int32_t azami) { return kdl_soket_al_b(kdl_global_bolge_al(), h, azami); }
const char *kdl_soket_al_r(KdlBolge *rho, uint64_t h, int32_t azami) { return kdl_soket_al_b(rho ? rho : kdl_global_bolge_al(), h, azami); }

int32_t kdl_soket_kapat(uint64_t h) {
#ifdef KDL_SOKET_VAR
    KdlSoket *k;
    if (!h) return -1;
    k = (KdlSoket *)kdl_yuva_kapat(h, KDL_TUT_SOKET);
    KDL_KAPAT_SOKET(k->s);
    free(k);
    return 0;
#else
    (void)h;
    return -1;
#endif
}

int32_t kdl_soket_gecerli(uint64_t h) { return kdl_yuva_acik(h, KDL_TUT_SOKET); }

/* ============================================================================
 * [D-458] Unicode KOD NOKTASI -> metin (UTF-8).
 *
 * NEDEN HAM BAYT DEGIL KOD NOKTASI: `metin`in GECERLI UTF-8 olma degismezi
 * korunmalidir. Ham bir bayt->metin primitifi kullaniciya gecersiz dizgi kurma
 * imkani verirdi (0x80-0xFF tek basina gecerli UTF-8 degildir) -- dilin "yanlis
 * olan yazilamaz" durusuna aykiri bir foot-gun. UTF-16 VEKIL CIFTLERI cagiranda
 * (stdlib/json.kem) saf KEMGU aritmetigiyle birlestirilir; bu yerlesik yalnizca
 * TEK bir kod noktasini kodlar.
 *
 * Kodlama mantigi YENI DEGIL: `kdl_yazdir_karakter` ayni 4 arali kodlayiciyi
 * zaten iceriyordu ama stdout'a YAZIYORDU (D-450'nin deseni: algoritma vardi,
 * cikisi tampona almak gerekti).
 *
 * GECERLILIK AYRI YUKLEMDE (`kdl_kod_gecerli`, D-449 deseni): gecersiz kod icin
 * bos dizgi donmek TEK BASINA sessiz olurdu; cagiran once soruP acik hata
 * uretebilsin diye yuklem disa verilir.
 *
 * ⚠ KOD 0 (NUL) GECERSIZ SAYILIR -- ve bu OLCULMUS bir karardir, keyfi degil:
 * KEMGU `metin`i NUL-SONLANDIRMALI C dizgisidir (`kdl_metin_uzunluk` -> strlen,
 * `kdl_metin_birlestir` -> strlen). Yani GOMULU NUL TEMSIL EDILEMEZ; gecerli
 * saysaydik `\x00` SESSIZCE DUSERDI. Loud > silent: cagiran acik hata versin.
 * ========================================================================= */
int32_t kdl_kod_gecerli(int32_t kod) {
    uint32_t c = (uint32_t)kod;
    if (kod <= 0) return 0;               /* 0 = temsil edilemez (yukaridaki not) */
    if (c > 0x10FFFFu) return 0;          /* Unicode ust siniri */
    if (c >= 0xD800u && c <= 0xDFFFu) return 0;   /* yalniz vekil (lone surrogate) */
    return 1;
}

static const char *kdl_kod_metin_b(KdlBolge *kdl_b, int32_t kod) {
    char *out = (char *)kdl_bolge_ayir(kdl_b, 8);
    unsigned char *b;
    uint32_t c = (uint32_t)kod;
    int n = 0;
    if (!out) return "";
    b = (unsigned char *)out;
    if (!kdl_kod_gecerli(kod)) { out[0] = 0; return out; }
    if (c < 0x80u) {
        b[n++] = (unsigned char)c;
    } else if (c < 0x800u) {
        b[n++] = (unsigned char)(0xC0u | (c >> 6));
        b[n++] = (unsigned char)(0x80u | (c & 0x3Fu));
    } else if (c < 0x10000u) {
        b[n++] = (unsigned char)(0xE0u | (c >> 12));
        b[n++] = (unsigned char)(0x80u | ((c >> 6) & 0x3Fu));
        b[n++] = (unsigned char)(0x80u | (c & 0x3Fu));
    } else {
        b[n++] = (unsigned char)(0xF0u | (c >> 18));
        b[n++] = (unsigned char)(0x80u | ((c >> 12) & 0x3Fu));
        b[n++] = (unsigned char)(0x80u | ((c >> 6) & 0x3Fu));
        b[n++] = (unsigned char)(0x80u | (c & 0x3Fu));
    }
    b[n] = 0;
    return out;
}
/* [D-833] E4k-A2a: tahsis bolgesi parametreli govde (_b); eski ad kuresel bolgeyle, _r verilen
 * bolgeyle (--tahliye: cagiranin %rho'su). */
const char *kdl_kod_metin(int32_t kod) { return kdl_kod_metin_b(kdl_global_bolge_al(), kod); }
const char *kdl_kod_metin_r(KdlBolge *rho, int32_t kod) { return kdl_kod_metin_b(rho ? rho : kdl_global_bolge_al(), kod); }

/* ============================================================================
 * [D-457] kesirli64 -> metin. LOCALE BAGIMSIZ + GIDIS-DONUS (round-trip) tam.
 *
 * NEDEN "%g" YETMEZ (mevcut kdl_ondalik_bicimle onu kullanir): "%g" ALTI
 * anlamli basamak verir -> 3.14159265358979 "3.14159" olur. Bu bir bicimleme
 * tercihi degil VERI KAYBIDIR; JSON yazicisi icin kabul edilemez.
 *
 * KISA GIDIS-DONUS: %.15g / %.16g / %.17g sirayla denenir, strtod ile GERI
 * OKUNUP bit-esitligi dogrulanir; ilk tutan kullanilir. Boylece hem en kisa
 * hem KAYIPSIZ gosterim cikar (0.1 -> "0.1", 1/3 -> tam 17 basamak).
 *
 * LOCALE: bu depoda hicbir yerde setlocale CAGRILMIYOR (olculdu) -> C
 * programlari varsayilan "C" locale'dedir ve "%g" zaten NOKTA uretir. Yine de
 * localeconv() ile gercek ayirac OKUNUP '.' ile degistirilir: runtime baska
 * bir programa gomulup o program setlocale(LC_ALL,"tr_TR") cagirirsa VIRGUL
 * uretilirdi ve JSON ciktisi SESSIZCE bozulurdu. Varsayima degil olcume dayan.
 *
 * inf/nan: "inf" / "-inf" / "nan" dizgileri uretilir. JSON'da bu degerler YOK;
 * cagiran (json yazicisi) bunlari reddetmelidir -- burada sessizce "0" uretmek
 * yanlis veriyi gecerli gostermek olurdu.
 * ========================================================================= */
static const char *kdl_kesirli_metin_b(KdlBolge *kdl_b, double d) {
    char *out = (char *)kdl_bolge_ayir(kdl_b, 40);
    if (!out) return "0";
    if (d != 0.0 && d >= -999999999.0 && d <= 999999999.0 && (double)(int64_t)d == d) {
        kdl_kisa_yaz(out, (int64_t)d, d < 0.0);
        return out;
    }
    if (d != d) { memcpy(out, "nan", 4); return out; }
    if (d > 1.7976931348623157e308) { memcpy(out, "inf", 4); return out; }
    if (d < -1.7976931348623157e308) { memcpy(out, "-inf", 5); return out; }
    {
        int p;
        for (p = 15; p <= 17; p++) {
            snprintf(out, 40, "%.*g", p, d);
            if (strtod(out, NULL) == d) break;
        }
    }
    {   /* Ondalik ayiraci NE OLURSA OLSUN '.' yap (yukaridaki gerekce). */
        const char *ay = localeconv()->decimal_point;
        if (ay && ay[0] && ay[0] != '.') {
            char *q = strchr(out, ay[0]);
            if (q) *q = '.';
        }
    }
    return out;
}
/* [D-833] E4k-A2a: tahsis bolgesi parametreli govde (_b); eski ad kuresel bolgeyle, _r verilen
 * bolgeyle (--tahliye: cagiranin %rho'su). */
const char *kdl_kesirli_metin(double d) { return kdl_kesirli_metin_b(kdl_global_bolge_al(), d); }
const char *kdl_kesirli_metin_r(KdlBolge *rho, double d) { return kdl_kesirli_metin_b(rho ? rho : kdl_global_bolge_al(), d); }

/* === J2: Genisletilmis metin primitifleri (Madde A) ===
 *
 * UTF-8 farkindali; ASCII subset icin O(n) char-by-char islem.
 * Tum doner metinler heap'te (su an leak OK, region API ileride). */

/* metin_kes: substring [baslangic, baslangic+uzunluk).
 * Byte-indeksli (UTF-8 multi-byte sequence kirilabilir; v1 ASCII guvenli). */
static const char *kdl_metin_kes_b(KdlBolge *kdl_b, const char *s, int32_t baslangic, int32_t uzunluk) {
    if (!s) return NULL;
    if (baslangic < 0) baslangic = 0;
    int32_t n;
    if (uzunluk >= 0 && uzunluk <= INT32_MAX - baslangic) {
        /* Kesitin bitiminden sonraki uzunluk kırpmayı etkilemez. */
        size_t son = (size_t)baslangic + (size_t)uzunluk;
        const char *sifir = memchr(s, 0, son);
        n = sifir ? (int32_t)(sifir - s) : (int32_t)son;
    } else {
        n = (int32_t)strlen(s);
    }
    if (baslangic > n) baslangic = n;
    int32_t kalan = n - baslangic;
    if (uzunluk < 0 || uzunluk > kalan) uzunluk = kalan;
    char *r = (char *)kdl_bolge_ayir(kdl_b, (size_t)uzunluk + 1);  /* V2-F4.1: sızan → bölge */
    if (!r) return NULL;
    memcpy(r, s + baslangic, (size_t)uzunluk);
    r[uzunluk] = '\0';
    return r;
}
/* [D-833] E4k-A2a: tahsis bolgesi parametreli govde (_b); eski ad kuresel bolgeyle, _r verilen
 * bolgeyle (--tahliye: cagiranin %rho'su). */
const char *kdl_metin_kes(const char *s, int32_t baslangic, int32_t uzunluk) { return kdl_metin_kes_b(kdl_global_bolge_al(), s, baslangic, uzunluk); }
const char *kdl_metin_kes_r(KdlBolge *rho, const char *s, int32_t baslangic, int32_t uzunluk) { return kdl_metin_kes_b(rho ? rho : kdl_global_bolge_al(), s, baslangic, uzunluk); }

/* İki baytlık harfin eşinin ikinci baytı (0: eşi yok). C3: ç ö ü ve â î û gibi harfler, 0x20 uzaklıkta
 * (× ve ÷ harf değildir); C4: ğ/Ğ, C5: ş/Ş. */
static unsigned char kdl_harf_esi(unsigned char bas, unsigned char c, int buyuk) {
    if (bas == 0xC3) {
        if (buyuk) return (c >= 0xA0 && c <= 0xBE && c != 0xB7) ? (unsigned char)(c - 0x20) : 0;
        return (c >= 0x80 && c <= 0x9E && c != 0x97) ? (unsigned char)(c + 0x20) : 0;
    }
    if (bas == 0xC4 || bas == 0xC5) {
        if (buyuk) return c == 0x9F ? 0x9E : 0;
        return c == 0x9E ? 0x9F : 0;
    }
    return 0;
}
/* ASCII + Turkce I/i — KEMGU felsefesi: I -> ı, İ -> i.
 * UTF-8: I (0x49) -> ı (0xC4 0xB1), İ (0xC4 0xB0) -> i (0x69). */
static const char *kdl_metin_kucuk_b(KdlBolge *kdl_b, const char *s) {
    if (!s) return NULL;
    size_t n = strlen(s);
    /* Worst case her ASCII 'I' -> ı (1->2 byte) */
    char *r = (char *)kdl_bolge_ayir(kdl_b, n * 2 + 1);  /* V2-F4.1: sızan → bölge */
    if (!r) return NULL;
    size_t w = 0;
    for (size_t i = 0; i < n; i++) {
        unsigned char c = (unsigned char)s[i];
        if (c == 'I') {
            r[w++] = (char)0xC4;
            r[w++] = (char)0xB1;            /* ı */
        } else if (c == 0xC4 && i + 1 < n && (unsigned char)s[i+1] == 0xB0) {
            r[w++] = 'i';                    /* İ -> i */
            i++;
        } else if (i + 1 < n && kdl_harf_esi(c, (unsigned char)s[i+1], 0)) {
            r[w++] = (char)c;
            r[w++] = (char)kdl_harf_esi(c, (unsigned char)s[++i], 0);
        } else if (c >= 'A' && c <= 'Z') {
            r[w++] = (char)(c + 32);
        } else {
            r[w++] = (char)c;
        }
    }
    r[kdl_metin_boyu(w)] = '\0';
    return r;
}
/* [D-833] E4k-A2a: tahsis bolgesi parametreli govde (_b); eski ad kuresel bolgeyle, _r verilen
 * bolgeyle (--tahliye: cagiranin %rho'su). */
const char *kdl_metin_kucuk(const char *s) { return kdl_metin_kucuk_b(kdl_global_bolge_al(), s); }
const char *kdl_metin_kucuk_r(KdlBolge *rho, const char *s) { return kdl_metin_kucuk_b(rho ? rho : kdl_global_bolge_al(), s); }

/* ASCII + Turkce: i -> İ, ı -> I. */
static const char *kdl_metin_buyuk_b(KdlBolge *kdl_b, const char *s) {
    if (!s) return NULL;
    size_t n = strlen(s);
    char *r = (char *)kdl_bolge_ayir(kdl_b, n * 2 + 1);  /* V2-F4.1: sızan → bölge */
    if (!r) return NULL;
    size_t w = 0;
    for (size_t i = 0; i < n; i++) {
        unsigned char c = (unsigned char)s[i];
        if (c == 'i') {
            r[w++] = (char)0xC4;
            r[w++] = (char)0xB0;            /* İ */
        } else if (c == 0xC4 && i + 1 < n && (unsigned char)s[i+1] == 0xB1) {
            r[w++] = 'I';                    /* ı -> I */
            i++;
        } else if (i + 1 < n && kdl_harf_esi(c, (unsigned char)s[i+1], 1)) {
            r[w++] = (char)c;
            r[w++] = (char)kdl_harf_esi(c, (unsigned char)s[++i], 1);
        } else if (c >= 'a' && c <= 'z') {
            r[w++] = (char)(c - 32);
        } else {
            r[w++] = (char)c;
        }
    }
    r[kdl_metin_boyu(w)] = '\0';
    return r;
}
/* [D-833] E4k-A2a: tahsis bolgesi parametreli govde (_b); eski ad kuresel bolgeyle, _r verilen
 * bolgeyle (--tahliye: cagiranin %rho'su). */
const char *kdl_metin_buyuk(const char *s) { return kdl_metin_buyuk_b(kdl_global_bolge_al(), s); }
const char *kdl_metin_buyuk_r(KdlBolge *rho, const char *s) { return kdl_metin_buyuk_b(rho ? rho : kdl_global_bolge_al(), s); }

/* === Adim 2: Turkce-aware aliaslari + ASCII-only ek versiyon === */

/* metin_kucuk_tr: I/İ Turkce-aware kucuk (kdl_metin_kucuk ile ayni).
 * Explicit isim — kullanici niyetini netlestirmek icin. */
const char *kdl_metin_kucuk_tr(const char *s) {
    return kdl_metin_kucuk(s);
}
const char *kdl_metin_kucuk_tr_r(KdlBolge *rho, const char *s) { return kdl_metin_kucuk_r(rho, s); }   /* [D-833] */

/* metin_buyuk_tr: i/ı Turkce-aware buyuk (kdl_metin_buyuk ile ayni). */
const char *kdl_metin_buyuk_tr(const char *s) {
    return kdl_metin_buyuk(s);
}
const char *kdl_metin_buyuk_tr_r(KdlBolge *rho, const char *s) { return kdl_metin_buyuk_r(rho, s); }   /* [D-833] */

/* metin_kucuk_ascii: SAF ASCII A-Z -> a-z. Turkce karakterler degismeden
 * kalir (geri uyumluluk ihtiyaci icin). */
static const char *kdl_metin_kucuk_ascii_b(KdlBolge *kdl_b, const char *s) {
    if (!s) return NULL;
    size_t n = strlen(s);
    char *r = (char *)kdl_bolge_ayir(kdl_b, n + 1);  /* V2-F4.1: sızan → bölge */
    if (!r) return NULL;
    for (size_t i = 0; i < n; i++) {
        char c = s[i];
        r[i] = (c >= 'A' && c <= 'Z') ? (char)(c + 32) : c;
    }
    r[n] = '\0';
    return r;
}
/* [D-833] E4k-A2a: tahsis bolgesi parametreli govde (_b); eski ad kuresel bolgeyle, _r verilen
 * bolgeyle (--tahliye: cagiranin %rho'su). */
const char *kdl_metin_kucuk_ascii(const char *s) { return kdl_metin_kucuk_ascii_b(kdl_global_bolge_al(), s); }
const char *kdl_metin_kucuk_ascii_r(KdlBolge *rho, const char *s) { return kdl_metin_kucuk_ascii_b(rho ? rho : kdl_global_bolge_al(), s); }

/* metin_buyuk_ascii: SAF ASCII a-z -> A-Z. */
static const char *kdl_metin_buyuk_ascii_b(KdlBolge *kdl_b, const char *s) {
    if (!s) return NULL;
    size_t n = strlen(s);
    char *r = (char *)kdl_bolge_ayir(kdl_b, n + 1);  /* V2-F4.1: sızan → bölge */
    if (!r) return NULL;
    for (size_t i = 0; i < n; i++) {
        char c = s[i];
        r[i] = (c >= 'a' && c <= 'z') ? (char)(c - 32) : c;
    }
    r[n] = '\0';
    return r;
}
/* [D-833] E4k-A2a: tahsis bolgesi parametreli govde (_b); eski ad kuresel bolgeyle, _r verilen
 * bolgeyle (--tahliye: cagiranin %rho'su). */
const char *kdl_metin_buyuk_ascii(const char *s) { return kdl_metin_buyuk_ascii_b(kdl_global_bolge_al(), s); }
const char *kdl_metin_buyuk_ascii_r(KdlBolge *rho, const char *s) { return kdl_metin_buyuk_ascii_b(rho ? rho : kdl_global_bolge_al(), s); }

/* metin_icerir: haystack icinde needle var mi (substring) */
_Bool kdl_metin_icerir(const char *haystack, const char *needle) {
    if (!haystack || !needle) return 0;
    return strstr(haystack, needle) != NULL;
}

/* metin_baslar: s prefix ile basliyor mu */
_Bool kdl_metin_baslar(const char *s, const char *prefix) {
    if (!s || !prefix) return 0;
    size_t ns = strlen(s), np = strlen(prefix);
    if (np > ns) return 0;
    return memcmp(s, prefix, np) == 0;
}

/* metin_biter: s suffix ile bitiyor mu */
_Bool kdl_metin_biter(const char *s, const char *suffix) {
    if (!s || !suffix) return 0;
    size_t ns = strlen(s), nb = strlen(suffix);
    if (nb > ns) return 0;
    return memcmp(s + (ns - nb), suffix, nb) == 0;
}

/* metin_kirp: bastaki ve sondaki ASCII whitespace'i temizle (\t \n \r ' ') */
static const char *kdl_metin_kirp_b(KdlBolge *kdl_b, const char *s) {
    if (!s) return NULL;
    const char *bas = s;
    while (*bas == ' ' || *bas == '\t' || *bas == '\n' || *bas == '\r') bas++;
    const char *son = s + strlen(s);
    while (son > bas && (son[-1] == ' ' || son[-1] == '\t' ||
                          son[-1] == '\n' || son[-1] == '\r')) son--;
    size_t n = (size_t)(son - bas);
    char *r = (char *)kdl_bolge_ayir(kdl_b, n + 1);  /* V2-F4.1: sızan → bölge */
    if (!r) return NULL;
    memcpy(r, bas, n);
    r[n] = '\0';
    return r;
}
/* [D-833] E4k-A2a: tahsis bolgesi parametreli govde (_b); eski ad kuresel bolgeyle, _r verilen
 * bolgeyle (--tahliye: cagiranin %rho'su). */
const char *kdl_metin_kirp(const char *s) { return kdl_metin_kirp_b(kdl_global_bolge_al(), s); }
const char *kdl_metin_kirp_r(KdlBolge *rho, const char *s) { return kdl_metin_kirp_b(rho ? rho : kdl_global_bolge_al(), s); }

/* metin_yer_degistir: s icindeki tum eski_p alt-metinlerini yeni_p ile degistir.
 * eski_p bos string ise s'in kopyasini doner. */
static const char *kdl_metin_yer_degistir_b(KdlBolge *kdl_b, const char *s, const char *eski_p, const char *yeni_p) {
    if (!s) return NULL;
    if (!eski_p) eski_p = "";
    if (!yeni_p) yeni_p = "";
    size_t ns = strlen(s);
    size_t ne = strlen(eski_p);
    size_t ny = strlen(yeni_p);
    if (ne == 0) {
        char *r = (char *)kdl_bolge_ayir(kdl_b, ns + 1);  /* V2-F4.1: sızan → bölge */
        if (!r) return NULL;
        memcpy(r, s, ns + 1);
        return r;
    }
    /* Once eski_p sayisini bul */
    size_t sayi = 0;
    const char *p = s;
    while ((p = strstr(p, eski_p))) { sayi++; p += ne; }
    /* Yeni boyut: ns + sayi*(ny - ne) (sayisiz, isaretli aritmetik) */
    size_t nr = (ny >= ne)
              ? ns + sayi * (ny - ne)
              : ns - sayi * (ne - ny);
    char *r = (char *)kdl_bolge_ayir(kdl_b, kdl_metin_boyu(nr) + 1);  /* V2-F4.1: sızan → bölge */
    if (!r) return NULL;
    char *dst = r;
    const char *src = s;
    while (1) {
        const char *bul = strstr(src, eski_p);
        if (!bul) {
            size_t kalan = strlen(src);
            memcpy(dst, src, kalan + 1);
            break;
        }
        size_t blen = (size_t)(bul - src);
        memcpy(dst, src, blen);
        dst += blen;
        memcpy(dst, yeni_p, ny);
        dst += ny;
        src = bul + ne;
    }
    return r;
}
/* [D-833] E4k-A2a: tahsis bolgesi parametreli govde (_b); eski ad kuresel bolgeyle, _r verilen
 * bolgeyle (--tahliye: cagiranin %rho'su). */
const char *kdl_metin_yer_degistir(const char *s, const char *eski_p, const char *yeni_p) { return kdl_metin_yer_degistir_b(kdl_global_bolge_al(), s, eski_p, yeni_p); }
const char *kdl_metin_yer_degistir_r(KdlBolge *rho, const char *s, const char *eski_p, const char *yeni_p) { return kdl_metin_yer_degistir_b(rho ? rho : kdl_global_bolge_al(), s, eski_p, yeni_p); }

/* === I: Dinamik Dizi (heap) — PAYLAŞIMLI implementasyon kdl_dizi.inc'te ===
 *
 * KdlDizi + kdl_dizi_* (büyüme + sınır-kontrollü erişim) artık tek-kaynak
 * `kdl_dizi.inc` dosyasında; host (burada) ve bare-metal (kdl_bare_heap.c)
 * onu include eder. Bu TU'nun sağladığı bağımlılıklar (include'tan ÖNCE):
 * memcpy (<string.h>, yukarıda), kdl_global_bolge_al (yukarıda), kdl_bolge_ayir
 * (kdl_bolge.h), ve kdl_panik (hemen aşağıda — panik seam'i).
 *
 * Dizi sınır-güvenliği (D-069): OOB → temiz PANIC, asla segfault/sessiz-0.
 * Host kdl_panik: stderr + abort() (rc=134). Bare-metal eşi kdl_bare_heap.c
 * (→ kdl_panik_dur, UART+halt). kdl_panik codegen inline-OOB (src/llvm.c)
 * tarafından da çağrılır → evrensel panik girişi.
 */
/* [D-1365] abort() stdio tamponunu bosaltmaz: boruya ya da dosyaya giden cikti panikte kayboluyordu (cekirdekte UART
 * tamponsuz, orada gorunuyordu). Kilidi baska is parcacigi tutuyorsa beklenmez: panik asili kalmamali. */
static void kdl_panik_bosalt(void) {
#ifdef _WIN32
    fflush(stdout);
#else
    if (ftrylockfile(stdout) == 0) { fflush(stdout); funlockfile(stdout); }
#endif
}

__attribute__((noreturn)) void kdl_panik(const char *mesaj) {
    kdl_panik_bosalt();
    fprintf(stderr, "PANIK: %s\n", mesaj ? mesaj : "(bilinmiyor)");
    fflush(stderr);
    abort();
}

/* =========================================================================
 * [D-713] os_rastgele() -> dtam64 -- ISLETIM SISTEMI ENTROPI KAYNAGI.
 * Kriptografik amacli 64 bit. Kaynak: Linux/Unix `/dev/urandom` (cekirdek
 * CSPRNG'i; tohumlandiktan sonra bloklamaz), Windows `BCryptGenRandom`
 * (BCRYPT_USE_SYSTEM_PREFERRED_RNG).
 *
 * BASARISIZLIK = PANIK, sessiz 0 DEGIL. Kripto rastgeleligi icin "0 don ve
 * devam et" en tehlikeli yoldur: anahtar/nonce tahmin edilebilir olur ve
 * hicbir sey bunu gostermez. Dizi siniri (D-069), sifira bolme (D-502) ile
 * ayni politika. Kismi okuma da basarisizliktir (8 bayttan az = panik).
 *
 * bcrypt CALISMA-ZAMANINDA yuklenir (D-466'nin Winsock ilkesi): yeni bir
 * yetenek, onu KULLANMAYAN programlarin baglama sozlesmesini DEGISTIRMEMELI.
 * Kaynak olarak getrandom(2) yerine /dev/urandom: kati `-std=c11` +
 * _POSIX_C_SOURCE altinda getrandom bildirimi GIZLIDIR (D-474 sinifi),
 * /dev/urandom ise yalniz stdio ister.
 * ========================================================================= */
#ifdef _WIN32
typedef long (__stdcall *KdlFnBCryptGenRandom)(void *, unsigned char *,
                                               unsigned long, unsigned long);
#endif
/* `b`ye n rastgele bayt yazar ya da panikler; cagiran basarisizligi atlayamaz. */
static void kdl_os_rastgele_doldur(unsigned char *b, int32_t n) {
#ifdef _WIN32
    static KdlFnBCryptGenRandom fn = NULL;
    if (!fn) {
        HMODULE m = LoadLibraryA("bcrypt.dll");
        if (m) fn = (KdlFnBCryptGenRandom)(void (*)(void))GetProcAddress(m, "BCryptGenRandom");
    }
    if (!fn || fn(NULL, b, (unsigned long)n, 0x00000002UL /* SYSTEM_PREFERRED_RNG */) != 0)
        kdl_panik("os_rastgele: BCryptGenRandom basarisiz");
#else
    FILE *f = fopen("/dev/urandom", "rb");
    size_t okunan;
    if (!f) kdl_panik("os_rastgele: /dev/urandom acilamadi");
    okunan = fread(b, 1, (size_t)n, f);
    fclose(f);
    if (okunan != (size_t)n) kdl_panik("os_rastgele: /dev/urandom kisa okuma");
#endif
}
uint64_t kdl_os_rastgele(void) {
    unsigned char b[8];
    uint64_t v = 0;
    int i;
    kdl_os_rastgele_doldur(b, 8);
    for (i = 0; i < 8; i++) v |= (uint64_t)b[i] << (8 * i);
    return v;
}

/* [D-838] E4k-A3a: --tahliye döngüsü açılınca 1 (derleyici üretir); elle kurulmuş (bolge = 0) başlık küresel bölgeden büyür.
 * [D-1786] Atomik: her görev kendi döngüsüne girerken yazar. Yalnız 0'dan 1'e döner; arkasında yayımlanan veri yok, sıra gerekmez. */
static KDL_SAYAC_T kdl_tahliye_acik = 0;
#define kdl_tahliye_etkin (atomic_load_explicit(&kdl_tahliye_acik, memory_order_relaxed) != 0)
void kdl_tahliye_etkinlestir(void) { if (!kdl_tahliye_etkin) atomic_store_explicit(&kdl_tahliye_acik, 1, memory_order_relaxed); }
#define KDL_TAHLIYE_ETKIN_VAR 1
#include "kdl_dizi.inc"

/* === B2: Concurrency minimal API ===
 *
 * Bu surumde sequential stub'lar (KEMGU programları thread spawn API'sini
 * kullanabilir; runtime suanlik aynı thread'te çalıştırır). Gerçek thread
 * (Windows CreateThread / pthread) ileri surumde — region sistemi
 * R-GÖREV / R-BİRLEŞTİR / R-KANAL aksiyomlari hazirdir.
 *
 * Kanal: basit FIFO queue. Thread-safe degil (sequential).
 */

/* === Katman 2 / DRF V1: gorev kapanis (closure) imzalari ===
 * Codegen'in urettigi lifted lambda ρ-ABI'sine (V2-F4.2a) birebir uyar:
 *   env == NULL -> bare   : i32 @lambda_N(ptr %rho)
 *   env != NULL -> closure: i32 @lambda_N(ptr %rho, ptr %env)
 * IKI AYRI alan (tek void* + cast DEGIL): object->fn-ptr donusumu -Wpedantic,
 * fn-ptr->fn-ptr donusumu ise -Wcast-function-type uyarisi verir (ikisi de
 * olcüldü). Codegen ayni `ptr`yi her iki parametreye de gecer; her isaretci
 * YALNIZ kendi gercek tipiyle cagrildigi icin ne uyari ne UB olusur. */
/* D-294: dönüş int32_t -> int64_t (T genişletme).
 * Neden: `görev<metin>` gibi işaretçi taşıyan T'lerde i32 taşıma işaretçiyi
 * kırpardı. i64 taşıma HER İKİ yönü de doğru kılar:
 *   - i32 dönen lambda int64 olarak çağrılınca üst 32 bit ÇÖP olur; codegen
 *     birleştir sonucunu T'ye TRUNC ettiği için değer doğru kalır.
 *   - ptr dönen lambda -> tam işaretçi (x0/rax 64-bit).
 * KESİRLİ T DESTEKLENMEZ (tip kontrolünde reddedilir): float dönüş v0/xmm0'da
 * gelir, buradaki tamsayı-dönüşlü çağrı x0/rax okur -> SESSİZ çöp. Reddetmek
 * yerine bitcast'lamak hata modunu loud->silent'a çevirirdi. */
typedef int64_t (*KdlGorevBare)(void *rho);
typedef int64_t (*KdlGorevKapanis)(void *rho, void *env);

typedef struct {
    int64_t result;
    int done;
    int32_t (*f)(void);     /* gorev islevi (eski kdl_gorev_basla_i32 yolu) */
    /* Katman 2 yolu (kdl_gorev_basla_kapanis) — f==NULL iken kullanilir */
    KdlGorevBare fn_bare;
    KdlGorevKapanis fn_kapanis;
    void *env;
    /* R-GÖREV: ρ_sahip(t_yeni) — gorevin KENDI bolgesi (S2: yaratildiginda
     * gorev sahiplenir). Gorev govdesindeki tahsisler buraya gider. */
    KdlBolge *rho;
    /* D-309: ρ_sahip join'de serbest birakilabilir mi? Codegen'in POZITIF
     * hapsedilme (confinement) kanitinin sonucu (gorev_rho_confined).
     * 0 = kanit YOK -> sizdir (eski guvenli davranis). Runtime BU BAYRAGA
     * GUVENIR; kaniti codegen uretir (bkz. llvm.c D-309 blogu).
     * [D-1333] Bit 0: rho; bit 1: env malloc'ludur ve YALNIZ bu gorevindir
     * (literal kapanis) -> birlestirmede free. */
    int32_t rho_serbest;
#ifdef KDL_THREAD_WIN
    HANDLE handle;
#endif
#ifdef KDL_THREAD_POSIX
    pthread_t thr;
    int thr_valid;
#endif
} KdlGorev;

/* Gorev govdesi — her iki baslatma yolunun ortak cekirdegi. */
static void kdl_gorev_govde(KdlGorev *g) {
    kdl_bolge_sahiplen(g->rho);   /* [D-1785] bölgeyi başlatan açtı; bundan sonra yalnız görev ayırır */
    if (g->fn_bare || g->fn_kapanis) {
        if (g->env) g->result = g->fn_kapanis(g->rho, g->env);
        else        g->result = g->fn_bare(g->rho);
    } else {
        g->result = g->f ? g->f() : 0;
    }
    kdl_bolge_sahipsiz(g->rho);   /* yuvası başka göreve geçebilir; bölge birleştirenindir */
    g->done = 1;
}

#ifdef KDL_THREAD_WIN
static DWORD WINAPI kdl_gorev_thread_main(LPVOID param) {
    kdl_gorev_govde((KdlGorev *)param);
    kdl_bolge_ip_bitti();   /* [D-1009] */
    return 0;
}
#endif
#ifdef KDL_THREAD_POSIX
static void *kdl_gorev_thread_posix(void *param) {
    kdl_gorev_govde((KdlGorev *)param);
    kdl_bolge_ip_bitti();   /* [D-1009] */
    return NULL;
}
#endif

/* === Gercek-thread tanigi (kdl_bolge_*_sayisi deseni) ===
 * D-296: `kdl_gorev_sirali_sayisi` artik DAIMA 0 olmali — sirali fallback
 * kaldirildi (asagiya bak). Sayac INVARYANT TANIGI olarak korunuyor: sifirdan
 * farkli okunmasi, fallback'in bir sekilde geri gelmis oldugunu gosterir. */
KDL_SAYAC_T kdl_gorev_thread_sayisi = 0;   /* gercek thread spawn edildi */
uint64_t kdl_gorev_sirali_sayisi = 0;   /* D-296: DAIMA 0 (fallback kaldirildi) */

/* === Ortak spawn ===
 * D-296: SIRALI FALLBACK KALDIRILDI. Eskiden thread yaratilamazsa gorev
 * cagiran thread'te calistiriliyor ve yorum "gorev semantigi korunur, yalniz
 * paralellik kaybolur" diyordu. Bu YANLISTI:
 *
 *   Korunan yalniz GUVENLIK (safety) idi; CANLILIK (liveness) KAYBOLUYORDU.
 *   Gorev govdesi bloklayan bir kanal islemi yaparsa (bos kanaldan kanal_al ya
 *   da dolu kanala kanal_gonder) KALICI KILITLENME olusur — cunku karsi taraf
 *   (cagiran) henuz calismiyor. OLCULDU (CreateThread -> NULL simulasyonu):
 *     kanal_mesaj.kem  : gercek thread exit=15  | sirali fallback exit=124 (asildi)
 *     tuketici-gorev   : gercek thread exit=42  | sirali fallback exit=124
 *   Ikincisi KAPASITEDEN BAGIMSIZ kilitlenir.
 *
 * Sirali calistirma, bir esZAMANLILIK ilkelinin gecerli bir yedegi DEGILDIR:
 * runtime, govdenin baska bir goreve bloklanip bloklanmayacagini BILEMEZ.
 * Bu yuzden basarisizlik artik GURULTULU (kdl_panik) — projenin "gurultulu >
 * sessiz" ilkesi geregi: acik tanili olum, sessiz asilmadan iyidir.
 *
 * Tetikleyici kaynak tukenmesidir (olculdu: bu makinede ~102374 thread sonrasi
 * ERROR_NO_SYSTEM_RESOURCES) — yani nadirdir ama imkansiz degildir.
 *
 * V2 NOTU: KEMGU felsefesi "cokmezlik" oldugundan, dogru nihai cozum panik
 * DEGIL, `görev_başlat`in `sonuç<görev<T>, Hata>` donmesidir. Bu bir DIL
 * tasarim karari (Mehmet) — o gelene kadar panik, sessiz kilitlenmeden iyidir. */
/* D-30x (Karar 1): spawn artik PANIK ETMEZ — basari/basarisizligi 1/0 olarak
 * DONER. Cagiran (kdl_gorev_basla_*) basarisizlikta NULL doner; codegen bu
 * NULL'i `sonuç<görev<T>, metin>` icinde `hata(...)`ya cevirir. Boylece D-296
 * gerilimi TAMAMEN cozulur: ne sessiz sirali-fallback (kilitlenme) ne panik
 * (cokmezlik ihlali) — basarisizlik dile bir DEGER olarak sunulur. Tetikleyici
 * hala kaynak tukenmesi (~102374 thread sonrasi ERROR_NO_SYSTEM_RESOURCES) ya
 * da thread'siz platform; ikisi de artik gurultulu-ama-cokmez. */
static int kdl_gorev_spawn(KdlGorev *g) {
#ifdef KDL_THREAD_WIN
    g->handle = CreateThread(NULL, 0, kdl_gorev_thread_main, g, 0, NULL);
    if (!g->handle) return 0;
    kdl_gorev_thread_sayisi++;   /* _Atomic (D-1326): `++` bolunmez */
    return 1;
#elif defined(KDL_THREAD_POSIX)
    g->thr_valid = (pthread_create(&g->thr, NULL,
                                    kdl_gorev_thread_posix, g) == 0);
    if (!g->thr_valid) return 0;
    kdl_gorev_thread_sayisi++;   /* _Atomic (D-1326): `++` bolunmez */
    return 1;
#else
    /* Bu derlemede thread YOK (ne Win32 ne POSIX). `görev` bu platformda
     * esZAMANLILIK saglayamaz; sirali calistirmak gorev+kanal programlarini
     * kilitlerdi. Sessizce yanlis calismak yerine basarisizlik DONER. */
    (void)g;
    return 0;
#endif
}

/* islev pointer alir, ya gercek thread spawn ya sequential calistirir */
KdlGorev *kdl_gorev_basla_i32(int32_t (*f)(void)) {
    /* [D-666] calloc: TUM alanlar (bugunku ve SONRADAN eklenecek) sifirla
     * baslar. D-309 `rho_serbest` alanini ekledi ama eski olusturucu
     * guncellenmedi -> `kdl_gorev_birlestir` baslatilmamis alan okuyordu
     * (MemorySanitizer ile olculdu: kdl_runtime.c:1301). Tek satir eklemek
     * yalniz bu ornegi kapatirdi; calloc SINIFI kapatir. */
    KdlGorev *g = (KdlGorev *)calloc(1, sizeof(KdlGorev));
    if (!g) return NULL;
    g->f = f;
    g->fn_bare = NULL; g->fn_kapanis = NULL; g->env = NULL; g->rho = NULL;
    g->result = 0;
    g->done = 0;
    if (!kdl_gorev_spawn(g)) { free(g); return NULL; }
    return g;
}

/* === Katman 2 / R-GÖREV: `görev_başlat(c)` codegen hedefi ===
 * c fat value { ptr fn, ptr env } olarak gelir; codegen fn'i HER IKI tipli
 * parametreye de gecer (bkz. KdlGorevBare/KdlGorevKapanis notu) ve env'i
 * ayrica verir. Donen opak handle = KEMGU'daki `görev<T>` degeri (IR: ptr).
 *
 * S1/S2 (tekil sahiplik + baslangic sahipligi): yeni gorev KENDI ρ_sahip'ini
 * alir; cagiranin ρ'su PAYLASILMAZ. Boylece cagiran ile gorev ayni bolgeye
 * es zamanli erisemez — S1 yapisal olarak korunur (paylasilan-ρ yarisi
 * imkansiz). */
static void gorev_bolge_kucuk(KdlBolge *b);
KdlGorev *kdl_gorev_basla_kapanis(KdlGorevBare fn_bare,
                                  KdlGorevKapanis fn_kapanis,
                                  void *env, int32_t rho_serbest) {
    /* [D-666] calloc: TUM alanlar (bugunku ve SONRADAN eklenecek) sifirla
     * baslar. D-309 `rho_serbest` alanini ekledi ama eski olusturucu
     * guncellenmedi -> `kdl_gorev_birlestir` baslatilmamis alan okuyordu
     * (MemorySanitizer ile olculdu: kdl_runtime.c:1301). Tek satir eklemek
     * yalniz bu ornegi kapatirdi; calloc SINIFI kapatir. */
    KdlGorev *g = (KdlGorev *)calloc(1, sizeof(KdlGorev));
    if (!g) { if (rho_serbest & 2) free(env); return NULL; }
    g->f = NULL;
    g->fn_bare = fn_bare;
    g->fn_kapanis = fn_kapanis;
    g->env = env;
    g->rho_serbest = rho_serbest;   /* D-309: codegen confinement kaniti */
    g->result = 0;
    g->done = 0;
    g->rho = kdl_bolge_olustur();       /* R-GÖREV: ρ_sahip(t_yeni) */
    if (!g->rho) { if (rho_serbest & 2) free(env); free(g); return NULL; }
    if (rho_serbest & 4) gorev_bolge_kucuk(g->rho);   /* [D-1620] birlestirmede katilir: kucuk sonuc 64 KB tutmasin */
    /* D-30x: spawn basarisizsa ρ_sahip'i de serbest birak (henuz gorev yok,
     * confinement sorunu yok — govde hic calismadi) ve NULL don. */
    if (!kdl_gorev_spawn(g)) {
        kdl_bolge_serbest(g->rho);
        if (rho_serbest & 2) free(env);
        free(g);
        return NULL;
    }
    return g;
}

/* === R-BİRLEŞTİR: `görev_birleştir(g)` codegen hedefi ===
 * Gorevin bitisini bekler (join) ve sonucu cagirana tasir.
 *
 * D-309: ρ_sahip artik KOSULLU serbest birakilir. Aksiyom "sonuc ρ_çağıran'a
 * terfi, sahiplenilen DIGER bolgeler serbest" ancak gorev govdesindeki
 * tahsislerin ρ_sahip'e HAPSOLDUGU (confinement) KANITLANIRSA uygulanabilir:
 * govde ρ_sahip'ten bir isaretciyi disari verirse (donus / kanal) isaretci
 * gorevi asar -> serbest birakmak UAF olur (ADVERSARIAL OLCULDU: kanal
 * uzerinden dizi gonderip join sonrasi okumak canli bir kacis yoludur).
 * Kaniti CODEGEN uretir (llvm.c gorev_rho_confined, POZITIF: kanitlanamayan
 * = DENY) ve spawn'da `rho_serbest` bayragiyla buraya tasir. Bayrak 0 iken
 * eski davranis (sizdir) aynen korunur. kdl_bolge_bakiye() ikisini de
 * durustce raporlar. */
static void gorev_bolge_dolu(KdlBolge *b);
static int64_t gorev_bekle(KdlGorev *g) {
    /* D-296: eskiden `if (!g) return 0;` idi — SESSIZ YANLIS CEVAP. Cagiran
     * gorevin sonucunu ister; donen 0, gercekten 0 donmus bir gorevden AYIRT
     * EDILEMEZ (D-292'de kapatilan bos-kanal hatasiyla AYNI sinif).
     * g yalnizca kdl_gorev_basla_kapanis'in NULL donmesiyle (malloc / bolge
     * ayirma basarisizligi = OOM) NULL olabilir; o durumda program zaten
     * kurtarilamaz durumdadir -> acik tani ver. */
    if (!g) {
        kdl_panik("gorev_birlestir: gecersiz (NULL) gorev tutamagi — "
                  "gorev_baslat bellek yetersizliginden basarisiz olmus "
                  "olabilir (D-296).");
    }
#ifdef KDL_THREAD_WIN
    if (g->handle) {
        WaitForSingleObject(g->handle, INFINITE);
        CloseHandle(g->handle);
    }
#elif defined(KDL_THREAD_POSIX)
    if (g->thr_valid) pthread_join(g->thr, NULL);
#endif
    return g->result;   /* D-294: T'ye daraltma codegen'de (trunc/inttoptr) */
}
int64_t kdl_gorev_birlestir(KdlGorev *g) {
    int64_t r = gorev_bekle(g);
    /* D-309: yalniz codegen POZITIF confinement kaniti verdiyse serbest birak.
     * Kanit yoksa (rho_serbest==0) eskisi gibi sizdir — guvenli taraf. */
    if ((g->rho_serbest & 5) && g->rho) kdl_bolge_serbest(g->rho);   /* bit 2: tek cikis donus degeri, o da burada skaler */
    else kdl_bolge_sahiplen(g->rho);
    if (g->rho_serbest & 2) free(g->env);   /* [D-1333] */
    free(g);
    return r;
}
/* [D-1620] G615: sonuc isaretci tasiyabilir. Bit 2 = gorevin ayirdiklari YALNIZ donus degeriyle disari cikar (kanit codegen'de):
 * gorevin bolgesi `rho`ya katilir, sonuc `rho` kadar yasar. Kanit yoksa eskisi gibi sizar. */
int64_t kdl_gorev_birlestir_bolge(KdlBolge *rho, KdlGorev *g) {
    int64_t r = gorev_bekle(g);
    if ((g->rho_serbest & 1) && g->rho) kdl_bolge_serbest(g->rho);
    else if ((g->rho_serbest & 4) && g->rho) {
        gorev_bolge_dolu(g->rho);
        kdl_bolge_ekle(rho ? rho : kdl_global_bolge_al(), g->rho);
    }
    else kdl_bolge_sahiplen(g->rho);
    if (g->rho_serbest & 2) free(g->env);
    free(g);
    return r;
}

/* === Katman 2 / R-KANAL: BLOKLAYAN SPSC/MPMC mesaj kanali ===
 * Onceki surum BLOKLAMIYORDU ve iki sessiz-yanlis-cevap uretiyordu:
 *   - bos kanalda kdl_kanal_al 0 donuyordu -> gercekten alinmis bir 0'dan
 *     AYIRT EDILEMEZ (alici, gonderici henuz yazmadan "0 aldim" saniyordu),
 *   - dolu kanalda kdl_kanal_gonder mesaji SESSIZCE DUSURUYORDU.
 * R-KANAL sahiplik transferi bunlarla bozulur (transfer edilmemis deger
 * alinmis gorunur). Artik her iki yon de kosul degiskeniyle BLOKLAR —
 * cekirdek kanalinin (kem_heap.kem, preemption altinda busy-wait) semantigiyle
 * ayni sozlesme, host'ta uygun ilkelle. */
typedef struct {
    int64_t *veri;   /* D-295: i64 tasima (isaretci/tam64 T icin) */
    int32_t boyut;
    int32_t kapasite;
    int32_t bas, son;   /* circular buffer */
#ifdef KDL_THREAD_WIN
    CRITICAL_SECTION kilit;
    CONDITION_VARIABLE bos_degil;    /* alici bekler: veri yazildi */
    CONDITION_VARIABLE dolu_degil;   /* gonderici bekler: yer acildi */
    int kilit_aktif;
#endif
#ifdef KDL_THREAD_POSIX
    pthread_mutex_t kilit;
    pthread_cond_t bos_degil;
    pthread_cond_t dolu_degil;
    int kilit_aktif;
#endif
} KdlKanal;

/* ===================================================================
 * [D-455] BAGIMSIZ KILIT (mutex) — KEMGU `Kilit` tipinin runtime'i.
 * -------------------------------------------------------------------
 * Yukaridaki kdl_kilit_* yardimcilari KANAL'a gomuludur (`static`, KdlKanal*
 * alir) — genel amacli bir kilit API'si DEGILDIR. Onerirken "runtime
 * primitifleri hazir" demistim; OLCUM bunu duzeltti: hazir olan yalniz
 * kanal-ici kilit; bagimsiz kilit YENI runtime kodu ister.
 *
 * [D-1205] Tutamaç nesillidir (yukarıda). Tutulan kilidi yok etmek paniktir; bekleyen varsa kilit tutuluyordur. Bırakma ile yok etme
 * arasında kalan bekleyen muteksi alır, nesli yeniden sorar ve panik verir. Muteks yok edilmediği için bu sıra tanımlıdır.
 *
 * Tek görevli derlemede (KDL_THREAD_* tanimsiz) muteks islemsizdir. */
static uint64_t kdl_es_ac(uint32_t tur, int32_t sayac, const char *kurulamadi) {
    uint32_t sira = UINT32_MAX;
    KdlYuva *y = kdl_yuva_al(&sira);
    if (!y) kdl_panik(kdl_yuva_yer(sira) ? kurulamadi : "bellek bitti");   /* [D-1071] boş tutamaç işlemsiz sayılırdı */
    y->sayac = sayac;
    y->vardi = 0;
    y->uyuyan = 0;
    return kdl_yuva_ac(y, sira, tur);
}
/* Yuvayı muteksiyle birlikte alır; bu arada kapandıysa panik. */
static KdlYuva *kdl_es_gir(uint64_t h, uint32_t tur) {
    KdlYuva *y = kdl_yuva_bul(h, tur);
    kdl_mtx_al(&y->mtx);
    if (atomic_load_explicit(&y->nesil, memory_order_relaxed) != (uint32_t)h) kdl_yuva_kapali();
    return y;
}
static void kdl_es_kapat(uint64_t h, KdlYuva *y) {   /* muteks tutuluyor */
    atomic_store_explicit(&y->nesil, (uint32_t)h + 1u, memory_order_release);
    kdl_mtx_birak(&y->mtx);
    kdl_yuva_ver(y, (uint32_t)(h >> 32));
}

uint64_t kdl_kilit_olustur(void) { return kdl_es_ac(KDL_TUT_KILIT, 0, "kilit kurulamadi"); }

/* [D-1206] Görevin kimliği: hiç yinelenmez (iş parçacığı adresi/kimliği biten görevden yenisine geçebilir). */
#ifdef KDL_THREAD_VAR
static uint64_t kdl_gorev_kimligi(void) {
    static _Atomic uint64_t son;
    static _Thread_local uint64_t benim;
    if (!benim) benim = atomic_fetch_add_explicit(&son, 1u, memory_order_relaxed) + 1u;
    return benim;
}
#else
static uint64_t kdl_gorev_kimligi(void) { return 1u; }
#endif

void kdl_kilit_al(uint64_t h) {
    KdlYuva *y = kdl_yuva_bul(h, KDL_TUT_KILIT);
    uint64_t ben = kdl_gorev_kimligi();
    if (atomic_load_explicit(&y->tutan, memory_order_relaxed) == ben) kdl_panik("tutulan kilit yeniden alindi");   /* kendini beklerdi */
    kdl_mtx_al(&y->mtx);
    if (atomic_load_explicit(&y->nesil, memory_order_relaxed) != (uint32_t)h) kdl_yuva_kapali();
    atomic_store_explicit(&y->tutan, ben, memory_order_relaxed);
}

void kdl_kilit_birak(uint64_t h) {
    KdlYuva *y = kdl_yuva_bul(h, KDL_TUT_KILIT);
    uint64_t tutan = atomic_load_explicit(&y->tutan, memory_order_relaxed);
    if (!tutan) kdl_panik("alinmamis kilit birakildi");
    if (tutan != kdl_gorev_kimligi()) kdl_panik("baska gorevin kilidi birakildi");   /* [D-1206] muteksi yalnız alan bırakabilir */
    atomic_store_explicit(&y->tutan, 0u, memory_order_relaxed);
    kdl_mtx_birak(&y->mtx);
}

void kdl_kilit_yok(uint64_t h) {
    KdlYuva *y = kdl_yuva_bul(h, KDL_TUT_KILIT);
    if (!kdl_mtx_dene(&y->mtx) || atomic_load_explicit(&y->tutan, memory_order_relaxed)) kdl_panik("tutulan kilit yok edildi");
    if (atomic_load_explicit(&y->nesil, memory_order_relaxed) != (uint32_t)h) kdl_yuva_kapali();
    kdl_es_kapat(h, y);
}

/* ============================================================================
 * [D-456] SEMAFOR + BARIYER — genel amacli eszamanlilik primitifleri.
 *
 * Bekleme HER ZAMAN `while (kosul)` dongusundedir — sahte uyanma (spurious
 * wakeup) ve "uyandirdiktan sonra baskasi kapti" yarisi icin (kanal kodunun
 * ayni disiplini).
 * ========================================================================= */
uint64_t kdl_semafor_olustur(int32_t baslangic) { return kdl_es_ac(KDL_TUT_SEMAFOR, baslangic < 0 ? 0 : baslangic, "semafor kurulamadi"); }

void kdl_semafor_al(uint64_t h) {
    KdlYuva *y = kdl_es_gir(h, KDL_TUT_SEMAFOR);
#ifdef KDL_THREAD_VAR
    while (y->sayac <= 0) {
        y->vardi++;
        kdl_kosul_bekle(&y->kosul, &y->mtx);
        y->vardi--;
    }
#endif
    if (y->sayac > 0) y->sayac--;
    kdl_mtx_birak(&y->mtx);
}

void kdl_semafor_birak(uint64_t h) {
    KdlYuva *y = kdl_es_gir(h, KDL_TUT_SEMAFOR);
    if (y->sayac < INT32_MAX) y->sayac++;
    kdl_kosul_bir(&y->kosul);
    kdl_mtx_birak(&y->mtx);
}

void kdl_semafor_yok(uint64_t h) {
    KdlYuva *y = kdl_es_gir(h, KDL_TUT_SEMAFOR);
    if (y->vardi) kdl_panik("beklenen semafor yok edildi");
    kdl_es_kapat(h, y);
}

/* --- Bariyer: `sayac` kadar katilimci bulusana dek HEPSI bekler. ---------
 * `gecis` YENIDEN KULLANIM icin sarttir: son gelen sayaci sifirlar ve
 * gecisi artirir; bekleyenler KENDI gecislerinin degismesini bekler. Yalnizca
 * `vardi == sayac` beklemek, hizli bir thread ikinci tura girip sayaci tekrar
 * artirdiginda kacirilmis-uyandirma uretirdi. Bariyeri son gelen yok edebilir: yok etme, uyanmakta olan
 * görevler çıkana dek bekler (`uyuyan`). [D-1206] Beklemezse çıkan görev muteksi, yuvayı devralan yeni kilitte tutar ve hiç alınmamış
 * kilidin `kilit_yok`u "tutulan kilit" diye panik verirdi. */
uint64_t kdl_bariyer_olustur(int32_t hedef) { return kdl_es_ac(KDL_TUT_BARIYER, hedef < 1 ? 1 : hedef, "bariyer kurulamadi"); }

void kdl_bariyer_bekle(uint64_t h) {
    KdlYuva *y = kdl_es_gir(h, KDL_TUT_BARIYER);
#ifdef KDL_THREAD_VAR   /* tek görev: bariyer işlemsiz */
    uint32_t benim = y->gecis;
    if (++y->vardi >= y->sayac) {
        y->vardi = 0;
        y->gecis++;
        kdl_kosul_hep(&y->kosul);
    } else {
        y->uyuyan++;
        while (y->gecis == benim) kdl_kosul_bekle(&y->kosul, &y->mtx);
        if (--y->uyuyan == 0) kdl_kosul_hep(&y->kosul);
    }
#endif
    kdl_mtx_birak(&y->mtx);
}

void kdl_bariyer_yok(uint64_t h) {
    KdlYuva *y = kdl_es_gir(h, KDL_TUT_BARIYER);
#ifdef KDL_THREAD_VAR
    while (y->uyuyan && !y->vardi) kdl_kosul_bekle(&y->kosul, &y->mtx);
    if (atomic_load_explicit(&y->nesil, memory_order_relaxed) != (uint32_t)h) kdl_yuva_kapali();
#endif
    if (y->vardi) kdl_panik("beklenen bariyer yok edildi");
    kdl_es_kapat(h, y);
}


/* Portable kilit yardimcilari */
static void kdl_kilit_init(KdlKanal *k) {
#ifdef KDL_THREAD_WIN
    InitializeCriticalSection(&k->kilit);
    InitializeConditionVariable(&k->bos_degil);
    InitializeConditionVariable(&k->dolu_degil);
    k->kilit_aktif = 1;
#elif defined(KDL_THREAD_POSIX)
    if (pthread_mutex_init(&k->kilit, NULL) != 0 || pthread_cond_init(&k->bos_degil, NULL) != 0 ||
        pthread_cond_init(&k->dolu_degil, NULL) != 0) kdl_panik("kanal kurulamadi");   /* [D-1084] */
    k->kilit_aktif = 1;
#else
    (void)k;
#endif
}
static void kdl_kilit_gir(KdlKanal *k) {
#ifdef KDL_THREAD_WIN
    if (k->kilit_aktif) EnterCriticalSection(&k->kilit);
#elif defined(KDL_THREAD_POSIX)
    if (k->kilit_aktif) pthread_mutex_lock(&k->kilit);
#else
    (void)k;
#endif
}
static void kdl_kilit_cik(KdlKanal *k) {
#ifdef KDL_THREAD_WIN
    if (k->kilit_aktif) LeaveCriticalSection(&k->kilit);
#elif defined(KDL_THREAD_POSIX)
    if (k->kilit_aktif) pthread_mutex_unlock(&k->kilit);
#else
    (void)k;
#endif
}
/* === Kosul bekleme/uyandirma (kilit TUTULURKEN cagrilir) ===
 * Bekleme HER ZAMAN `while (kosul)` dongusunde kullanilir — sahte uyanma
 * (spurious wakeup) ve "uyandirdiktan sonra baskasi kapti" yarisi icin. */
static void kdl_kosul_bekle_bos_degil(KdlKanal *k) {
#ifdef KDL_THREAD_WIN
    SleepConditionVariableCS(&k->bos_degil, &k->kilit, INFINITE);
#elif defined(KDL_THREAD_POSIX)
    pthread_cond_wait(&k->bos_degil, &k->kilit);
#else
    (void)k;   /* thread yok -> `while` busy-wait'e duser (uretici olamaz) */
#endif
}
static void kdl_kosul_bekle_dolu_degil(KdlKanal *k) {
#ifdef KDL_THREAD_WIN
    SleepConditionVariableCS(&k->dolu_degil, &k->kilit, INFINITE);
#elif defined(KDL_THREAD_POSIX)
    pthread_cond_wait(&k->dolu_degil, &k->kilit);
#else
    (void)k;
#endif
}
static void kdl_kosul_uyandir_bos_degil(KdlKanal *k) {
#ifdef KDL_THREAD_WIN
    WakeConditionVariable(&k->bos_degil);
#elif defined(KDL_THREAD_POSIX)
    pthread_cond_signal(&k->bos_degil);
#else
    (void)k;
#endif
}
static void kdl_kosul_uyandir_dolu_degil(KdlKanal *k) {
#ifdef KDL_THREAD_WIN
    WakeConditionVariable(&k->dolu_degil);
#elif defined(KDL_THREAD_POSIX)
    pthread_cond_signal(&k->dolu_degil);
#else
    (void)k;
#endif
}

static void kdl_kilit_yok_et(KdlKanal *k) {
#ifdef KDL_THREAD_WIN
    /* CONDITION_VARIABLE'in yok-etme cagrisi yok (Win32). */
    if (k->kilit_aktif) DeleteCriticalSection(&k->kilit);
#elif defined(KDL_THREAD_POSIX)
    if (k->kilit_aktif) {
        pthread_cond_destroy(&k->bos_degil);
        pthread_cond_destroy(&k->dolu_degil);
        pthread_mutex_destroy(&k->kilit);
    }
#else
    (void)k;
#endif
}

KdlKanal *kdl_kanal_olustur(int32_t kapasite) {
    KdlKanal *k = (KdlKanal *)malloc(sizeof(KdlKanal));
    if (!k) kdl_panik("bellek bitti");   /* [D-1071] boş tutamaç işlemsiz sayılırdı */
    int32_t kap = kapasite > 0 ? kapasite : 16;   /* [D-1118] belgeli varsayılan; çekirdek eşi `kem_heap.kem` */
    k->veri = (int64_t *)malloc((size_t)kap * sizeof(int64_t));
    if (!k->veri) kdl_panik("bellek bitti");
    k->kapasite = kap;
    k->boyut = 0;
    k->bas = 0;
    k->son = 0;
    kdl_kilit_init(k);
    return k;
}

/* R-KANAL gonderim: v'yi ρ_kanal(k)'ye tasir. Kanal DOLUYSA yer acilana kadar
 * BLOKLAR (akis denetimi) — eskiden mesaji sessizce dusuruyordu. */
void kdl_kanal_gonder(KdlKanal *k, int64_t deger) {
    if (!k) return;
    kdl_kilit_gir(k);
    while (k->boyut >= k->kapasite) kdl_kosul_bekle_dolu_degil(k);
    k->veri[k->son] = deger;
    k->son = (k->son + 1) % k->kapasite;
    k->boyut++;
    kdl_kosul_uyandir_bos_degil(k);   /* bekleyen alici varsa uyandir */
    kdl_kilit_cik(k);
}

/* R-KANAL alim: v'yi ρ_sahip(t_alan)'a tasir. Kanal BOSSA veri gelene kadar
 * BLOKLAR — eskiden 0 donuyordu ve bu, gercekten gonderilmis bir 0'dan
 * ayirt edilemiyordu (sessiz yanlis cevap). */
int64_t kdl_kanal_al(KdlKanal *k) {
    if (!k) return 0;
    int64_t v = 0;
    kdl_kilit_gir(k);
    while (k->boyut == 0) kdl_kosul_bekle_bos_degil(k);
    v = k->veri[k->bas];
    k->bas = (k->bas + 1) % k->kapasite;
    k->boyut--;
    kdl_kosul_uyandir_dolu_degil(k);  /* bekleyen gonderici varsa uyandir */
    kdl_kilit_cik(k);
    return v;
}

void kdl_kanal_serbest(KdlKanal *k) {
    if (!k) return;
    kdl_kilit_yok_et(k);
    free(k->veri);
    free(k);
}

/* === Arena/bölge bellek modeli ===
 *
 * V2-F4.1 (D-100): buradaki ESKİ KdlArena (kdl_bolge_olustur/ayir/serbest/
 * toplam_byte + KdlArenaChunk) SİLİNDİ. Ölüydü — `bölge_al` codegen'i inline
 * @malloc kullanıyor (llvm.c:2726), KdlArena'yı HİÇ çağırmıyordu (sıfır çağıran
 * derlemeyle doğrulandı). Ayrıca F4.0'ın kdl_bolge.c'siyle aynı kdl_bolge_*
 * isimlerini farklı imzayla taşıyıp gizli çakışma yaratıyordu.
 *
 * Kanonik bölge allokatörü artık F4.0 (`runtime/kdl_bolge.c`, KdlBolge): blok-
 * listesi + bump, 16-hizalı, sızıntı-tanığı. Bu dosyaya SONDA `#include
 * "kdl_bolge.c"` ile GÖMÜLÜR → kdl_runtime.o kendi içinde taşır, harness link
 * satırları değişmez. Standalone kdl_bolge.o yalnız birim testi linkler (hiçbir
 * hedef ikisini birden linklemez → çakışma yok). */

/* === Dosya I/O (libc fopen/fread/fwrite/fclose wraps) === */

/* D-362: fopen Windows'ta ANSI codepage kullanir — UTF-8 yol (ornek: kütüphane/)
 * BOZULUR ve dosya acilamaz. src/ana.c bu yuzden dosya_ac_utf8 tasiyordu; runtime
 * ise duz fopen kullaniyordu, dolayisiyla SELF-HOST derleyici `kütüphane/` altindaki
 * modulleri SESSIZCE yukleyemiyordu (D-361'de olculdu: modul_icerik "" donuyor,
 * `kullan dizi;` hicbir sey yuklemeden geciyordu).
 * Cozum ana.c ile AYNI: UTF-8 -> UTF-16 cevir, _wfopen. Donusum basarisizsa
 * duz fopen'a dus (ASCII yollar icin davranis degismez). */
static FILE *kdl_fopen_utf8(const char *yol, const char *kip) {
#ifdef _WIN32
    wchar_t wyol[1024];
    wchar_t wkip[8];
    if (MultiByteToWideChar(CP_UTF8, 0, yol, -1, wyol, 1024) <= 0) {
        return fopen(yol, kip);
    }
    if (MultiByteToWideChar(CP_UTF8, 0, kip, -1, wkip, 8) <= 0) {
        return fopen(yol, kip);
    }
    return _wfopen(wyol, wkip);
#else
    return fopen(yol, kip);
#endif
}

/* [D-1008] "-" adi standart akistir: okumada stdin, yazma/eklemede stdout; ikisi de IKILI kipte. Kapatma akisi
 * KAPATMAZ (stdout bosaltilir), ayni akis yeniden acilabilir. "-" adli gercek dosya icin "./-". */
static int kdl_standart_akis_mi(const void *f) { return f == (const void *)stdin || f == (const void *)stdout; }
static FILE *kdl_standart_akis(int yazma) {
    FILE *f = yazma ? stdout : stdin;
#ifdef _WIN32
    _setmode(_fileno(f), _O_BINARY);
#endif
    return f;
}

/* Dosya ac: mod stringi "okuma"/"yazma"/"ekleme" (UTF-8 KEMGU) -> "rb"/"wb"/"ab".
 * [D-1116] Baska kip NULL'dur: "w", "yaz" gibi yazimlar OKUMA sayiliyor, yazmalar 0 bayt donup kayboluyordu. */
uint64_t kdl_dosya_ac(const char *yol, const char *mod) {
    const char *c_mod;
    uint32_t sira;
    KdlYuva *y;
    FILE *f;
    if (!yol || !mod) return 0;
    c_mod = strcmp(mod, "okuma") == 0 ? "rb" : strcmp(mod, "yazma") == 0 ? "wb"
          : strcmp(mod, "ekleme") == 0 ? "ab" : NULL;
    if (!c_mod) return 0;
    y = kdl_yuva_al(&sira);   /* dosyadan önce: yer yoksa dosya kırpılmasın */
    if (!y) return 0;
    f = strcmp(yol, "-") == 0 ? kdl_standart_akis(c_mod[0] != 'r') : kdl_fopen_utf8(yol, c_mod);
    if (!f) { kdl_yuva_ver(y, sira); return 0; }
    y->nesne = f;
    return kdl_yuva_ac(y, sira, KDL_TUT_DOSYA);
}

/* Dosyaya metin yaz (newline eklenmez). [D-1063] C98-017: BOS metin yazmak tamponu bosaltir ve o ana
 * kadarki butun yazmalarin sonucunu bildirir: hepsi basariliysa 0, biri bile basarisizsa -1 (dolu disk, kapali stdout).
 * [D-1085] Yalniz stdout icindi; dosyada tampondaki yazma hatasi `dosya_kapat`ta kayboluyordu (`-> boş`). */
int32_t kdl_dosya_yaz(uint64_t h, const char *s) {
    KdlYuva *y;
    FILE *f;
    int32_t r;
    if (!h) return s && s[0] == '\0' ? -1 : 0;   /* [D-1326] bosaltma bildirimi basarisizdir */
    y = kdl_yuva_gir(h, KDL_TUT_DOSYA);
    f = (FILE *)y->nesne;
    if (!s) r = 0;
    else if (s[0] == '\0') r = (fflush(f) != 0 || ferror(f)) ? -1 : 0;
    else r = (int32_t)fwrite(s, 1, strlen(s), f);
    kdl_yuva_cik(y);
    return r;
}

void kdl_dosya_kapat(uint64_t h) {
    FILE *f;
    if (!h) return;
    f = (FILE *)kdl_yuva_kapat(h, KDL_TUT_DOSYA);
    if (!kdl_standart_akis_mi(f)) fclose(f);
    else if (f == stdout) fflush(stdout);
}

/* Akisi sonuna kadar oku (boyu onceden bilinmez). Okuma hatasi, bellek yoklugu ya da tam32'yi asan boy: NULL. */
static char *kdl_akis_sonuna_oku(FILE *g) {
    size_t kap = 65536, say = 0;
    char *t = (char *)malloc(kap + 1);
    while (t) {
        size_t k = fread(t + say, 1, kap - say, g);
        say += k;
        if (k == 0) break;
        if (say == kap) {
            char *y = say < INT32_MAX / 2 ? (char *)realloc(t, kap * 2 + 1) : NULL;
            if (!y) { free(t); return NULL; }
            t = y; kap *= 2;
        }
    }
    if (t && ferror(g)) { free(t); return NULL; }
    if (t) t[say] = '\0';
    return t;
}
/* Acik dosyanin boyu; okunamazsa -1. Metin uzunlugu tam32; Linux'ta dizinin "boyu" LONG_MAX cikar. */
static long kdl_metin_dosya_boyu(FILE *f) {
    fseek(f, 0, SEEK_END);
    long n = ftell(f);
    fseek(f, 0, SEEK_SET);
    return (n < 0 || (int64_t)n >= INT32_MAX) ? -1 : n;
}

/* Tum dosyayi oku (heap). [D-1086] Boyu 0 gorunen dosya (/proc, /sys) sonuna kadar okunur: eskiden bos metindi.
 * Yarida kalan okuma NULL'dur: eskiden okunan kadari butun dosya gibi donuyordu. */
const char *kdl_dosya_tumu_oku(const char *yol) {
    if (!yol) return NULL;
    if (strcmp(yol, "-") == 0) return kdl_akis_sonuna_oku(kdl_standart_akis(0));   /* [D-1008] */
    FILE *f = kdl_fopen_utf8(yol, "rb");
    if (!f) return NULL;
    long n = kdl_metin_dosya_boyu(f);
    char *buf = n < 0 ? NULL : n == 0 ? kdl_akis_sonuna_oku(f) : (char *)malloc((size_t)n + 1);
    if (buf && n > 0) {
        buf[fread(buf, 1, (size_t)n, f)] = '\0';
        if (ferror(f)) { free(buf); buf = NULL; }
    }
    fclose(f);
    return buf;
}

/* === G: Dosya yonetim primitifleri === */

/* dosya_oku — kdl_dosya_tumu_oku alias (KEMGU API ad uyumu icin) */
const char *kdl_dosya_oku(const char *yol) {
    return kdl_dosya_tumu_oku(yol);
}

/* [D-1010] `--tahliye`: icerik cagiranin bolgesine (oncesi: malloc, hic birakilmiyordu -> dil sunucusu her denetimde
 * ithal edilen modullerin butun metnini biriktiriyordu). */
const char *kdl_dosya_oku_r(KdlBolge *rho, const char *yol) {
    KdlBolge *b = rho ? rho : kdl_global_bolge_al();
    if (!yol) return NULL;
    FILE *f = strcmp(yol, "-") == 0 ? NULL : kdl_fopen_utf8(yol, "rb");
    long n = f ? kdl_metin_dosya_boyu(f) : 0;
    char *k = NULL;
    if (n > 0) {
        k = (char *)kdl_bolge_ayir(b, (size_t)n + 1);
        k[fread(k, 1, (size_t)n, f)] = '\0';
        if (ferror(f)) k = NULL;
    }
    if (f) fclose(f);
    if (n == 0) {   /* standart girdi, acilamayan dosya ya da boyu onceden bilinmeyen dosya */
        char *t = (char *)kdl_dosya_tumu_oku(yol);
        if (t) {
            size_t u = strlen(t) + 1;
            k = (char *)kdl_bolge_ayir(b, u);
            memcpy(k, t, u);
            free(t);
        }
    }
    return k;
}

/* dosya_var_mi — fopen kontrolu (stat yerine portable) */
/* [D-449] Opak dosya handle'i GECERLI mi (NULL degil mi)?
 * `handle != ""` idiomu ARTIK CALISMAZ: D-449 ile `metin` uzerindeki
 * `==`/`!=` ICERIK karsilastirmasina dondu ve handle bir DIZGI DEGIL,
 * `FILE*`tir — icerik olarak okunmasi anlamsizdir. Null sorgusu
 * runtime'a ait; dilde ifade edilemez. */
/* [D-449] GECERSIZ handle sabiti = NULL. Onceden `gecersiz_handle()`
 * bos DIZGI ("") donuyordu ve gecerlilik sinamasi ISARETCI kimligiyle
 * yapiliyordu (`h != ""`). `==` icerik karsilastirmasina donunce o idiom
 * coktu; ayrica `dosya_ac` basarisizlikta NULL doner, yani GECERSIZLIGIN
 * IKI FARKLI TEMSILI vardi ve her kod yolu yalnizca BIRINI yakaliyordu.
 * Tek temsil: NULL. */
uint64_t kdl_dosya_gecersiz(void) { return 0; }

int kdl_dosya_gecerli(uint64_t h) { return kdl_yuva_acik(h, KDL_TUT_DOSYA); }

/* [D-1205] `dosya_oku`, `dosya_dizin_listele`, `soket_al` sonucu: okuma başarısızsa NULL döner (boş metin değil). */
int kdl_metin_gecerli(const char *s) { return s != NULL; }

/* Var VE okunabilir mi. [D-1117] Okuma izni olmayan dosyada 0: derleyicinin modul arayisi buna dayanir (bulunan modul
 * okunabilir olmali). Yalniz varlik soran stdlib `var_mi` ust dizinin listesine de bakar. */
int kdl_dosya_var_mi(const char *yol) {
    if (!yol) return 0;
    FILE *f = kdl_fopen_utf8(yol, "rb");
    if (!f) return 0;
    fclose(f);
    return 1;
}

#ifdef _WIN32
/* UTF-8 yol -> UTF-16 (kdl_fopen_utf8 ile ayni gerekce, D-362). */
static int kdl_yol_genis(const char *yol, wchar_t *w, int n) {
    return MultiByteToWideChar(CP_UTF8, 0, yol, -1, w, n) > 0;
}
#endif

/* dosya_sil — remove(yol). Basari 0, hata !=0 */
int32_t kdl_dosya_sil(const char *yol) {
    if (!yol) return -1;
#ifdef _WIN32
    wchar_t w[1024];
    if (!kdl_yol_genis(yol, w, 1024)) return -1;
    return (int32_t)_wremove(w);
#else
    return (int32_t)remove(yol);
#endif
}

/* dosya_yeniden_adlandir — var olan hedefin YERINE gecer. [D-1052] Windows'ta C `rename` hedef varsa basarisizdir
 * ve yolu ANSI sayar: gunluk daraltma (gecici yaz + ustune tasi) orada hic calismiyordu. */
int32_t kdl_dosya_yeniden_adlandir(const char *eski, const char *yeni) {
    if (!eski || !yeni) return -1;
#ifdef _WIN32
    wchar_t we[1024], wy[1024];
    if (!kdl_yol_genis(eski, we, 1024) || !kdl_yol_genis(yeni, wy, 1024)) return -1;
    return MoveFileExW(we, wy, MOVEFILE_REPLACE_EXISTING) ? 0 : -1;
#else
    return (int32_t)rename(eski, yeni);
#endif
}

/* dosya_boyut — fseek/ftell ile byte sayisi (yoksa -1) */
int64_t kdl_dosya_boyut(const char *yol) {
    if (!yol) return -1;
    FILE *f = kdl_fopen_utf8(yol, "rb");
    if (!f) return -1;
    fseek(f, 0, SEEK_END);
    long n = ftell(f);
    fclose(f);
    return n < 0 || n == LONG_MAX ? -1 : (int64_t)n;   /* [D-1087] Linux'ta dizin LONG_MAX bildiriyordu */
}

/* === [D-804] D5g: ikili (bayt) G/C + dizin yerlesikleri ===
 * KARAR (2026-11-06, LOOP D5g): yetki<Dosya> YOK, mevcut `yapı tekkez Dosya`
 * modeli; ikili okuma stdlib'de `Dizi<dtam8>` doner (metin NUL'da KIRPAR —
 * olculdu: `kopyala` 5 baytlik `ab\0cd`yi 2 bayta indirip `tamam(2)` diyordu).
 * Yerlesikler bilerek Dizi ALMAZ/DONDURMEZ: bayt duzeyinde, MEVCUT handle
 * uzerinde calisirlar ve diziyi stdlib KEMGU'da kurar. Dizi parametreli bir
 * yerlesik C'de dogrudan `[..]` literalini YIGIN dizisi olarak gecirirdi
 * (F-dizi-arg yalniz `dizi_*` yerlesiklerinde heap'e zorlar) ve calisma
 * zamani onu KdlDizi basligi sanardi (D-572 sinifi). */
#ifndef _WIN32
#include <sys/stat.h>   /* mkdir, stat, S_ISDIR */
#include <dirent.h>     /* opendir, readdir, closedir */
#include <unistd.h>     /* rmdir */
#endif

/* dosya_bayt_oku: handle'dan BIR bayt. 0..255; dosya sonu -1; okuma hatasi
 * ya da NULL handle -2. EOF ile hata AYRI: Linux'ta bir DIZIN `rb` ile
 * acilabilir ve fgetc hemen EOF doner (EISDIR) — ayrim olmasa bos dosya
 * gibi SESSIZCE `tamam([])` donerdi. */
int32_t kdl_dosya_bayt_oku(uint64_t h) {
    KdlYuva *y;
    int c;
    if (!h) return -2;
    y = kdl_yuva_gir(h, KDL_TUT_DOSYA);
    c = fgetc((FILE *)y->nesne);
    if (c == EOF) c = ferror((FILE *)y->nesne) ? -2 : -1;
    kdl_yuva_cik(y);
    return (int32_t)c;
}

/* dosya_bayt_yaz: handle'a BIR bayt. Yazildiysa 1; NULL handle, 0..255 DISI
 * deger ya da yazma hatasi 0. Aralik disi deger KIRPILMAZ (sessiz yanlis
 * bayt yerine acik basarisizlik). */
int32_t kdl_dosya_bayt_yaz(uint64_t h, int32_t b) {
    KdlYuva *y;
    int32_t r;
    if (!h) return 0;
    y = kdl_yuva_gir(h, KDL_TUT_DOSYA);
    r = b < 0 || b > 255 || fputc(b, (FILE *)y->nesne) == EOF ? 0 : 1;
    kdl_yuva_cik(y);
    return r;
}

#ifdef _WIN32
#  define KDL_DOSYA_KILITLE(f) ((void)0)
#  define KDL_DOSYA_BIRAK(f) ((void)0)
#  define KDL_DOSYA_BAYT(f) getc(f)
#else
#  define KDL_DOSYA_KILITLE(f) flockfile(f)
#  define KDL_DOSYA_BIRAK(f) funlockfile(f)
#  define KDL_DOSYA_BAYT(f) getc_unlocked(f)
#endif
/* [D-1271] dosya_parca_oku: `d` dizisinin sonuna en çok `en` bayt ekler, eklenen bayt sayısını döner (NUL sıradan bayttır).
 * Hiç bayt alınamadıysa dosya sonu -1, hata -2 (`dosya_bayt_oku` ile aynı ayrım; NULL tutamaç ve `en <= 0` da -2).
 * `satir`: ilk LF eklenir ve durulur, sonrası tutamaçta kalır. Yarıda kalan okumanın hatası dosyada işaretlidir: bu çağrı
 * alınanı, sonraki çağrı -2 döner. Dolu dizi, dosyada bayt varken büyür: sonda boşuna büyütme olmaz. */

/* Satırın en çok `en` baytını dizinin boş yerine `fgets` ile alır; okunan sayı, dosya sonu ya da hatada 0. `fgets` boyu söylemez ve
 * satırda NUL olabilir: alan önce LF ile doldurulur, ilk LF'nin ardındaki NUL satır sonunu, önündeki NUL dosya sonunu gösterir. */
static int32_t satir_parca(FILE *f, char *p, int32_t en) {
    char *s;
    memset(p, '\n', (size_t)en);
    if (!fgets(p, en, f)) return 0;
    s = (char *)memchr(p, '\n', (size_t)en);
    if (!s) return en - 1;
    if (s + 1 < p + en && s[1] == '\0') return (int32_t)(s - p) + 1;
    return (int32_t)(s - p) - 1;
}
int32_t kdl_dosya_parca_oku(KdlBolge *rho, uint64_t h, KdlDizi *d, int32_t en, int32_t satir) {
    KdlYuva *y;
    FILE *f;
    int32_t n = 0;
    int c = 0;
    if (!h) return -2;
    y = kdl_yuva_gir(h, KDL_TUT_DOSYA);
    if (!d || en <= 0) { kdl_yuva_cik(y); return -2; }
    f = (FILE *)y->nesne;
    KDL_DOSYA_KILITLE(f);
    if (satir || d->eleman_byte != 1) {   /* göze genişliği başlıktan (D-778) */
        int32_t parca = 128;
        while (n < en && !(satir && c == '\n')) {
            int32_t yer = d->eleman_byte == 1 ? d->kapasite - d->boyut : 0;
            if (yer > parca) yer = parca;
            if (yer - 1 > en - n) yer = en - n + 1;
            if (yer >= 16 && !ferror(f)) {   /* boş yer varken blok hâlinde; büyütme eski yolda */
                int32_t k = satir_parca(f, (char *)d->veri + d->boyut, yer);
                if (k <= 0) break;
                d->boyut += k; n += k;
                c = ((uint8_t *)d->veri)[d->boyut - 1];
                if (parca < 4096) parca *= 2;
                continue;
            }
            if ((c = KDL_DOSYA_BAYT(f)) == EOF) break;
            if (c != '\n' && d->eleman_byte == 1 && d->boyut == d->kapasite && d->kapasite < 128 && en - n > 16)
                kdl_dizi_buyut(rho, d, 128, 1);   /* kısa satırı bayt bayt büyütme */
            kdl_dizi_ekle_tam(rho, d, c);
            n++;
        }
    } else {
        while (n < en) {
            size_t yer, okunan;
            if (d->boyut == d->kapasite) {
                int64_t yk = (int64_t)d->kapasite * 2, az = (int64_t)d->boyut + (en - n < 65536 ? en - n : 65536);
                if ((c = KDL_DOSYA_BAYT(f)) == EOF) break;
                if (yk < az) yk = az;
                if (yk > INT32_MAX) yk = INT32_MAX;
                kdl_dizi_buyut(rho, d, (int32_t)yk, 1);
                ((uint8_t *)d->veri)[d->boyut++] = (uint8_t)c;
                n++;
                continue;
            }
            yer = (size_t)(d->kapasite - d->boyut);
            if (yer > (size_t)(en - n)) yer = (size_t)(en - n);
            okunan = fread((uint8_t *)d->veri + d->boyut, 1, yer, f);
            d->boyut += (int32_t)okunan;
            n += (int32_t)okunan;
            if (okunan < yer) break;
        }
    }
    if (n == 0) n = ferror(f) ? -2 : -1;
    KDL_DOSYA_BIRAK(f);
    kdl_yuva_cik(y);
    return n;
}

/* [D-1271] dosya_parca_yaz: `d[bas .. bas + boy)` baytlarını yazar, yazılan sayıyı döner; hiç yazılamadıysa, tutamaç NULL ya da
 * aralık dizinin dışındaysa -1. Eksik yazmayı çağıran sayıdan anlar. */
int32_t kdl_dosya_parca_yaz(uint64_t h, KdlDizi *d, int32_t bas, int32_t boy) {
    KdlYuva *y;
    FILE *f;
    int32_t n = 0;
    if (!h) return -1;
    y = kdl_yuva_gir(h, KDL_TUT_DOSYA);
    f = (FILE *)y->nesne;
    if (!d || bas < 0 || boy < 0 || bas > d->boyut || boy > d->boyut - bas) n = -1;
    else if (boy > 0) {
        if (d->eleman_byte == 1) n = (int32_t)fwrite((const uint8_t *)d->veri + bas, 1, (size_t)boy, f);
        else {
            KDL_DOSYA_KILITLE(f);
            while (n < boy && putc((int)(uint8_t)kdl_dizi_al_tam(d, bas + n), f) != EOF) n++;
            KDL_DOSYA_BIRAK(f);
        }
        if (n == 0) n = -1;
    }
    kdl_yuva_cik(y);
    return n;
}

/* dosya_dizin_olustur: 0 basari, -1 hata (zaten varsa da -1). */
int32_t kdl_dosya_dizin_olustur(const char *yol) {
    if (!yol || !*yol) return -1;
#ifdef _WIN32
    wchar_t w[1024];
    if (!kdl_yol_genis(yol, w, 1024)) return -1;
    return CreateDirectoryW(w, NULL) ? 0 : -1;
#else
    return mkdir(yol, 0777) == 0 ? 0 : -1;
#endif
}

/* dosya_dizin_sil: YALNIZ bos dizin. 0 basari, -1 hata. */
int32_t kdl_dosya_dizin_sil(const char *yol) {
    if (!yol || !*yol) return -1;
#ifdef _WIN32
    wchar_t w[1024];
    if (!kdl_yol_genis(yol, w, 1024)) return -1;
    return RemoveDirectoryW(w) ? 0 : -1;
#else
    return rmdir(yol) == 0 ? 0 : -1;
#endif
}

/* dosya_dizin_var_mi: yol VAR ve DIZIN mi (dosya_var_mi'nin aksine duz dosya
 * icin yanlis). */
int kdl_dosya_dizin_var_mi(const char *yol) {
    if (!yol || !*yol) return 0;
#ifdef _WIN32
    wchar_t w[1024];
    if (!kdl_yol_genis(yol, w, 1024)) return 0;
    DWORD a = GetFileAttributesW(w);
    return (a != INVALID_FILE_ATTRIBUTES && (a & FILE_ATTRIBUTE_DIRECTORY)) ? 1 : 0;
#else
    struct stat st;
    return (stat(yol, &st) == 0 && S_ISDIR(st.st_mode)) ? 1 : 0;
#endif
}

static int kdl_dizin_ad_karsilastir(const void *a, const void *b) {
    return strcmp(*(const char *const *)a, *(const char *const *)b);
}

/* Toplanan adlara bir ad ekle (kopyalayarak). 0 basari, -1 bellek yok. */
static int kdl_dizin_ad_ekle(char ***adlar, size_t *n, size_t *kap,
                             const char *ad, size_t uz) {
    if (*n == *kap) {
        size_t yk = *kap ? *kap * 2 : 16;
        char **y = (char **)realloc(*adlar, yk * sizeof(char *));
        if (!y) return -1;
        *adlar = y; *kap = yk;
    }
    char *k = (char *)malloc(uz + 1);
    if (!k) return -1;
    memcpy(k, ad, uz);
    k[uz] = '\0';
    (*adlar)[(*n)++] = k;
    return 0;
}

/* dosya_dizin_listele: girdiler (`.` ve `..` HARIC) BAYT sirasiyla siralanip
 * '/' ile birlestirilir. '/' bir dosya ADINDA bulunamaz (POSIX ve Windows),
 * dolayisiyla ayirac belirsizlik yaratmaz. Bos dizin "" doner; acilamazsa
 * NULL (dosya_ac ile AYNI temsil, `dosya_gecerli` ile sinanir). Siralama
 * belirlenimcilik icindir: readdir/FindNextFile sirasi dosya sistemine bagli. */
const char *kdl_dosya_dizin_listele(const char *yol) {
    if (!yol || !*yol) return NULL;
    char **adlar = NULL;
    size_t n = 0, kap = 0, toplam = 0, i;
    int hata = 0;
#ifdef _WIN32
    wchar_t w[1030];
    int wn = MultiByteToWideChar(CP_UTF8, 0, yol, -1, w, 1024);
    if (wn <= 0) return NULL;
    wn -= 1;   /* sondaki NUL */
    if (wn > 0 && w[wn - 1] != L'\\' && w[wn - 1] != L'/') w[wn++] = L'\\';
    w[wn++] = L'*';
    w[wn] = 0;
    WIN32_FIND_DATAW fd;
    HANDLE hd = FindFirstFileW(w, &fd);
    if (hd == INVALID_HANDLE_VALUE) return NULL;
    do {
        const wchar_t *a = fd.cFileName;
        if (a[0] == L'.' && (a[1] == 0 || (a[1] == L'.' && a[2] == 0))) continue;
        int bn = WideCharToMultiByte(CP_UTF8, 0, a, -1, NULL, 0, NULL, NULL);
        if (bn <= 0) { hata = 1; break; }
        char *tmp = (char *)malloc((size_t)bn);
        if (!tmp) { hata = 1; break; }
        WideCharToMultiByte(CP_UTF8, 0, a, -1, tmp, bn, NULL, NULL);
        int r = kdl_dizin_ad_ekle(&adlar, &n, &kap, tmp, (size_t)bn - 1);
        free(tmp);
        if (r != 0) { hata = 1; break; }
    } while (FindNextFileW(hd, &fd));
    FindClose(hd);
#else
    DIR *dz = opendir(yol);
    if (!dz) return NULL;
    struct dirent *e;
    while (errno = 0, (e = readdir(dz)) != NULL) {
        const char *a = e->d_name;
        if (a[0] == '.' && (a[1] == 0 || (a[1] == '.' && a[2] == 0))) continue;
        if (kdl_dizin_ad_ekle(&adlar, &n, &kap, a, strlen(a)) != 0) { hata = 1; break; }
    }
    if (!e && errno != 0) hata = 1;   /* [D-1087] yarıda kalan liste tam sanılmasın */
    closedir(dz);
#endif
    char *sonuc = NULL;
    if (!hata) {
        if (n > 1) qsort(adlar, n, sizeof(char *), kdl_dizin_ad_karsilastir);
        for (i = 0; i < n; i++) toplam += strlen(adlar[i]) + 1;
        sonuc = (char *)malloc(toplam + 1);
        if (sonuc) {
            size_t k = 0;
            for (i = 0; i < n; i++) {
                size_t u = strlen(adlar[i]);
                if (i > 0) sonuc[k++] = '/';
                memcpy(sonuc + k, adlar[i], u);
                k += u;
            }
            sonuc[k] = '\0';
        }
    }
    for (i = 0; i < n; i++) free(adlar[i]);
    free(adlar);
    return sonuc;
}

/* [D-1321] `--tahliye`: sonuc cagiranin bolgesine (oncesi: malloc, hic birakilmiyordu; `dosya::var_mi` de sizdiriyordu). */
const char *kdl_dosya_dizin_listele_r(KdlBolge *rho, const char *yol) {
    KdlBolge *b = rho ? rho : kdl_global_bolge_al();
    char *t = (char *)kdl_dosya_dizin_listele(yol);
    if (!t) return NULL;
    size_t u = strlen(t) + 1;
    char *k = (char *)kdl_bolge_ayir(b, u);
    memcpy(k, t, u);
    free(t);
    return k;
}

/* V2-F4.1: kdl_bolge_metin_birlestir(KdlArena*) SİLİNDİ — ölü KdlArena
 * kümesinin parçasıydı (sıfır çağıran; codegen kullanmıyor). */

/* === Komut satırı argümanları ===
 * Windows: GetCommandLineW UTF-8'e çevrilip boşluk/tırnağa göre bölünür. glibc: kurucu işlevin aldığı argc/argv (D-1690,
 * /proc okuması süreç başına ~25 µs idi). Öteki POSIX: /proc/self/cmdline.
 * İlk soruda okunur; boy ve sayı sınırı yoktur (4095 bayt/127 parça sınırı fazlasını SESSİZCE atıyordu, C90-002). */
typedef struct { char **v; int32_t n; } KdlArgler;

#ifdef __GLIBC__
static KdlArgler kdl_args;   /* main'den önce bir kez yazılır, sonra yalnız okunur */
__attribute__((constructor)) static void kdl_args_yaz(int n, char **v) {
    kdl_args.n = v ? (int32_t)n : 0;
    kdl_args.v = v;
}
static const KdlArgler *kdl_args_al(void) { return &kdl_args; }
#else
static char *kdl_komut_satiri(size_t *boy) {
#ifdef _WIN32
    LPWSTR w = GetCommandLineW();   /* [D-815] ANSI kod sayfası UTF-8 yolu bozar */
    int n = w ? WideCharToMultiByte(CP_UTF8, 0, w, -1, NULL, 0, NULL, NULL) : 0;
    char *t = n > 0 ? (char *)malloc((size_t)n) : NULL;
    if (!t || WideCharToMultiByte(CP_UTF8, 0, w, -1, t, n, NULL, NULL) != n) { free(t); return NULL; }
    *boy = (size_t)n - 1;
    return t;
#else
    FILE *f = fopen("/proc/self/cmdline", "rb");
    if (!f) return NULL;
    size_t kap = 4096, say = 0, k;
    char *t = (char *)malloc(kap);
    while (t && (k = fread(t + say, 1, kap - 1 - say, f)) > 0) {
        say += k;
        if (say < kap - 1) continue;
        char *y = (char *)realloc(t, kap *= 2);
        if (!y) free(t);
        t = y;
    }
    fclose(f);
    if (t) t[say] = '\0';
    *boy = say;
    return t;
#endif
}

/* t'yi yerinde böler; v NULL ise yalnız sayar (yazmaz). */
static int32_t kdl_komut_bol(char *t, size_t boy, char **v) {
    int32_t n = 0;
#ifdef _WIN32
    (void)boy;
    for (char *p = t; ; ) {
        while (*p == ' ' || *p == '\t') p++;
        if (!*p) return n;
        int tirnak = *p == '"';
        if (tirnak) p++;
        if (v) v[n] = p;
        n++;
        while (*p && (tirnak ? *p != '"' : (*p != ' ' && *p != '\t'))) p++;
        if (*p) { if (v) *p = '\0'; p++; }
    }
#else
    for (size_t i = 0; i < boy; i += strlen(t + i) + 1) {
        if (v) v[n] = t + i;
        n++;
    }
    return n;
#endif
}

static const KdlArgler *kdl_args_al(void) {
#ifdef KDL_SAYAC_IP
    static _Atomic(KdlArgler *) hazir;
#else
    static KdlArgler *hazir;
#endif
    static const KdlArgler yok = { NULL, 0 };
    KdlArgler *a = hazir;
    if (a) return a;
    size_t boy = 0;
    char *t = kdl_komut_satiri(&boy);
    a = t ? (KdlArgler *)malloc(sizeof *a) : NULL;
    if (!a) { free(t); return &yok; }
    a->n = kdl_komut_bol(t, boy, NULL);
    a->v = (char **)malloc(((size_t)a->n + 1) * sizeof(char *));
    if (!a->v) { free(t); free(a); return &yok; }
    kdl_komut_bol(t, boy, a->v);
#ifdef KDL_SAYAC_IP
    KdlArgler *bos = NULL;   /* iki görev birden sorduysa ilk yayımlanan kalır */
    if (!atomic_compare_exchange_strong(&hazir, &bos, a)) { free(t); free(a->v); free(a); return bos; }
#else
    hazir = a;
#endif
    return a;
}
#endif

int32_t kdl_arg_sayi(void) { return kdl_args_al()->n; }

const char *kdl_arg_al(int32_t i) {
    const KdlArgler *a = kdl_args_al();
    return i < 0 || i >= a->n ? "" : a->v[i];
}

/* === Binary dosya I/O (OTP CLI icin) === */

/* dosya_yaz_byte: ham byte dizisini dosyaya yaz (boyut byte yazilir).
 * Mod "wb" — uzeryine yazar. byteler ham KdlDizi* (kdl_dizi_*). */
int32_t kdl_dosya_yaz_byte(const char *yol, const char *byteler, int32_t boyut) {
    if (!yol || !byteler || boyut < 0) return -1;
    FILE *f = kdl_fopen_utf8(yol, "wb");
    if (!f) return -1;
    size_t yazildi = fwrite(byteler, 1, (size_t)boyut, f);
    if (fclose(f) != 0) return -1;
    return (int32_t)yazildi;
}

/* dosya_oku_byte: tum dosyayi byte dizisi olarak oku (heap-allocated).
 * boyut_out NULL degilse boyutu yazar. NULL -> dosya yok / hata. */
const char *kdl_dosya_oku_byte(const char *yol, int32_t *boyut_out) {
    if (!yol) { if (boyut_out) *boyut_out = -1; return NULL; }
    FILE *f = kdl_fopen_utf8(yol, "rb");
    if (!f) { if (boyut_out) *boyut_out = -1; return NULL; }
    fseek(f, 0, SEEK_END);
    long n = ftell(f);
    fseek(f, 0, SEEK_SET);
    if (n < 0 || (int64_t)n >= INT32_MAX) { fclose(f); if (boyut_out) *boyut_out = -1; return NULL; }   /* [D-1088] boy tam32 */
    char *buf = (char *)malloc((size_t)n + 1);
    if (!buf) { fclose(f); if (boyut_out) *boyut_out = -1; return NULL; }
    size_t got = fread(buf, 1, (size_t)n, f);
    int yarim = ferror(f);
    fclose(f);
    if (yarim) { free(buf); if (boyut_out) *boyut_out = -1; return NULL; }
    buf[got] = '\0';
    if (boyut_out) *boyut_out = (int32_t)got;
    return buf;
}

/* === OTP yardimcilari (Linear Types Spec V1 ile entegre) === */

/* Deterministik PRNG (xorshift64), GIZLI DEGER URETMEZ: anahtar `kdl_os_rastgele_doldur`dan gelir. */
static KDL_SAYAC_T kdl_prng_state = 0x123456789abcdef0ULL;   /* bütün görevler tek diziyi paylaşır */

void kdl_prng_seed(uint64_t s) {
    if (s == 0) s = 0x123456789abcdef0ULL;
    kdl_prng_state = s;
}

uint64_t kdl_prng_next64(void) {
    uint64_t e = kdl_prng_state, x;
    do {
        x = e;
        x ^= x << 13;
        x ^= x >> 7;
        x ^= x << 17;
#if __STDC_HOSTED__ && !defined(__STDC_NO_ATOMICS__)
    } while (!atomic_compare_exchange_weak(&kdl_prng_state, &e, x));
#else
        kdl_prng_state = x;
    } while (0);
#endif
    return x;
}

/* kdl_otp_anahtar_uret: N baytlik anahtari ISLETIM SISTEMININ kaynagindan uretir, dosyaya yazar.
 * [D-1095] Eskiden sabit tohumlu xorshift64: her kosu AYNI anahtari yaziyordu.
 * Donus: yazılan byte sayısı (hata: -1). */
int32_t kdl_otp_anahtar_uret(const char *yol, int32_t boyut) {
    if (!yol || boyut <= 0) return -1;
    char *buf = (char *)malloc((size_t)boyut);
    if (!buf) return -1;
    kdl_os_rastgele_doldur((unsigned char *)buf, boyut);
    FILE *f = kdl_fopen_utf8(yol, "wb");
    if (!f) { free(buf); return -1; }
    size_t yazildi = fwrite(buf, 1, (size_t)boyut, f);
    if (fclose(f) != 0) yazildi = 0;   /* [D-1088] tampondaki yazma hatası ancak burada görünür */
    /* Zeroize buf — anahtar artik dosyada, hafizada kalmasin. volatile: free oncesi memset'i derleyici silebilir. */
    for (volatile char *q = buf; q < buf + boyut; q++) *q = 0;
    free(buf);
    return yazildi == (size_t)boyut ? boyut : -1;
}

/* === Capability Spec V1 — yetki<R> object-capability runtime === *
 *
 * Layout (16 byte):
 *   uint64_t id          ; unforgeable PRNG token (id=0 reserved invalid)
 *   uint16_t kaynak_tipi ; 1=Dosya 2=Soket 3=Bellek 4=Donanim 5=OTP_Anahtar
 *   uint16_t izin        ; bit field (CP.5: 1=OKU 2=YAZ 4=CALISTIR 8=SIL 16=DEVRET)
 *   uint8_t  iptal       ; 0=aktif, 1=revoked (geri_al sonrasi)
 *   uint8_t  rezerv[3]   ; alignment
 *
 * Tasarim disiplin:
 *   - id unforgeable (xorshift PRNG; v2 CSPRNG)
 *   - iptal flag tek-yon (0->1), geri donmez
 *   - delege izni ust izinlerle keser (yeni & y.izin); iki izin de sabitse derleyici reddeder (CP004)
 *   - kaynak_tipi sabit (V1: kt yalniz olusturmada)
 *
 * Hata kodlari (kdl_yetki_kontrol return):
 *    0 = OK
 *   -2 = CP002 (revoked)
 *   -3 = CP003 (permission insufficient)
 *   -4 = CP004 (type mismatch — yetki_kontrol_tipi variant'inda) */

#define KDL_KAYNAK_DOSYA        1
#define KDL_KAYNAK_SOKET        2
#define KDL_KAYNAK_BELLEK       3
#define KDL_KAYNAK_DONANIM      4
#define KDL_KAYNAK_OTP_ANAHTAR  5

#define KDL_IZIN_OKU       0x0001
#define KDL_IZIN_YAZ       0x0002
#define KDL_IZIN_CALISTIR  0x0004
#define KDL_IZIN_SIL       0x0008
#define KDL_IZIN_DEVRET    0x0010
#define KDL_IZIN_HEPSI     0x8000

typedef struct {
    uint64_t id;
    uint16_t kaynak_tipi;
    uint16_t izin;
    uint8_t  iptal;
    uint8_t  rezerv[3];
} KdlYetki;

/* PRNG global state — kdl_prng_state'i kullaniyoruz ama ayri seed mantigi.
 * id=0 reserved invalid, dolayisiyla 0 doncerse yeniden uret. */
static uint64_t kdl_yetki_id_uret(void) {
    uint64_t id;
    do {
        id = kdl_prng_next64();
    } while (id == 0);
    return id;
}

/* Yetki olustur — kt=kaynak tipi, izin=bit field. IR `void(ptr, i16, i16)` cagirir (D-268, kdl_yetki_bare.c ile ayni):
 * degerle donus ARM64/SysV'de yazmactan, Win64'te gizli isaretciyle gelir, cagiranin yuvasi bos kaliyordu. */
void kdl_yetki_olustur(KdlYetki *out, uint16_t kt, uint16_t izin) {
    memset(out, 0, sizeof *out);
    out->id = kdl_yetki_id_uret();
    out->kaynak_tipi = kt;
    out->izin = izin;
}

/* Alt yetki: y kalir; yeni id, ayni kaynak, izin = istenen & ust. */
void kdl_yetki_delege(KdlYetki *out, const KdlYetki *y, uint16_t yeni_izin) {
    KdlYetki u = *y;   /* out ile y ayni yuva olabilir */
    kdl_yetki_olustur(out, u.kaynak_tipi, (uint16_t)(yeni_izin & u.izin));
    out->iptal = u.iptal;
}

/* geri_al — mutate: iptal=1. Pointer alir cunku KEMGU 'geri_al(y)' linear
 * tuketim sonrasi y kullanilamaz ama runtime'da gercek nesne flag set. */
void kdl_yetki_geri_al(KdlYetki *y) {
    if (y) {
        y->iptal = 1;
    }
}

/* Yetki kontrol — runtime check (iptal + izin). I/O sarmalayicilarinda
 * cagrilir. Donus:
 *    0 = OK
 *   -2 = CP002 (revoked)
 *   -3 = CP003 (permission insufficient) */
int32_t kdl_yetki_kontrol(KdlYetki y, uint16_t gerekli) {
    if (y.iptal) return -2;
    if (y.id == 0) return -2;  /* invalid yetki */
    if ((uint16_t)(y.izin & gerekli) != gerekli) return -3;
    return 0;
}

/* Tip + izin kontrol — kaynak tipi de check edilir (CP004) */
int32_t kdl_yetki_kontrol_tipi(KdlYetki y, uint16_t beklenen_tip,
                                uint16_t gerekli) {
    if (y.kaynak_tipi != beklenen_tip) return -4;  /* CP004 */
    return kdl_yetki_kontrol(y, gerekli);
}

uint64_t kdl_yetki_id(KdlYetki y) {
    return y.id;
}

uint16_t kdl_yetki_tipi(KdlYetki y) {
    return y.kaynak_tipi;
}

uint16_t kdl_yetki_izin(KdlYetki y) {
    return y.izin;
}

uint8_t kdl_yetki_iptal_mi(KdlYetki y) {
    return y.iptal;
}

/* === Yetki-gated I/O sarmalayicilari (Capability spec CP.7) === */

/* dosya_ac_yetkili: yol+izin ile aç, başarılı ise yetki<Dosya> döner.
 * id=0 -> başarısız. izin bit-field (KDL_IZIN_OKU=1, YAZ=2, ...) */
KdlYetki kdl_dosya_ac_yetkili(const char *yol, uint16_t izin) {
    KdlYetki y;
    y.id = 0;
    y.kaynak_tipi = KDL_KAYNAK_DOSYA;
    y.izin = 0;
    y.iptal = 1;
    y.rezerv[0] = y.rezerv[1] = y.rezerv[2] = 0;
    if (!yol) return y;
    /* Mode string seç */
    const char *c_mod = NULL;
    if (izin & KDL_IZIN_YAZ) c_mod = (izin & KDL_IZIN_OKU) ? "wb+" : "wb";
    else if (izin & KDL_IZIN_OKU) c_mod = "rb";
    else return y;  /* izin yok = ac yok */
    FILE *f = kdl_fopen_utf8(yol, c_mod);
    if (!f) return y;
    /* Basari: yetki uret + handle bir global tabloya ekle (basit v1: id->FILE*)
     * V1'de FILE* dogrudan id yerine kullanilir (id=ptr value, unforgeable yok).
     * Bu Phase 1 — kosmaktan onceki minimal calistirma. V2'de proper id+tablo. */
    y.id = (uint64_t)(uintptr_t)f;
    y.izin = izin;
    y.iptal = 0;
    return y;
}

/* dosya_oku_yetkili: yetki kontrol + tum dosyayi metin oku */
const char *kdl_dosya_oku_yetkili(KdlYetki y) {
    if (kdl_yetki_kontrol_tipi(y, KDL_KAYNAK_DOSYA, KDL_IZIN_OKU) != 0) {
        return NULL;
    }
    FILE *f = (FILE *)(uintptr_t)y.id;
    if (!f) return NULL;
    fseek(f, 0, SEEK_END);
    long n = ftell(f);
    fseek(f, 0, SEEK_SET);
    if (n < 0) return NULL;
    char *buf = (char *)malloc((size_t)n + 1);
    if (!buf) return NULL;
    size_t got = fread(buf, 1, (size_t)n, f);
    buf[got] = '\0';
    return buf;
}

/* dosya_yaz_yetkili: yetki kontrol + metni yaz */
int32_t kdl_dosya_yaz_yetkili(KdlYetki y, const char *s) {
    if (kdl_yetki_kontrol_tipi(y, KDL_KAYNAK_DOSYA, KDL_IZIN_YAZ) != 0) {
        return -1;
    }
    FILE *f = (FILE *)(uintptr_t)y.id;
    if (!f || !s) return -1;
    return (int32_t)fwrite(s, 1, strlen(s), f);
}

/* dosya_kapat_yetkili: geri_al + fclose */
void kdl_dosya_kapat_yetkili(KdlYetki *y) {
    if (!y) return;
    if (y->iptal) return;
    FILE *f = (FILE *)(uintptr_t)y->id;
    if (f) fclose(f);
    y->iptal = 1;
}

/* kdl_otp_xor: msg ile key xor edilir, sonuc dosyaya yazilir.
 * Donus: yazilan byte (-1 hata). Anahtar metinden kisa ise -2. */
int32_t kdl_otp_xor_uygula(const char *msg_yol,
                            const char *anahtar_yol,
                            const char *cikti_yol) {
    if (!msg_yol || !anahtar_yol || !cikti_yol) return -1;
    int32_t msg_n = 0, anahtar_n = 0;
    const char *msg_buf = kdl_dosya_oku_byte(msg_yol, &msg_n);
    if (!msg_buf || msg_n < 0) return -1;
    const char *anahtar_buf = kdl_dosya_oku_byte(anahtar_yol, &anahtar_n);
    if (!anahtar_buf || anahtar_n < 0) {
        memset((void *)msg_buf, 0, (size_t)(msg_n < 0 ? 0 : msg_n));
        free((void *)msg_buf);
        return -1;
    }
    /* OTP guvenligi: anahtar >= mesaj olmali */
    if (anahtar_n < msg_n) {
        memset((void *)msg_buf, 0, (size_t)msg_n);
        memset((void *)anahtar_buf, 0, (size_t)anahtar_n);
        free((void *)msg_buf);
        free((void *)anahtar_buf);
        return -2;
    }
    char *cikti = (char *)malloc((size_t)msg_n);
    if (!cikti) {
        memset((void *)msg_buf, 0, (size_t)msg_n);
        memset((void *)anahtar_buf, 0, (size_t)anahtar_n);
        free((void *)msg_buf);
        free((void *)anahtar_buf);
        return -1;
    }
    for (int32_t i = 0; i < msg_n; i++) {
        cikti[i] = (char)(msg_buf[i] ^ anahtar_buf[i]);
    }
    FILE *f = kdl_fopen_utf8(cikti_yol, "wb");
    if (!f) {
        memset(cikti, 0, (size_t)msg_n);
        memset((void *)msg_buf, 0, (size_t)msg_n);
        memset((void *)anahtar_buf, 0, (size_t)anahtar_n);
        free(cikti);
        free((void *)msg_buf);
        free((void *)anahtar_buf);
        return -1;
    }
    size_t yazildi = fwrite(cikti, 1, (size_t)msg_n, f);
    if (fclose(f) != 0) yazildi = (size_t)msg_n + 1;   /* [D-1088] */
    /* Zeroize tum bufferlari — Linear Types prensibi */
    memset(cikti, 0, (size_t)msg_n);
    memset((void *)msg_buf, 0, (size_t)msg_n);
    memset((void *)anahtar_buf, 0, (size_t)anahtar_n);
    free(cikti);
    free((void *)msg_buf);
    free((void *)anahtar_buf);
    return yazildi == (size_t)msg_n ? msg_n : -1;
}

/* === D.7 SIMD Spec V1 — Hizali Bellek === */

/* kdl_bellek_hizali_al(boyut, hizalama) -> ptr
 *
 * Hizalama 16/32/64 byte (vektör tipi boyutuna gore). NULL doner basarisizsa.
 * Cross-platform:
 *   - POSIX: posix_memalign
 *   - Windows (MSVC/MinGW): _aligned_malloc
 *
 * Hizalama 2^n olmali; degilse implementation-defined.
 * Free icin kdl_bellek_hizali_serbest cagrılmali (Windows MinGW _aligned_free). */
void *kdl_bellek_hizali_al(int64_t boyut, int64_t hizalama) {
    if (boyut <= 0 || hizalama <= 0) return NULL;
#ifdef _WIN32
    return _aligned_malloc((size_t)boyut, (size_t)hizalama);
#else
    void *ptr = NULL;
    if (posix_memalign(&ptr, (size_t)hizalama, (size_t)boyut) != 0) {
        return NULL;
    }
    return ptr;
#endif
}

void kdl_bellek_hizali_serbest(void *p) {
    if (!p) return;
#ifdef _WIN32
    _aligned_free(p);
#else
    free(p);
#endif
}

/* === V2-F4.1 (D-100): F4.0 bölge allokatörünü GÖM ===
 * kdl_bolge.c'yi bu çeviri birimine dahil et → kdl_bolge_olustur/ayir/serbest
 * + sayaçlar kdl_runtime.o içinde tanımlı olur (ayrı kdl_bolge.o link'i GEREKMEZ
 * → harness link satırları değişmez). quote-include kdl_runtime.c'nin dizinini
 * (runtime/) arar. Standalone kdl_bolge.o yalnız birim testinde linklenir;
 * hiçbir hedef kdl_runtime.o + kdl_bolge.o'yu birlikte linklemez → çift-sembol yok. */
#define KDL_PANIK_BOSALT() kdl_panik_bosalt()   /* [D-1365] */
#include "kdl_bolge.c"
static void gorev_bolge_kucuk(KdlBolge *b) { b->ilk_kap = 1024; }
/* [D-1620] Tahliye esigi kullanilan bayti sayar; katilan bolgenin yari bos bloklari da yer tutar. */
static void gorev_bolge_dolu(KdlBolge *b) { if (b->bas) b->eski_kul = kdl_bolge_bayt(b) - b->bas->kullanilan; }

/* ========================================================================
 * [D-829] E4k-A1b — DİZİ ve METİN YÜRÜYÜCÜLERİ (host). KdlDizi burada tanımlı (kdl_dizi.inc) →
 * tip bilgisi gerektiren iki referans tipi burada, tipsiz çekirdek kdl_bolge.c'de (D-828).
 * Derleyici (--tahliye-uret) her yapı için alan alan yürüyen `kdl.tasi.<Ad>` üretir; o yürüyücüler
 * metin alanı için kdl_tahliye_metin, Dizi<T> alanı için kdl_tahliye_dizi(t, yer, <T yürüyücüsü>)
 * çağırır. Sözleşme: `yer` bir değerin ADRESİDİR (yuva/alan/eleman); referans tipte *yer güncellenir.
 *   - metin: R içindeyse NUL dahil kopyalanır. R dışı (literal, malloc'lu opak tutamak, kilit/
 *     dosya — §10.2-2) ASLA kopyalanmaz: NUL'a kadar kopyalamak opak tutamağı bozardı.
 *   - Dizi<T>: başlık R'deyse kopyalanır ve `bolge` alanı R' olur (büyüme yeni bölgeden — §9.1);
 *     R dışı başlık yerinde kalır ama tamponu R'de olabilir (§10.2-6) → tampon AYRICA sınanır.
 *     Tampon boyu kapasite × eleman_byte (BAŞLIKTAN; D-778 dar eleman — sabit 4 varsayılmaz).
 *     İç yürüyüş (eleman yürüyücüsü f) iş listesine girer; başlık başına BİR kez (R içi → ilk
 *     taşımada, R dışı → ilk ziyarette) → paylaşım ve döngüsel grafik sonlanır.
 *   - kdl_tahliye_isle: iş listesini boşaltır (eleman i, veri + i × eleman_byte adresinde). */
void kdl_tahliye_metin(KdlTahliye *t, void *yer) {
    char **y = (char **)yer;
    char *s = y ? *y : NULL;
    if (!s || !kdl_tahliye_icerir(t, s)) return;
    int yeni = 0;
    char *k = (char *)kdl_tahliye_tasi(t, s, (uint64_t)strlen(s) + 1u, &yeni);
    if (!k) kdl_panik("tahliye: metin kopyalanamadi");
    *y = k;
}

void kdl_tahliye_dizi(KdlTahliye *t, void *yer, KdlTahliyeYuruyucu f) {
    KdlDizi **y = (KdlDizi **)yer;
    KdlDizi *d = y ? *y : NULL;
    if (!d) return;
    if (kdl_tahliye_icerir(t, d)) {
        int yeni = 0;
        KdlDizi *n = (KdlDizi *)kdl_tahliye_tasi(t, d, (uint64_t)sizeof(KdlDizi), &yeni);
        if (!n) kdl_panik("tahliye: dizi basligi kopyalanamadi");
        *y = n;
        if (!yeni) return;                       /* zaten taşındı (paylaşım/döngü) */
        n->bolge = kdl_tahliye_hedef(t);
        d = n;
    } else if ((t->gor || (f && d->boyut > 0)) && !kdl_tahliye_ziyaret(t, d)) {
        return;                                  /* R dışı, zaten ziyaret edildi */
    }   /* [D-1957] yaprak ya da boş dizide iş yalnız tamponu taşımaktır, yinelenince bir şey yapmaz: ziyaret kaydı tutulmaz */
    if (!kdl_tahliye_goruntu_ekle(t, d, f)) kdl_panik("tahliye: goruntu buyutulemedi");
    if (d->veri && kdl_tahliye_icerir(t, d->veri)) {
        int yeni = 0;
        void *v = kdl_tahliye_tasi(t, d->veri,
                                   (uint64_t)d->kapasite * (uint64_t)d->eleman_byte, &yeni);
        if (!v) kdl_panik("tahliye: dizi tamponu kopyalanamadi");
        d->veri = v;
    }
    if (f == kdl_tahliye_metin) {
        /* [D-1957] Metin yapraktır: iş listesi ve eleman başına üç çağrı gerekmez. Görüntü kipinde R yoktur, taşınacak da. */
        unsigned char *e = (unsigned char *)d->veri;
        if (!t->gor) for (int32_t i = 0; i < d->boyut; i++) kdl_tahliye_metin(t, e + (size_t)i * (size_t)d->eleman_byte);
        return;
    }
    if (f && d->boyut > 0 && !kdl_tahliye_is_ekle(t, f, d))
        kdl_panik("tahliye: is listesi buyutulemedi");
}

/* [D-841] E4k-A4a-1: üretilen kdl.tasi.isle için eleman adresi; i >= boyut ise NULL (döngü biter). */
void *kdl_tahliye_dizi_eleman(void *dp, int32_t i) {
    KdlDizi *d = (KdlDizi *)dp;
    if (!d || i < 0 || i >= d->boyut) return NULL;
    return (unsigned char *)d->veri + (size_t)i * (size_t)d->eleman_byte;
}

/* [D-1638] kayıt kipindeki gezi biter: liste `b`ye kopyalanır (döngü boyunca yaşar). */
void *kdl_tahliye_goruntu_al(KdlTahliye *t, KdlBolge *b) {
    KdlGoruntu *g = kdl_tahliye_goruntu_topla(t, b);
    if (!g) kdl_panik("tahliye: goruntu ayrilamadi");
    return g;
}
void kdl_tahliye_goruntu_yuru(KdlTahliye *t, const void *gp) {
    const KdlGoruntu *g = (const KdlGoruntu *)gp;
    if (g) kdl_tahliye_ziyaret_ayir(t, g->say / 4);
    for (uint64_t i = 0; g && i < g->say; i++) {
        void *d = g->oge[i].dizi;
        kdl_tahliye_dizi(t, &d, g->oge[i].f);
    }
}

void kdl_tahliye_isle(KdlTahliye *t) {
    KdlTahliyeYuruyucu f;
    void *n;
    while (kdl_tahliye_is_al(t, &f, &n)) {
        void *e;   /* [D-841] eleman adresi üretilen kdl.tasi.isle ile AYNI yoldan */
        for (int32_t i = 0; (e = kdl_tahliye_dizi_eleman(n, i)) != NULL; i++)
            f(t, e);
    }
}

/* [D-834] E4k-A2b tahliye eşiği (host). Taban 512 KB; test ve ölçüm için KEMGU_TAHLIYE_ESIK ortam
 * değişkeniyle (bayt, 0 = her turda tahliye) değiştirilebilir. Okuma bir kez yapılır. */
static KDL_IP int64_t kdl_tahliye_esik_taban = -1;
uint64_t kdl_tahliye_esik_ilk(void) {
    if (kdl_tahliye_esik_taban < 0) {
        const char *e = getenv("KEMGU_TAHLIYE_ESIK");
        kdl_tahliye_esik_taban = (e && *e) ? (int64_t)strtoll(e, NULL, 10) : (int64_t)512 * 1024;
        if (kdl_tahliye_esik_taban < 0) kdl_tahliye_esik_taban = 0;
    }
    return (uint64_t)kdl_tahliye_esik_taban;
}
uint64_t kdl_tahliye_esik_sonra(const KdlBolge *yeni) {
    uint64_t taban = kdl_tahliye_esik_ilk();
    if (taban == 0) return 0;   /* test: her turda tahliye */
    uint64_t iki = 2u * kdl_bolge_kullanim(yeni);
    return iki > taban ? iki : taban;
}

/* [D-1624] KAPALI DÖNGÜ: turun ayırdıklarına tur bitince ulaşan yok. Döngü girişinde bölgenin yeri işaretlenir (işaret bölgenin
 * içindedir), tur başında artık yarım bloğu geçtiyse, döngü çıkışında her zaman işarete dönülür. İşaretten sonra açılan bloklar başta,
 * `kdl_bolge_ekle` ile gelenler sondadır. Eşik 0 (sınama) her turda döner. ASan'da işaretin bloğu kapatılır: turun ayırdığı her şey
 * kendi bloğunda durur, dönüşte `free` edilir, kaçan değer görünür. */
/* `sinir` ilk alandır: derleyicinin `@kdl.tur`u toplam kullanımı onunla satır içinde karşılaştırır (codegen.kem `tur_yardimci`). */
typedef struct { uint64_t sinir; KdlBolgeBlok *bas, *son; KdlBolge *kabuk; uint64_t on, kul, eski_kul; int32_t blok; } KdlBolgeIsaret;
KdlBolge *kdl_bolge_dongu(void) {   /* çoğu döngü az ayırır: ilk blok 1 KB */
    KdlBolge *b = kdl_bolge_olustur();
    if (b) b->ilk_kap = 1024;
    return b;
}
KdlBolgeIsaret *kdl_bolge_isaretle(KdlBolge *b) {
    KdlBolgeBlok *ilk = b->bas;
    uint64_t on = ilk ? ilk->kullanilan : 0;
    KdlBolgeIsaret *m = (KdlBolgeIsaret *)kdl_bolge_ayir(b, sizeof *m);
#ifdef KDL_ASAN
    atomic_fetch_sub_explicit(&kdl_bolge_canli_bayt, b->bas->kapasite - b->bas->kullanilan, memory_order_relaxed);
    b->bas->kapasite = b->bas->kullanilan;
#endif
    m->bas = b->bas; m->son = b->son; m->kabuk = b->kabuk;
    m->on = b->bas == ilk ? on : 0;
    m->kul = b->bas->kullanilan; m->eski_kul = b->eski_kul; m->blok = b->blok_sayisi;
    m->sinir = m->eski_kul + m->kul + (kdl_tahliye_esik_ilk() == 0 ? 1 : KDL_BOLGE_VARSAYILAN / 2);
    return m;
}
static void bloklari_birak(KdlBolgeBlok *x, const KdlBolgeBlok *dur) {
    while (x != dur) {
        KdlBolgeBlok *s = x->sonraki;
        atomic_fetch_sub_explicit(&kdl_bolge_canli_bayt, x->kapasite, memory_order_relaxed);
        free(x);
        x = s;
    }
}
static void isarete_don(KdlBolge *b, const KdlBolgeIsaret *m, uint64_t kul) {
    KdlBolgeIsaret i = *m;
    bloklari_birak(b->bas, i.bas);
    bloklari_birak(i.son->sonraki, NULL);
    i.son->sonraki = NULL;
    if (kdl_tahliye_esik_ilk() == 0 && i.bas->kullanilan > i.kul) memset(i.bas->veri + i.kul, 0xDD, (size_t)(i.bas->kullanilan - i.kul));
    i.bas->kullanilan = kul;
    for (KdlBolge *c = b->kabuk; c != i.kabuk; ) { KdlBolge *s = c->kabuk; kabuk_ver(c); c = s; }
    b->bas = i.bas; b->son = i.son; b->kabuk = i.kabuk; b->eski_kul = i.eski_kul; b->blok_sayisi = i.blok;
}
void kdl_bolge_tur(KdlBolge *b, const KdlBolgeIsaret *m) {
    if (b->eski_kul + b->bas->kullanilan >= m->sinir) isarete_don(b, m, m->kul);
}
void kdl_bolge_don(KdlBolge *b, const KdlBolgeIsaret *m) { isarete_don(b, m, m->on); }

/* [D-840] E4k-A3c — HAM YAZIMDA YÜKSELTME (tasarım §9.4-2). `güvensiz` kodda ham işaretçi üzerinden
 * (`*p = v`) yazılan, bölge referansı taşıyan bir değer, hedef YIĞIN DIŞINDAYSA (fiziksel sayfa, küresel
 * bellek …) önce KÜRESEL bölgeye derin kopyalanır: izlenmeyen bellekte R'yi gösteren işaretçi kalmaz.
 * Hedef yığındaysa (döngü işlevinin çerçevesi ve altındaki çağrılan çerçeveler: [o anki sp, döngü çerçeve
 * adresi]) yükseltme YOK — orası bir köktür ya da ölü bir çerçevedir (D-781); her yazımı yükseltmek
 * kabuğun yığın köklerine yazdığı değerleri küresel bölgede biriktirirdi.
 * Etkin döngü bölgesi her tur başında bildirilir (`kdl_tahliye_dongu_gir`; tek çekirdek — §9.6 A4). */
static KDL_IP KdlBolge *kdl_tahliye_aktif_R = NULL;   /* döngü kendi görevinindir */
static KDL_IP uintptr_t kdl_tahliye_yigin_ust = 0;
KDL_SAYAC_T kdl_tahliye_yukseltme_sayisi = 0;   /* teşhis/test */
void kdl_tahliye_dongu_gir(KdlBolge *R, void *cerceve) {
    /* [D-1066] Çağrı başına bir döngü bölgesi `ver`de üst bölgeye eklenir; ilk bloğu 64 KB olursa kısa metin döndüren her
     * çağrı 64 KB ayırır. İlk blok 1 KB, sonrakiler 64 KB. İki katına çıkan ara boylar ayırıcıda yeniden kullanılamayan
     * boşluk bıraktı: çekirdek kabuğunu derlemenin tepe belleği 111 → 123 MB (1 KB + 64 KB: 110). */
    if (R && !R->bas) R->ilk_kap = 1024;
    kdl_tahliye_aktif_R = R;
    kdl_tahliye_yigin_ust = (uintptr_t)cerceve;
}
void kdl_tahliye_dongu_cik(void) { kdl_tahliye_aktif_R = NULL; kdl_tahliye_yigin_ust = 0; }
/* ic ice tahliye dongusu: dongu girisinde onceki durum okunur, `ver` cikisinda geri yuklenir */
KdlBolge *kdl_tahliye_aktif_al(void) { return kdl_tahliye_aktif_R; }
void *kdl_tahliye_ust_al(void) { return (void *)kdl_tahliye_yigin_ust; }
/* [D-841] A4a-1: yükseltme üç adıma bölündü — runtime HIÇ dolaylı çağrı yapmaz (çekirdek .kem runtime'ı
 * ham işlev işaretçisinden çağıramaz). Derleyici: t = basla(hedef, sp); t != NULL ise yürüyücü(t, yuva) +
 * kdl.tasi.isle(t) (üretilen) + bitir(t). basla: etkin döngü yoksa ya da hedef yığındaysa NULL. */
KdlTahliye *kdl_tahliye_yukselt_basla(void *hedef, void *sp) {
    if (!kdl_tahliye_aktif_R) return NULL;
    uintptr_t h = (uintptr_t)hedef;
    if (h >= (uintptr_t)sp && h <= kdl_tahliye_yigin_ust) return NULL;   /* yığın: kök ya da ölü çerçeve */
    KdlTahliye *t = kdl_tahliye_basla(kdl_tahliye_aktif_R, kdl_global_bolge_al());
    if (!t) kdl_panik("tahliye: yukseltme baslatilamadi");
    return t;
}
void kdl_tahliye_yukselt_bitir(KdlTahliye *t) {
    kdl_tahliye_bitir(t);
    KDL_SAYAC_ART(kdl_tahliye_yukseltme_sayisi);
}
