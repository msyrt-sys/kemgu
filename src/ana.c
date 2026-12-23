#include "lexer.h"
#include "parser.h"
#include "ast.h"
#include "ast_yazdir.h"
#include "arena.h"
#include "tip.h"
#include "sembol.h"
#include "tip_kontrol.h"
#include "llvm.h"
#include "arayuz.h"
#include "lsp.h"
#include "arayuz.h"
#include "wcet.h"
#include "hata.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifdef _WIN32
#include <windows.h>   /* MultiByteToWideChar — UTF-8 dosya yolu (kütüphane/) */
#include <wchar.h>
#include <fcntl.h>     /* _O_BINARY — LSP stdio çerçevesi */
#include <io.h>        /* _setmode, _fileno */
#endif

/*
 * KEMGU CLI:
 *   kemgu [--token | --parse | --check | --llvm] [dosya]
 *
 * Mod yoksa (default): --check
 *
 * --token: lexer akisini yazdir
 * --parse: parser calistir + AST yazdir
 * --check: parser + tip kontrol (default)
 * --llvm:  parser + LLVM IR text yazdir
 *
 * Dosya argumani yoksa stdin'den okur.
 */

typedef enum { MOD_TOKEN, MOD_PARSE, MOD_AST, MOD_CHECK, MOD_CHECKDUMP, MOD_LLVM, MOD_LSP, MOD_ARAYUZ, MOD_BAGIMLILIK } Mod;

/* [D-1012] UTF-8 BOM (Windows duzenleyicileri) kaynagin parcasi degildir. */
static void bom_soy(char *s) {
    if ((unsigned char)s[0] == 0xEF && (unsigned char)s[1] == 0xBB && (unsigned char)s[2] == 0xBF)
        memmove(s, s + 3, strlen(s + 3) + 1);
}

static char *dosya_oku(const char *dosya_adi) {
    FILE *f = fopen(dosya_adi, "rb");
    if (!f) {
        fprintf(stderr, "Dosya acilamadi: %s\n", dosya_adi);
        return NULL;
    }
    fseek(f, 0, SEEK_END);
    long boyut = ftell(f);
    fseek(f, 0, SEEK_SET);
    if (boyut < 0) { fclose(f); return NULL; }
    char *tampon = (char *)malloc((size_t)boyut + 1);
    if (!tampon) { fclose(f); return NULL; }
    size_t okunan = fread(tampon, 1, (size_t)boyut, f);
    tampon[okunan] = '\0';
    fclose(f);
    bom_soy(tampon);
    return tampon;
}

static char *stdin_oku(void) {
    size_t kapasite = 4096;
    size_t uzunluk = 0;
    char *tampon = (char *)malloc(kapasite);
    if (!tampon) return NULL;
    int c;
    while ((c = getchar()) != EOF) {
        if (uzunluk + 1 >= kapasite) {
            kapasite *= 2;
            char *yeni = (char *)realloc(tampon, kapasite);
            if (!yeni) { free(tampon); return NULL; }
            tampon = yeni;
        }
        tampon[uzunluk++] = (char)c;
    }
    tampon[uzunluk] = '\0';
    bom_soy(tampon);
    return tampon;
}

/* Self-host diff-oracle formatı (D-035 ADIM-0 / lexer-M1):
 *   <TIP>\t<satır>\t<sütün>\t<offset>\t<uzunluk>
 * Eski format (`%-20s "%.*s"\t\t%d:%d`) ham lexeme'i gömüyordu — string
 * literal'deki `"`/newline formatı bozardı + 20-char padding/çift-tab parse-zor.
 * Yeni format: ham lexeme YOK (offset+uzunluk'tan kaynaktan kurtarılır) →
 * kaçış-kopyalama riski sıfır; tek-tab → makine-parse-edilebilir; KEMGU-lexer
 * birebir aynı satırı üretir → `diff` = otomatik doğruluk (sıfır-diff oracle). */
static int mode_token(const char *kaynak, const char *dosya_adi) {
    Lexer l;
    lexer_baslat(&l, kaynak, dosya_adi);
    Token t;
    do {
        t = lexer_sonraki_token(&l);
        long ofset = (long)(t.baslangic - kaynak);
        printf("%s\t%d\t%d\t%ld\t%d\n",
               token_tipi_adi(t.tip), t.satir, t.sutun, ofset, t.uzunluk);
    } while (t.tip != TOK_DOSYA_SONU);
    return 0;
}

static int mode_parse(const char *kaynak, const char *dosya_adi) {
    Arena *a = arena_olustur(0);
    if (!a) {
        fprintf(stderr, "Arena olusturulamadi\n");
        return 1;
    }

    Lexer l;
    lexer_baslat(&l, kaynak, dosya_adi);
    Parser p;
    parser_baslat(&p, &l, a, dosya_adi, kaynak);

    Dugum *prog = parser_calistir(&p);

    printf("=== AST ===\n");
    ast_yazdir(prog, stdout);
    printf("\n=== Toplam parser hata sayisi: %d ===\n", p.hata_sayisi);

    int rc = (p.hata_sayisi > 0) ? 1 : 0;
    arena_serbest(a);
    return rc;
}

/* [D-813] --arayuz: modülün `genel` öğelerinin arayüzü (D7a). Yalnız ayrıştırma —
 * tip denetimi ve modül yükleme YOK (arayüz dosyanın kendi bildirimlerinden çıkar).
 * Ayrıştırma hatasında çıktı yok, çıkış 1 (self-host aynası aynı). */
static int mode_arayuz(const char *kaynak, const char *dosya_adi) {
    Arena *a = arena_olustur(0);
    if (!a) { fprintf(stderr, "Arena olusturulamadi\n"); return 1; }
    Lexer l;
    lexer_baslat(&l, kaynak, dosya_adi);
    Parser p;
    parser_baslat(&p, &l, a, dosya_adi, kaynak);
    Dugum *prog = parser_calistir(&p);
    int rc = (p.hata_sayisi > 0) ? 1 : 0;
    if (rc == 0) arayuz_yaz(stdout, prog);
    arena_serbest(a);
    return rc;
}

/* --ast: DÜZ AST dump (self-host parser diff-oracle, D-043). Yalnız ağaç —
 * başlık/özet yok (--parse insan-okunur; --ast makine/diff). */
static int mode_ast(const char *kaynak, const char *dosya_adi) {
    Arena *a = arena_olustur(0);
    if (!a) { fprintf(stderr, "Arena olusturulamadi\n"); return 1; }
    Lexer l;
    lexer_baslat(&l, kaynak, dosya_adi);
    Parser p;
    parser_baslat(&p, &l, a, dosya_adi, kaynak);
    Dugum *prog = parser_calistir(&p);
    ast_duz_yaz(prog, stdout, 0);
    int rc = (p.hata_sayisi > 0) ? 1 : 0;
    arena_serbest(a);
    return rc;
}

/* ============================================================
 * A: Cok-dosya modul yukleyici (whole-program, iki-fazli)
 * ============================================================
 *
 * Giris dosyasinin yeni-bicim 'kullan' grafigini BFS ile gezer:
 * her erisilebilir modul dosyasi BIR KEZ parse edilir ve sentetik
 * DUGUM_MODUL (dosya_modulu=1) olarak program AST'sinin BASINA
 * eklenir. Ardindan tip_kontrol_program tek namespaced sembol
 * tablosunu kurar (faz-1 kayit + faz-2 kullan baglari) ve B'nin
 * resolver'i capraz-dosya adlari MODUL_UYESI binding'iyle cozer;
 * codegen ayni AST'den tum modulleri @modul.ad olarak emit eder.
 *
 * Arama yolu (ILK eslesme kazanir):
 *   1) ice-aktaran dosyanin dizini
 *   2) proje koku (cwd)
 *   3) kütüphane/
 * Modul = dosya: dizi.kem => modul 'dizi'. Ayni ada ikinci yukleme
 * yok (ad bazli dedup — dongusel import dogal olarak sonlanir).
 * Cok-segment ciplak 'kullan a::b;' LEGACY duzlestirme yolundadir
 * (tip_kontrol/llvm icindeki eski yol) — buraya girmez. */

/* fopen Windows'ta ANSI codepage kullanir — UTF-8 yol (kütüphane/)
 * bozulur. UTF-8 -> UTF-16 cevirip _wfopen. */
static FILE *dosya_ac_utf8(const char *yol, const char *kip) {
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

/* Dosya icerigini arena'ya oku; NULL = acilamadi. */
static char *dosya_icerik_oku(Arena *a, const char *yol) {
    FILE *f = dosya_ac_utf8(yol, "rb");
    if (!f) return NULL;
    fseek(f, 0, SEEK_END);
    long boyut = ftell(f);
    fseek(f, 0, SEEK_SET);
    if (boyut < 0) { fclose(f); return NULL; }
    char *icerik = (char *)arena_ayir(a, (size_t)boyut + 1);
    if (!icerik) { fclose(f); return NULL; }
    size_t okunan = fread(icerik, 1, (size_t)boyut, f);
    icerik[okunan] = '\0';
    fclose(f);
    bom_soy(icerik);
    return icerik;
}

/* yol'un dizin kismini out'a yaz ("a/b/c.kem" -> "a/b"); dizin yoksa "." */
static void dizin_al(const char *yol, char *out, size_t n) {
    int son = -1;
    for (int i = 0; yol[i]; i++) {
        if (yol[i] == '/' || yol[i] == '\\') son = i;
    }
    if (son < 0 || (size_t)son + 1 >= n) {
        snprintf(out, n, ".");
        return;
    }
    memcpy(out, yol, (size_t)son);
    out[son] = '\0';
}

typedef struct KullanIsi {
    const Dugum *k;               /* yeni-bicim DUGUM_KULLAN */
    const char *ithalatci_yol;    /* iceren dosyanin yolu (arama + hata) */
    const char *ithalatci_kaynak; /* hata konum raporu icin */
} KullanIsi;

typedef struct YukluAd {
    const char *ad;
    int uz;
    const char *yol;      /* [D-988] G63: hangi dosyadan */
    const char *icerik;
    struct YukluAd *sonraki;
} YukluAd;

/* prog uyelerini yeni-bicim kullan'larla isi listesine ekle */
static int kullan_isleri_topla(Arena *a, Dugum *const *uyeler, int sayi,
                               const char *yol, const char *kaynak,
                               KullanIsi **isler, int *is_sayi, int *kap) {
    for (int i = 0; i < sayi; i++) {
        const Dugum *u = uyeler[i];
        if (!u || u->tip != DUGUM_KULLAN) continue;
        if (*is_sayi == *kap) {
            int yeni_kap = *kap == 0 ? 16 : *kap * 2;
            KullanIsi *yeni = (KullanIsi *)arena_ayir(a,
                sizeof(KullanIsi) * (size_t)yeni_kap);
            if (!yeni) return 0;
            if (*isler) {
                memcpy(yeni, *isler, sizeof(KullanIsi) * (size_t)*is_sayi);
            }
            *isler = yeni;
            *kap = yeni_kap;
        }
        (*isler)[*is_sayi].k = u;
        (*isler)[*is_sayi].ithalatci_yol = yol;
        (*isler)[*is_sayi].ithalatci_kaynak = kaynak;
        (*is_sayi)++;
    }
    return 1;
}

/* Faz-1: kesfet + parse + sentetik DUGUM_MODUL olarak prog'a ekle.
 * Hata sayisi doner (0 = temiz). prog mutate edilir. */
/* [D-822] D7e2 `--arayuz-dizini D`: yükleyici `D/<yol>.kemi` varsa ve çevrilebiliyorsa
 * modülün KAYNAĞI yerine arayüzünü (imza kaynağı, gövdesiz) okur; yoksa kaynağa düşer. */
static const char *g_arayuz_dizini = NULL;

/* [D-820] `--bagimliliklar`: yükleyici her yüklediği modülü `yol\tdosya` basar. */
static FILE *g_bagimlilik_out = NULL;

/* Modul kaynagini arama yolunda bul: aday'a yol yazar, icerigi doner (NULL = yok). */
static char *modul_kaynak_bul(Arena *a, const char *dizin, const char *yol_fiz,
                              const char *giris_yolu, char *aday, size_t n) {
    for (int deneme = 0; deneme < 3; deneme++) {
        if (deneme == 0) {
            snprintf(aday, n, "%s/%s.kem", dizin, yol_fiz);
        } else if (deneme == 1) {
            snprintf(aday, n, "%s.kem", yol_fiz);
        } else {
            snprintf(aday, n, "k\xc3\xbct\xc3\xbcphane/%s.kem", yol_fiz);
        }
        /* Giris dosyasinin kendisi modul olarak yuklenemez */
        if (strcmp(aday, giris_yolu) == 0) continue;
        char *icerik = dosya_icerik_oku(a, aday);
        if (icerik) return icerik;
    }
    return NULL;
}

/* [D-580] `::` -> `/` : modul ADI mantiksaldir (`a::b::c`), DOSYA yolu fizikseldir (`a/b/c.kem`). */
static void modul_yol_fiziksel(const char *mad, int muz, char *cikti, int n) {
    int fi = 0;
    for (int mi = 0; mi < muz && fi < n - 1; mi++) {
        if (mad[mi] == ':' && mi + 1 < muz && mad[mi + 1] == ':') {
            cikti[fi++] = '/';
            mi++;
        } else {
            cikti[fi++] = mad[mi];
        }
    }
    cikti[fi] = 0;
}

static int modulleri_yukle(Arena *a, Dugum *prog,
                           const char *giris_yolu, const char *giris_kaynak) {
    if (!prog || prog->tip != DUGUM_PROGRAM) return 0;

    KullanIsi *isler = NULL;
    int is_sayi = 0, is_kap = 0;
    YukluAd *yuklu = NULL;
    Dugum **moduller = NULL;
    int modul_sayi = 0, modul_kap = 0;
    int hata = 0;

    kullan_isleri_topla(a, prog->veri.program.uyeler,
                        prog->veri.program.sayi,
                        giris_yolu, giris_kaynak,
                        &isler, &is_sayi, &is_kap);

    for (int wi = 0; wi < is_sayi; wi++) {
        const Dugum *k = isler[wi].k;
        const char *mad = k->veri.kullan.yol;
        int muz = k->veri.kullan.yol_uzunluk;
        if (!mad || muz <= 0) continue;

        /* Ad bazli dedup (dongusel/elmas import sonlanir) */
        const YukluAd *zaten = NULL;
        for (const YukluAd *y = yuklu; y; y = y->sonraki) {
            if (y->uz == muz && memcmp(y->ad, mad, (size_t)muz) == 0) {
                zaten = y;
                break;
            }
        }
        if (zaten) {
            /* [D-988] G63: modulun kimligi YOLUDUR; ayni yol bu dosyadan BASKA bir dosyaya
             * cozuluyorsa ilk yuklenen sessizce kazaniyordu (olculdu: ayni `uc::uc()` 21 yerine 3).
             * Icerik esitse (ayni dosyanin iki yazimi) sorun yok. */
            char yf[512], dz[512], ad2[2048];
            modul_yol_fiziksel(mad, muz, yf, (int)sizeof(yf));
            dizin_al(isler[wi].ithalatci_yol, dz, sizeof(dz));
            char *ic2 = zaten->icerik
                ? modul_kaynak_bul(a, dz, yf, giris_yolu, ad2, sizeof(ad2)) : NULL;
            if (ic2 && strcmp(ad2, zaten->yol) != 0 && strcmp(ic2, zaten->icerik) != 0) {
                char ip[4600];
                snprintf(ip, sizeof(ip), "y\xc3\xbcklenen: %s \xc2\xb7 buradan: %s", zaten->yol, ad2);
                hata_raporla(isler[wi].ithalatci_yol, isler[wi].ithalatci_kaynak,
                             k->satir, k->sutun, "T046",
                             "kullan: ayn\xc4\xb1 mod\xc3\xbcl yolu iki ayr\xc4\xb1 dosyaya "
                             "\xc3\xa7\xc3\xb6z\xc3\xbcl\xc3\xbcyor", ip);
                hata++;
            }
            continue;
        }

        /* Arama yolu: ithalatci dizini -> proje koku -> kütüphane/ */
        char yol_fiz[512];
        modul_yol_fiziksel(mad, muz, yol_fiz, (int)sizeof(yol_fiz));
        char aday[2048];   /* [D-580] dizin+yol_fiz+".kem" sigmali */
        char dizin[512];
        dizin_al(isler[wi].ithalatci_yol, dizin, sizeof(dizin));
        char *icerik = NULL;
        const char *bulunan_yol = NULL;
        char *yol_kalici = NULL;
        int imza_kipi = 0;   /* [D-822] */
        if (g_arayuz_dizini) {
            snprintf(aday, sizeof(aday), "%s/%s.kemi", g_arayuz_dizini, yol_fiz);
            char *ar = dosya_icerik_oku(a, aday);
            char *ks = ar ? arayuz_kaynaga(ar) : NULL;
            if (ks) {
                size_t kn = strlen(ks);
                icerik = (char *)arena_ayir(a, kn + 1);
                if (icerik) { memcpy(icerik, ks, kn + 1); imza_kipi = 1; }
                free(ks);
            }
            /* [D-823] D7e2b: imza kaynağının kendi `kullan`ları (ITHAL/YENIDEN) modülün
             * KAYNAK dizinine göre çözülmeli — yükleyici geçişli işleri `yol_kalici`nın
             * dizininden arar. Kaynak bulunursa yol onu gösterir (yalnız dizin için;
             * içerik arayüzden); bulunamazsa arayüz yolu kalır. */
            if (imza_kipi) {
                char kaynak_aday[2048];
                const char *bul = NULL;
                for (int deneme = 0; deneme < 3 && !bul; deneme++) {
                    if (deneme == 0)
                        snprintf(kaynak_aday, sizeof(kaynak_aday), "%s/%s.kem", dizin, yol_fiz);
                    else if (deneme == 1)
                        snprintf(kaynak_aday, sizeof(kaynak_aday), "%s.kem", yol_fiz);
                    else
                        snprintf(kaynak_aday, sizeof(kaynak_aday),
                                 "k\xc3\xbct\xc3\xbcphane/%s.kem", yol_fiz);
                    if (strcmp(kaynak_aday, giris_yolu) == 0) continue;
                    /* UTF-8 yol (Windows `kütüphane/`, D-362) → depodaki okuyucu */
                    if (dosya_icerik_oku(a, kaynak_aday)) bul = kaynak_aday;
                }
                if (bul) memcpy(aday, kaynak_aday, sizeof(aday));
            }
        }
        if (!icerik) icerik = modul_kaynak_bul(a, dizin, yol_fiz, giris_yolu, aday, sizeof(aday));
        if (!icerik) {
            hata_raporla(isler[wi].ithalatci_yol, isler[wi].ithalatci_kaynak,
                         k->satir, k->sutun, "T040",
                         "kullan: mod\xc3\xbcl dosyas\xc4\xb1 bulunamad\xc4\xb1",
                         "arama yolu: dosya dizini, proje k\xc3\xb6k\xc3\xbc, "
                         "k\xc3\xbct\xc3\xbcphane/");
            hata++;
            continue;
        }
        bulunan_yol = aday;

        /* Yol kalici kopya (parser hata mesajlari + ithalatci dizini) */
        {
            size_t yuz = strlen(bulunan_yol);
            yol_kalici = (char *)arena_ayir(a, yuz + 1);
            if (!yol_kalici) { hata++; continue; }
            memcpy(yol_kalici, bulunan_yol, yuz + 1);
        }

        /* Parse */
        Lexer ml;
        lexer_baslat(&ml, icerik, yol_kalici);
        Parser mp;
        parser_baslat(&mp, &ml, a, yol_kalici, icerik);
        mp.ust_imza = imza_kipi;   /* [D-822] */
        Dugum *fprog = parser_calistir(&mp);
        if (!fprog || mp.hata_sayisi > 0) {
            hata += mp.hata_sayisi > 0 ? mp.hata_sayisi : 1;
            continue;
        }

        /* Sentetik dosya-modul dugumu */
        Dugum *md = dugum_olustur(a, DUGUM_MODUL, k->satir, k->sutun);
        if (!md) { hata++; continue; }
        md->veri.modul.ad = mad;   /* kullan.yol arena'da null-terminated */
        md->veri.modul.ad_uzunluk = muz;
        md->veri.modul.uyeler = fprog->veri.program.uyeler;
        md->veri.modul.sayi = fprog->veri.program.sayi;
        md->veri.modul.dosya_modulu = 1;

        if (modul_sayi == modul_kap) {
            int yeni_kap = modul_kap == 0 ? 8 : modul_kap * 2;
            Dugum **yeni = (Dugum **)arena_ayir(a,
                sizeof(Dugum *) * (size_t)yeni_kap);
            if (!yeni) { hata++; continue; }
            if (moduller) {
                memcpy(yeni, moduller, sizeof(Dugum *) * (size_t)modul_sayi);
            }
            moduller = yeni;
            modul_kap = yeni_kap;
        }
        moduller[modul_sayi++] = md;
        if (g_bagimlilik_out)   /* [D-820]; [D-823] 3. sütun: içerik nereden okundu */
            fprintf(g_bagimlilik_out, "%.*s\t%s\t%s\n", muz, mad, yol_kalici,
                    imza_kipi ? "arayuz" : "kaynak");

        /* Yuklu olarak isaretle */
        YukluAd *ya = (YukluAd *)arena_ayir_sifir(a, sizeof(YukluAd));
        if (ya) {
            ya->ad = mad;
            ya->uz = muz;
            ya->yol = yol_kalici;
            ya->icerik = imza_kipi ? NULL : icerik;   /* arayuzden okunan: karsilastirma yok */
            ya->sonraki = yuklu;
            yuklu = ya;
        }

        /* Transitif: yuklenen dosyanin kendi kullan'lari */
        kullan_isleri_topla(a, fprog->veri.program.uyeler,
                            fprog->veri.program.sayi,
                            yol_kalici, icerik,
                            &isler, &is_sayi, &is_kap);
    }

    /* [D-814] D7b glob import: `kullan m::*;` — modül yüklendikten SONRA (adlar ancak o zaman
     * bilinir) listeyi modülün `genel` üst düzey işlev/yapı/çeşit/sabit adlarıyla, kaynak
     * sırasında, `secili_adlar`a aç. Sonrası seçili importun yoludur (T041 gereksiz: yalnız
     * `genel` adlar girer; çakışmalar seçili importtaki tanıyı alır). `genel` öğesi olmayan
     * modülde liste boş kalır → düğüm düz `kullan m;` gibi davranır (self aynası aynı). */
    for (int wi = 0; wi < is_sayi; wi++) {
        Dugum *k = (Dugum *)isler[wi].k;
        if (!k->veri.kullan.glob_mi) continue;
        const Dugum *md = NULL;
        for (int mi = 0; mi < modul_sayi && !md; mi++) {
            const Dugum *m = moduller[mi];
            if (m->veri.modul.ad_uzunluk == k->veri.kullan.yol_uzunluk &&
                memcmp(m->veri.modul.ad, k->veri.kullan.yol, (size_t)k->veri.kullan.yol_uzunluk) == 0)
                md = m;
        }
        if (!md) continue;   /* yüklenemeyen modül: tanısı (T040) seçili importtaki gibi */
        int n = 0;
        for (int ui = 0; ui < md->veri.modul.sayi; ui++) {
            const Dugum *u = md->veri.modul.uyeler[ui];
            if (u && ((u->tip == DUGUM_ISLEV && u->veri.islev.genel_mi) ||
                      (u->tip == DUGUM_YAPI && u->veri.yapi.genel_mi) ||
                      (u->tip == DUGUM_CESIT && u->veri.cesit.genel_mi) ||
                      (u->tip == DUGUM_SABIT && u->veri.sabit.genel_mi))) n++;
        }
        if (n == 0) continue;
        char **adlar = (char **)arena_ayir(a, sizeof(char *) * (size_t)n);
        int *uzlar = (int *)arena_ayir(a, sizeof(int) * (size_t)n);
        if (!adlar || !uzlar) { hata++; continue; }
        int j = 0;
        for (int ui = 0; ui < md->veri.modul.sayi; ui++) {
            const Dugum *u = md->veri.modul.uyeler[ui];
            if (!u) continue;
            const char *ad = NULL; int uz = 0;
            if (u->tip == DUGUM_ISLEV && u->veri.islev.genel_mi) { ad = u->veri.islev.ad; uz = u->veri.islev.ad_uzunluk; }
            else if (u->tip == DUGUM_YAPI && u->veri.yapi.genel_mi) { ad = u->veri.yapi.ad; uz = u->veri.yapi.ad_uzunluk; }
            else if (u->tip == DUGUM_CESIT && u->veri.cesit.genel_mi) { ad = u->veri.cesit.ad; uz = u->veri.cesit.ad_uzunluk; }
            else if (u->tip == DUGUM_SABIT && u->veri.sabit.genel_mi) { ad = u->veri.sabit.ad; uz = u->veri.sabit.ad_uzunluk; }
            if (ad) { adlar[j] = (char *)ad; uzlar[j] = uz; j++; }
        }
        k->veri.kullan.secili_adlar = adlar;
        k->veri.kullan.secili_uzunluklar = uzlar;
        k->veri.kullan.secili_sayi = j;
    }

    /* Splice: [dosya-moduller..., orijinal uyeler...] */
    if (modul_sayi > 0) {
        int eski_sayi = prog->veri.program.sayi;
        Dugum **yeni = (Dugum **)arena_ayir(a,
            sizeof(Dugum *) * (size_t)(modul_sayi + eski_sayi));
        if (yeni) {
            memcpy(yeni, moduller, sizeof(Dugum *) * (size_t)modul_sayi);
            memcpy(yeni + modul_sayi, prog->veri.program.uyeler,
                   sizeof(Dugum *) * (size_t)eski_sayi);
            prog->veri.program.uyeler = yeni;
            prog->veri.program.sayi = modul_sayi + eski_sayi;
        }
    }
    return hata;
}

/* [D-820] D7e1 `--bagimliliklar`: dosyanın GEÇİŞLİ modül listesi (yükleme
 * sırasıyla `yol\tdosya`). Ayrı birim yapımı her biri için `--birim-modul yol`
 * çağırır; yükleme hatası çıkış 1. */
static int mode_bagimlilik(const char *kaynak, const char *dosya_adi) {
    Arena *a = arena_olustur(0);
    if (!a) { fprintf(stderr, "Arena olusturulamadi\n"); return 1; }
    Lexer l;
    lexer_baslat(&l, kaynak, dosya_adi);
    Parser p;
    parser_baslat(&p, &l, a, dosya_adi, kaynak);
    Dugum *prog = parser_calistir(&p);
    int rc = (p.hata_sayisi > 0 || !prog) ? 1 : 0;
    if (rc == 0) {
        g_bagimlilik_out = stdout;
        rc = modulleri_yukle(a, prog, dosya_adi, kaynak) > 0 ? 1 : 0;
        g_bagimlilik_out = NULL;
    }
    arena_serbest(a);
    return rc;
}

static int mode_check(const char *kaynak, const char *dosya_adi) {
    Arena *a = arena_olustur(0);
    if (!a) {
        fprintf(stderr, "Arena olusturulamadi\n");
        return 1;
    }

    Lexer l;
    lexer_baslat(&l, kaynak, dosya_adi);
    Parser p;
    parser_baslat(&p, &l, a, dosya_adi, kaynak);
    Dugum *prog = parser_calistir(&p);

    int parser_hata = p.hata_sayisi;
    int yukleme_hata = 0;
    int tk_hata = 0;
    int rt_hata = 0;

    if (parser_hata == 0 && prog) {
        /* A: cok-dosya modul yukleme (kesfet + parse + splice) —
         * tip kontrolu tum modulleri tek tabloda gorur. */
        yukleme_hata = modulleri_yukle(a, prog, dosya_adi, kaynak);

        Scope *g = scope_olustur(a, SCOPE_GLOBAL, NULL);
        TipKontrol tk;
        tip_kontrol_baslat(&tk, a, g, dosya_adi, kaynak);
        tk.uyari_etkin = 1;   /* [D-919] D7c2 1. adim: U045 yalniz --check'te (stderr) */
        tip_kontrol_program(&tk, prog);
        tk_hata = tk.hata_sayisi;

        /* Realtime Spec V1: gerçekzamanlı işlevler icin RT001-RT005
         * denetimi + WCET hesabı (sembol tablosu hazır olunca). */
        WcetKontrol wk;
        wcet_kontrol_baslat(&wk, a, g, dosya_adi, kaynak);
        wcet_kontrol_program(&wk, prog);
        rt_hata = wk.hata_sayisi;
    }

    int toplam = parser_hata + yukleme_hata + tk_hata + rt_hata;
    if (toplam == 0) {
        fprintf(stdout, "OK: %s — tip kontrolu basarili.\n", dosya_adi);
    } else {
        fprintf(stdout,
                "HATA: %s — parser %d, yukleme %d, tip kontrol %d, "
                "realtime %d (toplam %d hata).\n",
                dosya_adi, parser_hata, yukleme_hata, tk_hata, rt_hata,
                toplam);
    }

    arena_serbest(a);
    return toplam > 0 ? 1 : 0;
}

/* --checkdump: SELF-HOST tip denetleyici diff-oracle (Aşama 2, D-051).
 * Tip-kontrol hatalarını DÜZ formatta dök: <KOD>\t<satır>\t<sütün> (callback
 * sırasıyla), hata yoksa "OK". KEMGU-checker aynı çıktıyı üretecek → accept/reject
 * + tanı paritesi. (Parser/yükleme/wcet hataları da toplanır; TC korpusu temiz
 * parse eder → yalnız T/L/M kodları.) */
typedef struct { char kod[24]; int satir; int sutun; } CheckHata;
static CheckHata g_check_hatalar[8192];
static int g_check_hata_sayi = 0;
static void check_topla_cb(int satir, int sutun, const char *kod,
                           const char *mesaj, const char *ipucu, void *ctx) {
    (void)mesaj; (void)ipucu; (void)ctx;
    if (g_check_hata_sayi < 8192) {
        CheckHata *h = &g_check_hatalar[g_check_hata_sayi++];
        snprintf(h->kod, sizeof(h->kod), "%s", kod ? kod : "?");
        h->satir = satir; h->sutun = sutun;
    }
}
static int mode_checkdump(const char *kaynak, const char *dosya_adi) {
    Arena *a = arena_olustur(0);
    if (!a) { fprintf(stderr, "Arena olusturulamadi\n"); return 1; }
    g_check_hata_sayi = 0;
    hata_callback_ayarla(check_topla_cb, NULL);
    Lexer l;
    lexer_baslat(&l, kaynak, dosya_adi);
    Parser p;
    parser_baslat(&p, &l, a, dosya_adi, kaynak);
    Dugum *prog = parser_calistir(&p);
    if (p.hata_sayisi == 0 && prog) {
        modulleri_yukle(a, prog, dosya_adi, kaynak);
        Scope *g = scope_olustur(a, SCOPE_GLOBAL, NULL);
        TipKontrol tk;
        tip_kontrol_baslat(&tk, a, g, dosya_adi, kaynak);
        /* [D-919] U045 BILEREK KAPALI: --checkdump self --check ile birebir
         * karsilastirilir ve self ice aktarilan islevin `esles` baglamasinin yapi
         * tipini bilmedigi icin uyarinin yalniz bir kismini uretebilir (olculdu:
         * 249 dosyanin 169'unda eksik). Uyari insan icin --check stderr'indedir. */
        tip_kontrol_program(&tk, prog);
        WcetKontrol wk;
        wcet_kontrol_baslat(&wk, a, g, dosya_adi, kaynak);
        wcet_kontrol_program(&wk, prog);
    }
    hata_callback_ayarla(NULL, NULL);
    if (g_check_hata_sayi == 0) {
        fputs("OK\n", stdout);
    } else {
        for (int i = 0; i < g_check_hata_sayi; i++) {
            fprintf(stdout, "%s\t%d\t%d\n", g_check_hatalar[i].kod,
                    g_check_hatalar[i].satir, g_check_hatalar[i].sutun);
        }
    }
    arena_serbest(a);
    return 0;
}

/* C2: IR-verifier kapisi varsayilan ACIK; --no-verify ile kapatilir
 * (benchmark kacis yolu). */
static int g_llvm_dogrula = 1;

/* D-337: `--llvm` artik TIP KONTROLUNU BAGLAR. Onceki hal olculdu ve
 * SESSIZ-YANLIS-CEVAP ureticiydi: `--check` REDDETTIGI program `--llvm` ile
 * derlenip CALISAN ikili verebiliyordu (`f(40, 99)` fazla argumanla exit 42).
 * Derleme yolu `kemgu --llvm | clang` oldugu icin bu, tip sisteminin pratikte
 * BAGLAYICI OLMAMASI demekti.
 *
 * KACIS KAPISI `--tip-atla`: bilinen borclu yapilar icin (ol. kem_os birlesik
 * kaynagi 60 tip hatasi veriyor; kasitli codegen korpuslari E002/E004/T001).
 * Kacis ACIK olmali — sessiz gecis degil, bayrakla BEYAN. */
static int g_tip_atla = 0;

/* [D-820] D7e1 ayrı birim: `--birim-modul X` bu dosyayı X dosya-modülü olarak
 * derler (gövdeleri `@X.ad`); içe aktarılan modüller yalnız `declare`. */
static const char *g_birim_modul = NULL;

/* Yükleyicinin başa eklediği dosya-modüllerini bırak, geri kalan üst düzey
 * öğeleri sentetik `X` dosya-modülüne sar (yükleyicinin modül sarmalının
 * aynısı; ad çözümü, T041 ve mangle aynı yoldan geçer). */
static void birim_modulu_sar(Arena *a, Dugum *prog, const char *ad) {
    int n = prog->veri.program.sayi, bas = 0;
    while (bas < n && prog->veri.program.uyeler[bas] &&
           prog->veri.program.uyeler[bas]->tip == DUGUM_MODUL &&
           prog->veri.program.uyeler[bas]->veri.modul.dosya_modulu) bas++;
    Dugum *md = dugum_olustur(a, DUGUM_MODUL, 1, 1);
    Dugum **yeni = (Dugum **)arena_ayir(a, sizeof(Dugum *) * (size_t)(bas + 1));
    if (!md || !yeni) return;
    md->veri.modul.ad = ad;
    md->veri.modul.ad_uzunluk = (int)strlen(ad);
    md->veri.modul.uyeler = prog->veri.program.uyeler + bas;
    md->veri.modul.sayi = n - bas;
    md->veri.modul.dosya_modulu = 1;
    md->veri.modul.birim_kendi = 1;
    for (int i = 0; i < bas; i++) yeni[i] = prog->veri.program.uyeler[i];
    yeni[bas] = md;
    prog->veri.program.uyeler = yeni;
    prog->veri.program.sayi = bas + 1;
}

/* Tek-gecis ad cozumu: resolver gecisinde hatalar susturulur (yalniz
 * --tip-atla modunda; aksi halde hatalar KULLANICIYA gosterilir). */
static void sessiz_hata_cb(int satir, int sutun, const char *kod,
                           const char *mesaj, const char *ipucu, void *ctx) {
    (void)satir; (void)sutun; (void)kod;
    (void)mesaj; (void)ipucu; (void)ctx;
}

static int mode_llvm(const char *kaynak, const char *dosya_adi) {
    Arena *a = arena_olustur(0);
    if (!a) {
        fprintf(stderr, "Arena olusturulamadi\n");
        return 1;
    }
    Lexer l;
    lexer_baslat(&l, kaynak, dosya_adi);
    Parser p;
    parser_baslat(&p, &l, a, dosya_adi, kaynak);
    Dugum *prog = parser_calistir(&p);
    if (p.hata_sayisi > 0) {
        fprintf(stderr, "Parser hatalari: %d (LLVM IR uretilmedi)\n",
                p.hata_sayisi);
        arena_serbest(a);
        return 1;
    }

    /* A: cok-dosya modul yukleme — codegen'den ONCE; sentetik moduller
     * program AST'sine eklenir, resolver binding'leri capraz-dosya
     * cozer, codegen @modul.ad olarak emit eder. Yukleme hatasi
     * (dosya yok / parse hatasi) IR uretimini durdurur — eksik modul
     * zaten link edilemezdi. */
    if (prog) {
        int yukleme_hata = modulleri_yukle(a, prog, dosya_adi, kaynak);
        if (yukleme_hata > 0) {
            fprintf(stderr,
                    "kullan yukleme hatalari: %d (LLVM IR uretilmedi)\n",
                    yukleme_hata);
            arena_serbest(a);
            return 1;
        }
        if (g_birim_modul) birim_modulu_sar(a, prog, g_birim_modul);   /* [D-820] */
    }

    /* Tek-gecis ad cozumu: resolver (tip_kontrol) binding'leri AST'ye
     * yazar, codegen string'le yeniden cozmek yerine bunlari tuketir
     * (bkz. ast.h CozumKategorisi). Scope/Sembol'ler ayni arena'da —
     * binding pointer'lari llvm_ir_uret boyunca gecerli. */
    if (prog) {
        Scope *g = scope_olustur(a, SCOPE_GLOBAL, NULL);
        if (g) {
            TipKontrol tk;
            tip_kontrol_baslat(&tk, a, g, dosya_adi, kaynak);
            /* D-337: --tip-atla YOKSA hatalar KULLANICIYA yazilir ve emit
             * ENGELLENIR. Tip hatali programdan ikili uretmek, tip sistemini
             * pratikte baglayici olmaktan cikariyordu. */
            if (g_tip_atla) hata_callback_ayarla(sessiz_hata_cb, NULL);
            tip_kontrol_program(&tk, prog);
            if (g_tip_atla) hata_callback_ayarla(NULL, NULL);
            if (!g_tip_atla && tk.hata_sayisi > 0) {
                fprintf(stderr,
                    "\nHATA: %s — tip kontrol %d hata (LLVM IR URETILMEDI).\n"
                    "  Bilerek tip hatali kod derliyorsaniz: --tip-atla\n",
                    dosya_adi, tk.hata_sayisi);
                arena_serbest(a);
                return 1;
            }
        }
    }

    /* --no-verify: kapi kapali, dogrudan emit.
     * C5 AS001: olumcul codegen hatasi varsa hata koduyla bit. */
    if (!g_llvm_dogrula) {
        int n = llvm_ir_uret(prog, stdout);
        arena_serbest(a);
        return n > 0 ? 1 : 0;
    }

    /* C2 kapisi: IR'i once tampona uret, opt pass'lerinden ONCE dogrula,
     * sonra stdout'a yaz. Text backend oldugu icin LLVMVerifyModule yerine
     * llvm_ir_dogrula (terminator-tamlik tarayici) kullanilir.
     * tmpfile acilamazsa guvenli taraf: dogrulamayi atla, yine de emit et. */
    FILE *tf = tmpfile();
    if (!tf) {
        int n = llvm_ir_uret(prog, stdout);
        arena_serbest(a);
        return n > 0 ? 1 : 0;
    }
    int codegen_hata = llvm_ir_uret(prog, tf);
    if (codegen_hata > 0) {
        /* C5 AS001: hata mesaji stderr'e zaten yazildi; IR yayinlanmaz. */
        fclose(tf);
        arena_serbest(a);
        return 1;
    }

    long boyut = ftell(tf);
    if (boyut < 0) {
        rewind(tf);
        char tampon[4096];
        size_t r;
        while ((r = fread(tampon, 1, sizeof(tampon), tf)) > 0) {
            fwrite(tampon, 1, r, stdout);
        }
        fclose(tf);
        arena_serbest(a);
        return 0;  /* ftell desteklenmiyor — dogrulamasiz akit */
    }
    rewind(tf);
    char *ir = (char *)malloc((size_t)boyut + 1);
    if (!ir) {
        fclose(tf);
        int n = llvm_ir_uret(prog, stdout);  /* bellek yok — fallback */
        arena_serbest(a);
        return n > 0 ? 1 : 0;
    }
    size_t okunan = fread(ir, 1, (size_t)boyut, tf);
    ir[okunan] = '\0';
    fclose(tf);

    char hata[256];
    if (llvm_ir_dogrula(ir, hata, sizeof(hata)) != 0) {
        fprintf(stderr, "kemgu: internal-codegen-error: %s\n", hata);
        free(ir);
        arena_serbest(a);
        return 1;
    }
    fwrite(ir, 1, okunan, stdout);
    free(ir);
    arena_serbest(a);
    return 0;
}

static void kullanim_yazdir(const char *prog_adi) {
    fprintf(stderr,
        "Kullanim: %s [--token | --parse | --check | --llvm | --lsp] [dosya]\n"
        "  --token   Lexer akisini yazdir\n"
        "  --parse   Parser calistir + AST yazdir\n"
        "  --check   Parser + tip kontrol (varsayilan)\n"
        "  --llvm    LLVM IR text yazdir (clang -x ir - ile derlenebilir)\n"
        "  --lsp     Language Server (stdio JSON-RPC)\n"
        "  --arayuz  Modul arayuzu (genel ogelerin imzalari, D7a)\n"
        "  --bagimliliklar  Gecisli modul listesi (yol<TAB>dosya<TAB>kaynak|arayuz, D7e1)\n"
        "  --birim      (--llvm) ice aktarilan moduller yalniz declare (ayri birim, D7e1)\n"
        "  --tahliye-uret (--llvm) tip basina tahliye yuruyuculeri kdl.tasi.* (E4k-A1b)\n"
        "  --tahliye   (--llvm) tahliye mekanizmasi: metin yerlesikleri cagiranin bolgesine + yuruyuculer (E4k-A2a)\n"
        "  --birim-modul Y  (--llvm) bu dosyayi Y modulunun birimi olarak derle (D7e1)\n"
        "  --arayuz-dizini D  ice aktarilan modulun arayuzunu D/<yol>.kemi'den oku (D7e2)\n"
        "  --no-verify  LLVM IR dogrulama kapisini kapat (sadece --llvm)\n"
        "  --mimari M   Hedef mimari: arm64|x86_64|x86_64-none (satirici_asm arch-gate + triple; varsayilan konak)\n"
        "  dosya     Kaynak dosya yolu (yoksa stdin'den okur)\n",
        prog_adi);
}

int main(int argc, char *argv[]) {
    Mod mod = MOD_CHECK;  /* default */
    int arg_idx = 1;

    while (arg_idx < argc && argv[arg_idx][0] == '-') {
        if (strcmp(argv[arg_idx], "--token") == 0) {
            mod = MOD_TOKEN;
            arg_idx++;
        } else if (strcmp(argv[arg_idx], "--parse") == 0) {
            mod = MOD_PARSE;
            arg_idx++;
        } else if (strcmp(argv[arg_idx], "--ast") == 0) {
            mod = MOD_AST;
            arg_idx++;
        } else if (strcmp(argv[arg_idx], "--check") == 0) {
            mod = MOD_CHECK;
            arg_idx++;
        } else if (strcmp(argv[arg_idx], "--checkdump") == 0) {
            mod = MOD_CHECKDUMP;
            arg_idx++;
        } else if (strcmp(argv[arg_idx], "--llvm") == 0) {
            mod = MOD_LLVM;
            arg_idx++;
        } else if (strcmp(argv[arg_idx], "--bagimliliklar") == 0) {
            mod = MOD_BAGIMLILIK;   /* [D-820] */
            arg_idx++;
        } else if (strcmp(argv[arg_idx], "--arayuz") == 0) {
            mod = MOD_ARAYUZ;
            arg_idx++;
        } else if (strcmp(argv[arg_idx], "--lsp") == 0) {
            mod = MOD_LSP;
            arg_idx++;
        } else if (strcmp(argv[arg_idx], "--no-verify") == 0) {
            g_llvm_dogrula = 0;  /* C2 kapisini kapat (benchmark kacisi) */
            arg_idx++;
        } else if (strcmp(argv[arg_idx], "--arayuz-dizini") == 0) {
            /* [D-822] D7e2: içe aktarılan modülün arayüzü `D/<yol>.kemi` (varsa). */
            if (arg_idx + 1 >= argc) {
                fprintf(stderr, "--arayuz-dizini: dizin gerekli\n");
                return 2;
            }
            g_arayuz_dizini = argv[arg_idx + 1];
            arg_idx += 2;
        } else if (strcmp(argv[arg_idx], "--tahliye") == 0) {
            /* [D-833] E4k-A2a: tahliye mekanizması — metin yerleşikleri bölgeli + yürüyücüler. */
            llvm_tahliye_bolge_ayarla(1);
            llvm_tahliye_ayarla(1);
            arg_idx++;
        } else if (strcmp(argv[arg_idx], "--tahliye-uret") == 0) {
            /* [D-829] E4k-A1b: tip başına tahliye yürüyücüleri (kdl.tasi.*). */
            llvm_tahliye_ayarla(1);
            arg_idx++;
        } else if (strcmp(argv[arg_idx], "--birim") == 0) {
            /* [D-820] D7e1: içe aktarılan modüller yalnız `declare`. */
            llvm_birim_ayarla(1);
            arg_idx++;
        } else if (strcmp(argv[arg_idx], "--birim-modul") == 0) {
            /* [D-820] D7e1: bu dosya `X` modülünün birimi (`--birim` içerir). */
            if (arg_idx + 1 >= argc) {
                fprintf(stderr, "--birim-modul: modul adi gerekli\n");
                return 2;
            }
            g_birim_modul = argv[arg_idx + 1];
            llvm_birim_ayarla(1);
            arg_idx += 2;
        } else if (strcmp(argv[arg_idx], "--tip-atla") == 0) {
            /* D-337: tip hatalarina RAGMEN emit et (bilinen borclu yapilar).
             * ACIK BEYAN — sessiz gecis degil. */
            g_tip_atla = 1;
            arg_idx++;
        } else if (strcmp(argv[arg_idx], "--mimari") == 0) {
            /* D-269 (P1): hedef mimari sec (satirici_asm arch-gate + emit triple).
             * Varsayilan x86_64; arm64 aarch64 sysreg/bariyer asm'i acar. */
            if (arg_idx + 1 >= argc) {
                fprintf(stderr, "--mimari: mimari argumani gerekli (arm64|x86_64|x86_64-none)\n");
                return 2;
            }
            const char *m = argv[arg_idx + 1];
            if (strcmp(m, "arm64") == 0 || strcmp(m, "aarch64") == 0) {
                llvm_hedef_ayarla("arm64", "aarch64-unknown-none-elf");
            } else if (strcmp(m, "x86_64") == 0) {
                llvm_hedef_ayarla("x86_64", "x86_64-pc-windows-gnu");
            } else if (strcmp(m, "x86_64-none") == 0) {
                /* D1: bare-metal x86, SysV cagri sozlesmesi (start_x86_64.S ile uyumlu).
                 * Mimari ETIKETI "x86_64" kalir → satirici_asm arch-gate aynen eslesir. */
                llvm_hedef_ayarla("x86_64", "x86_64-unknown-none-elf");
            } else {
                fprintf(stderr, "--mimari: bilinmeyen mimari '%s' (arm64|x86_64|x86_64-none)\n", m);
                return 2;
            }
            arg_idx += 2;
        } else if (strcmp(argv[arg_idx], "--help") == 0 ||
                   strcmp(argv[arg_idx], "-h") == 0) {
            kullanim_yazdir(argv[0]);
            return 0;
        } else {
            fprintf(stderr, "Bilinmeyen bayrak: %s\n", argv[arg_idx]);
            kullanim_yazdir(argv[0]);
            return 2;
        }
    }

    /* LSP modu dosya/kaynak okumaz — stdio loop'una gecer */
    if (mod == MOD_LSP) {
#ifdef _WIN32
        /* LSP çerçevesi bayt sayar (Content-Length). Windows'ta metin kipindeki stdio
         * "\r\n" başlığını "\r\r\n"ye çevirir ve istemci başlık sonunu bulamaz
         * (dalga 72 Windows CI: tests/editor/uzanti_test.py). İkili kip zorunlu. */
        _setmode(_fileno(stdin), _O_BINARY);
        _setmode(_fileno(stdout), _O_BINARY);
#endif
        return lsp_server_calistir(stdin, stdout);
    }

    char *kaynak;
    const char *dosya_adi;

    if (arg_idx < argc) {
        dosya_adi = argv[arg_idx];
        kaynak = dosya_oku(dosya_adi);
    } else {
        dosya_adi = "<stdin>";
        kaynak = stdin_oku();
    }

    if (!kaynak) {
        fprintf(stderr, "Kaynak okunamadi\n");
        return 1;
    }

    int rc;
    switch (mod) {
        case MOD_TOKEN: rc = mode_token(kaynak, dosya_adi); break;
        case MOD_PARSE: rc = mode_parse(kaynak, dosya_adi); break;
        case MOD_AST:   rc = mode_ast(kaynak, dosya_adi); break;
        case MOD_CHECK: rc = mode_check(kaynak, dosya_adi); break;
        case MOD_CHECKDUMP: rc = mode_checkdump(kaynak, dosya_adi); break;
        case MOD_LLVM:  rc = mode_llvm(kaynak, dosya_adi); break;
        case MOD_ARAYUZ: rc = mode_arayuz(kaynak, dosya_adi); break;
        case MOD_BAGIMLILIK: rc = mode_bagimlilik(kaynak, dosya_adi); break;
        default:        rc = 2; break;
    }

    free(kaynak);
    return rc;
}
