/*
 * KEMGU modül arayüzü yazıcısı — [D-813] D7a
 * ===========================================
 *
 * Biçim (belgeler/KEMGU_Ayrik_Derleme_Tasarimi.md §2 K2): ilk satır
 * `KEMGU-ARAYUZ\t1`, ardından kaynak sırasıyla yalnız `genel` öğeler, her biri
 * tek satır, alanlar sekmeyle ayrılmış:
 *
 *   ISLEV   ad  çıplak(0|1)  gerçekzamanlı(0|1)  param_sayısı  param_tipi...  dönüş_tipi
 *           (çıplak: ρ parametresi YOK → çağrı ABI'si farklı; gerçekzamanlı: RT004 çağıranı ilgilendirir)
 *   SABIT   ad  tip  değer
 *   YAPI    ad  tekkez(0|1)  alan_sayısı
 *   OPAK    yapı          ([D-818] `yapı opak`; YAPI/JENERIK satırından hemen sonra)
 *   ALAN    yapı  ad  genel(0|1)  tip
 *   CESIT   ad  varyant_sayısı
 *   VARYANT çeşit  ad  yük_sayısı  yük_tipi...
 *   JENERIK ISLEV|YAPI|CESIT  ad
 *   YENIDEN modül_yolu  ad    ([D-819] `genel kullan m::{a}`; ad başına, glob `*`)
 *   ITHAL   modül_yolu  kip [ad...]  ([D-822] modülün kendi `kullan`ı; [D-823] kip: `-` düz,
 *                               `*` glob, `{` seçili (adlar izler), `olarak` takma ad (ad izler))
 *           ([D-822] — imzalar oradaki adlara
 *                               başvurabilir; arayüzü TÜKETEN taraf bunu görmeli)
 *
 * Tipler tip DÜĞÜMÜNDEN, KEMGU sözdiziminde basılır (`Dizi<tam32>`); parametre
 * adları, gövdeler, yorumlar ve boşluk çıktıya GİRMEZ → gövdesi değişen modülün
 * arayüzü aynı kalır (K3). Self-host aynası `selfhost/codegen.kem` `arayuz_yaz`
 * ile BAYT BAYT aynı çıktıyı üretmelidir (`calistir_arayuz`).
 *
 * V1 kapsamı DIŞI (bilerek): özellik, uygula/metot, iç içe modül, küresel,
 * jenerik gövdeler (`KAYNAK`, D7c/D7e). `sabit` değeri yalnız literal biçimlerde
 * (tamsayı, eksi tamsayı, kesirli, mantıksal, metin) basılır, aksi `?`.
 */
#include "arayuz.h"

#include <inttypes.h>
#include <stdlib.h>
#include <string.h>

static void ad_yaz(FILE *o, const char *s, int n) {
    if (s && n > 0) fwrite(s, 1, (size_t)n, o);
}

static void yol_yaz(FILE *o, const Dugum *y) {
    if (!y) { fputs("?", o); return; }
    if (y->tip == DUGUM_TANIMLAYICI) {
        ad_yaz(o, y->veri.tanimlayici.metin, y->veri.tanimlayici.uzunluk);
    } else if (y->tip == DUGUM_YOL) {
        yol_yaz(o, y->veri.yol.sol);
        fputs("::", o);
        ad_yaz(o, y->veri.yol.sag_ad, y->veri.yol.sag_ad_uzunluk);
    } else {
        fputs("?", o);
    }
}

static void tip_yaz(FILE *o, const Dugum *t);

static void tek_arg(FILE *o, const char *on, const Dugum *ic) {
    fputs(on, o);
    tip_yaz(o, ic);
    fputs(">", o);
}

static void tip_yaz(FILE *o, const Dugum *t) {
    if (!t) { fputs("?", o); return; }
    switch (t->tip) {
        case DUGUM_TIP_BASIT:
            ad_yaz(o, t->veri.tip_basit.ad, t->veri.tip_basit.ad_uzunluk);
            return;
        case DUGUM_TIP_KULLANICI:
            yol_yaz(o, t->veri.tip_kullanici.yol);
            if (t->veri.tip_kullanici.tip_arg_sayi > 0) {
                fputs("<", o);
                for (int i = 0; i < t->veri.tip_kullanici.tip_arg_sayi; i++) {
                    if (i) fputs(", ", o);
                    tip_yaz(o, t->veri.tip_kullanici.tip_arg[i]);
                }
                fputs(">", o);
            }
            return;
        case DUGUM_TIP_DIZI:     tek_arg(o, "Dizi<", t->veri.tip_dizi.eleman_tip); return;
        case DUGUM_TIP_SECIMLIK: tek_arg(o, "se\xc3\xa7imlik<", t->veri.tip_secimlik.ic_tip); return;
        case DUGUM_TIP_SONUC:
            fputs("sonu\xc3\xa7<", o);
            tip_yaz(o, t->veri.tip_sonuc.deger_tip);
            fputs(", ", o);
            tip_yaz(o, t->veri.tip_sonuc.hata_tip);
            fputs(">", o);
            return;
        case DUGUM_TIP_REFERANS:
            fputs(t->veri.tip_referans.degisken_mi ? "&de\xc4\x9fi\xc5\x9fken " : "&", o);
            tip_yaz(o, t->veri.tip_referans.hedef_tip);
            return;
        case DUGUM_TIP_POINTER:
            fputs("*", o);
            tip_yaz(o, t->veri.tip_pointer.hedef_tip);
            return;
        case DUGUM_TIP_ISLEV:
            fputs("i\xc5\x9flev(", o);
            for (int i = 0; i < t->veri.tip_islev.param_sayi; i++) {
                if (i) fputs(", ", o);
                tip_yaz(o, t->veri.tip_islev.parametreler[i]);
            }
            fputs(") -> ", o);   /* `->` zorunlu (P317) */
            tip_yaz(o, t->veri.tip_islev.donus_tip);
            return;
        case DUGUM_TIP_TEKKEZ:    tek_arg(o, "tekkez<", t->veri.tip_tekkez.ic_tip); return;
        case DUGUM_TIP_SABITSURE: tek_arg(o, "sabits\xc3\xbcre<", t->veri.tip_sabitsure.ic_tip); return;
        case DUGUM_TIP_YETKI:     tek_arg(o, "yetki<", t->veri.tip_yetki.kaynak_tipi); return;
        case DUGUM_TIP_GOREV:     tek_arg(o, "g\xc3\xb6rev<", t->veri.tip_gorev.ic_tip); return;
        case DUGUM_TIP_KANAL:     tek_arg(o, "kanal<", t->veri.tip_kanal.ic_tip); return;
        case DUGUM_TIP_VEKTOR:
            fputs("vekt\xc3\xb6r<", o);
            tip_yaz(o, t->veri.tip_vektor.eleman_tip);
            fprintf(o, ", %d>", t->veri.tip_vektor.lane_sayi);
            return;
        default:
            fputs("?", o);
            return;
    }
}

/* Metin literali: tırnaklı, sekme/satır sonu/ters bölü/tırnak kaçışlı — satır/sekme
 * biçimi bozulmasın. KEMGU dizgisinde kaçış YOK (D-400), yani içerik ham baytlardır. */
static void metin_yaz(FILE *o, const char *s, int n) {
    fputc('"', o);
    for (int i = 0; i < n; i++) {
        unsigned char c = (unsigned char)s[i];
        if (c == '\\' || c == '"') { fputc('\\', o); fputc(c, o); }
        else if (c == '\t') fputs("\\t", o);
        else if (c == '\n') fputs("\\n", o);
        else if (c == '\r') fputs("\\r", o);
        else fputc(c, o);
    }
    fputc('"', o);
}

static void deger_yaz(FILE *o, const Dugum *d) {
    if (!d) { fputs("?", o); return; }
    switch (d->tip) {
        case DUGUM_TAM:
            if (d->veri.tam.tasti) { fputs("?", o); return; }
            fprintf(o, "%" PRId64, d->veri.tam.deger);
            return;
        case DUGUM_TEKLI:
            if (d->veri.tekli.op == OP_NEG && d->veri.tekli.operand &&
                d->veri.tekli.operand->tip == DUGUM_TAM && !d->veri.tekli.operand->veri.tam.tasti) {
                fprintf(o, "-%" PRId64, d->veri.tekli.operand->veri.tam.deger);
                return;
            }
            fputs("?", o);
            return;
        case DUGUM_KESIRLI: {
            char t[64];
            kesirli_kisa_bicimle(d->veri.kesirli.deger, t, sizeof t);
            fputs(t, o);
            return;
        }
        case DUGUM_MANTIKSAL:
            fputs(d->veri.mantiksal.deger ? "do\xc4\x9fru" : "yanl\xc4\xb1\xc5\x9f", o);
            return;
        case DUGUM_METIN:
            metin_yaz(o, d->veri.metin_lit.metin, d->veri.metin_lit.uzunluk);
            return;
        default:
            fputs("?", o);
            return;
    }
}

static void islev_yaz(FILE *o, const Dugum *f) {
    if (f->veri.islev.tip_param_sayi > 0) {
        fputs("JENERIK\tISLEV\t", o);
        ad_yaz(o, f->veri.islev.ad, f->veri.islev.ad_uzunluk);
        fputc('\n', o);
        return;
    }
    fputs("ISLEV\t", o);
    ad_yaz(o, f->veri.islev.ad, f->veri.islev.ad_uzunluk);
    fprintf(o, "\t%d\t%d\t%d", f->veri.islev.ciplak_mi ? 1 : 0,
            f->veri.islev.gercekzamanli_mi ? 1 : 0, f->veri.islev.param_sayi);
    for (int i = 0; i < f->veri.islev.param_sayi; i++) {
        const Dugum *pr = f->veri.islev.parametreler[i];
        fputc('\t', o);
        tip_yaz(o, pr ? pr->veri.parametre.tip : NULL);
    }
    fputc('\t', o);
    if (f->veri.islev.donus_tipi) tip_yaz(o, f->veri.islev.donus_tipi);
    else fputs("bo\xc5\x9f", o);
    fputc('\n', o);
}

/* [D-818] D7c: opaklik imzanin parcasidir (icerideki alan erisimini
 * degistirir) → ayri kayit. Yalniz opak yapida basilir: saydam yapilarin
 * arayuzu D-813'tekiyle BAYT BAYT ayni kalir. */
static void opak_yaz(FILE *o, const Dugum *y) {
    if (!y->veri.yapi.opak_mi) return;
    fputs("OPAK\t", o);
    ad_yaz(o, y->veri.yapi.ad, y->veri.yapi.ad_uzunluk);
    fputc('\n', o);
}

static void yapi_yaz(FILE *o, const Dugum *y) {
    if (y->veri.yapi.tip_param_sayi > 0) {
        fputs("JENERIK\tYAPI\t", o);
        ad_yaz(o, y->veri.yapi.ad, y->veri.yapi.ad_uzunluk);
        fputc('\n', o);
        opak_yaz(o, y);
        return;
    }
    fputs("YAPI\t", o);
    ad_yaz(o, y->veri.yapi.ad, y->veri.yapi.ad_uzunluk);
    fprintf(o, "\t%d\t%d\n", y->veri.yapi.lineer_mi ? 1 : 0, y->veri.yapi.alan_sayi);
    opak_yaz(o, y);
    for (int i = 0; i < y->veri.yapi.alan_sayi; i++) {
        const Dugum *a = y->veri.yapi.alanlar[i];
        if (!a) continue;
        fputs("ALAN\t", o);
        ad_yaz(o, y->veri.yapi.ad, y->veri.yapi.ad_uzunluk);
        fputc('\t', o);
        ad_yaz(o, a->veri.alan.ad, a->veri.alan.ad_uzunluk);
        fprintf(o, "\t%d\t", a->veri.alan.genel_mi ? 1 : 0);
        tip_yaz(o, a->veri.alan.tip);
        fputc('\n', o);
    }
}

/* [D-819] D7d: yeniden dışa verilen adlar arayüzün parçasıdır (içe aktaran onları
 * bu modülün üyesi olarak görür). Yol yazıldığı gibi; glob açılmamış `*`. */
static void yeniden_yaz(FILE *o, const Dugum *k) {
    int n = k->veri.kullan.glob_mi ? 1 : k->veri.kullan.secili_sayi;
    for (int i = 0; i < n; i++) {
        fputs("YENIDEN\t", o);
        ad_yaz(o, k->veri.kullan.yol, k->veri.kullan.yol_uzunluk);
        fputc('\t', o);
        if (k->veri.kullan.glob_mi) fputc('*', o);
        else ad_yaz(o, k->veri.kullan.secili_adlar[i], k->veri.kullan.secili_uzunluklar[i]);
        fputc('\n', o);
    }
}

static void cesit_yaz(FILE *o, const Dugum *c) {
    if (c->veri.cesit.tip_param_sayi > 0) {
        fputs("JENERIK\tCESIT\t", o);
        ad_yaz(o, c->veri.cesit.ad, c->veri.cesit.ad_uzunluk);
        fputc('\n', o);
        return;
    }
    fputs("CESIT\t", o);
    ad_yaz(o, c->veri.cesit.ad, c->veri.cesit.ad_uzunluk);
    fprintf(o, "\t%d\n", c->veri.cesit.varyant_sayi);
    for (int i = 0; i < c->veri.cesit.varyant_sayi; i++) {
        int n = c->veri.cesit.varyant_payload_sayilari ? c->veri.cesit.varyant_payload_sayilari[i] : 0;
        fputs("VARYANT\t", o);
        ad_yaz(o, c->veri.cesit.ad, c->veri.cesit.ad_uzunluk);
        fputc('\t', o);
        ad_yaz(o, c->veri.cesit.varyantlar[i], c->veri.cesit.varyant_uzunluklar[i]);
        fprintf(o, "\t%d", n);
        for (int k = 0; k < n; k++) {
            fputc('\t', o);
            tip_yaz(o, c->veri.cesit.varyant_payload_tipleri[i][k]);
        }
        fputc('\n', o);
    }
}

void arayuz_yaz(FILE *o, const Dugum *prog) {
    fputs("KEMGU-ARAYUZ\t1\n", o);
    if (!prog || prog->tip != DUGUM_PROGRAM) return;
    for (int i = 0; i < prog->veri.program.sayi; i++) {
        const Dugum *u = prog->veri.program.uyeler[i];
        if (!u) continue;
        switch (u->tip) {
            case DUGUM_ISLEV: if (u->veri.islev.genel_mi) islev_yaz(o, u); break;
            case DUGUM_YAPI:  if (u->veri.yapi.genel_mi) yapi_yaz(o, u); break;
            case DUGUM_CESIT: if (u->veri.cesit.genel_mi) cesit_yaz(o, u); break;
            case DUGUM_KULLAN:
                if (u->veri.kullan.genel_mi) yeniden_yaz(o, u);
                else {   /* [D-822] + [D-823] kip ayrıntısı */
                    fputs("ITHAL\t", o);
                    ad_yaz(o, u->veri.kullan.yol, u->veri.kullan.yol_uzunluk);
                    if (u->veri.kullan.glob_mi) fputs("\t*", o);
                    else if (u->veri.kullan.secili_sayi > 0) {
                        fputs("\t{", o);
                        for (int i = 0; i < u->veri.kullan.secili_sayi; i++) {
                            fputc('\t', o);
                            ad_yaz(o, u->veri.kullan.secili_adlar[i], u->veri.kullan.secili_uzunluklar[i]);
                        }
                    } else if (u->veri.kullan.alias_ad) {
                        fputs("\tolarak\t", o);
                        ad_yaz(o, u->veri.kullan.alias_ad, u->veri.kullan.alias_ad_uz);
                    } else fputs("\t-", o);
                    fputc('\n', o);
                }
                break;
            case DUGUM_SABIT:
                if (u->veri.sabit.genel_mi) {
                    fputs("SABIT\t", o);
                    ad_yaz(o, u->veri.sabit.ad, u->veri.sabit.ad_uzunluk);
                    fputc('\t', o);
                    tip_yaz(o, u->veri.sabit.tip);
                    fputc('\t', o);
                    deger_yaz(o, u->veri.sabit.deger);
                    fputc('\n', o);
                }
                break;
            default:
                break;   /* V1 kapsamı dışı (dosya başlığına bak) */
        }
    }
}

/* ========================================================================
 * [D-822] D7e2 — arayüz → imza kaynağı
 * ======================================================================== */

typedef struct { char *b; size_t n, k; int hata; } Tampon;

static void t_ekle(Tampon *t, const char *s, size_t n) {
    if (t->hata) return;
    if (t->n + n + 1 > t->k) {
        size_t yk = t->k ? t->k * 2 : 1024;
        while (yk < t->n + n + 1) yk *= 2;
        char *y = (char *)realloc(t->b, yk);
        if (!y) { t->hata = 1; return; }
        t->b = y; t->k = yk;
    }
    memcpy(t->b + t->n, s, n);
    t->n += n;
    t->b[t->n] = 0;
}
static void t_yaz(Tampon *t, const char *s) { t_ekle(t, s, strlen(s)); }

/* [D-989] G65: arayuzdeki metin degeri satir/sekme bicimi icin KACISLIDIR (metin_yaz), KEMGU dizgesinde ise
 * kacis YOKTUR. Alani oldugu gibi kaynaga yazmak her `\` ve `"` onune bir `\` sizdiriyordu (olculdu: 7 baytlik
 * sabit arayuzden 9 bayt okundu). Kacislari coz, ham dizge olarak yaz (tirnak ve satir sonu tasiyabilir). */
static void t_metin_alani(Tampon *t, const char *s) {
    size_t n = strlen(s);
    if (n < 2 || s[0] != '"' || s[n - 1] != '"') { t_yaz(t, s); return; }
    int diyez = 1;   /* icerikte `"` ardindaki en uzun `#` dizisinden bir fazla */
    for (size_t i = 1; i + 1 < n; i++) {
        if (s[i] != '"') continue;
        int k = 0;
        while (s[i + 1 + (size_t)k] == '#') k++;
        if (k + 1 > diyez) diyez = k + 1;
    }
    t_yaz(t, "r");
    for (int i = 0; i < diyez; i++) t_yaz(t, "#");
    t_yaz(t, "\"");
    for (size_t i = 1; i + 1 < n; i++) {
        char c = s[i];
        if (c == '\\' && i + 2 < n) {
            c = s[++i];
            if (c == 't') c = '\t';
            else if (c == 'n') c = '\n';
            else if (c == 'r') c = '\r';
        }
        t_ekle(t, &c, 1);
    }
    t_yaz(t, "\"");
    for (int i = 0; i < diyez; i++) t_yaz(t, "#");
}

#define AYRAYUZ_ALAN_AZAMI 64

/* Satırı sekmeden böl (yerinde); alan sayısı döner. */
static int alanlara_bol(char *satir, char **alan, int azami) {
    int n = 0;
    char *p = satir;
    alan[n++] = p;
    while (*p && n < azami) {
        if (*p == '\t') { *p = 0; alan[n++] = p + 1; }
        p++;
    }
    return n;
}

/* Yapı başlığı ilk ALAN'a (ya da kapanışa) kadar ERTELENİR: OPAK kaydı YAPI satırından
 * sonra gelir ve başlıktaki `opak` belirtecini belirler. */
typedef struct { char ad[256]; int tekkez, opak, acik, baslik; } YapiDurum;

static void yapi_baslik(Tampon *t, YapiDurum *y) {
    if (!y->acik || y->baslik) return;
    t_yaz(t, "genel yap\xc4\xb1 ");
    if (y->tekkez) t_yaz(t, "tekkez ");
    if (y->opak) t_yaz(t, "opak ");
    t_yaz(t, y->ad); t_yaz(t, " {\n");
    y->baslik = 1;
}

char *arayuz_kaynaga(const char *arayuz) {
    if (!arayuz) return NULL;
    size_t uz = strlen(arayuz);
    char *kopya = (char *)malloc(uz + 1);
    if (!kopya) return NULL;
    memcpy(kopya, arayuz, uz + 1);
    Tampon t = {0};
    YapiDurum y = {{0}, 0, 0, 0, 0};
    int cesit_acik = 0, cesit_ilk = 1, satir_no = 0, ok = 1;
    char *imlec = kopya;
    while (ok && *imlec) {
        char *son = strchr(imlec, '\n');
        if (son) *son = 0;
        /* Windows'ta `--arayuz > dosya` metin kipinde CRLF yazar: sondaki '\r' alan
         * değerine yapışırsa (`OPAK\tSayac\r`) ad karşılaştırması tutmaz ve `opak`
         * SESSİZCE düşerdi (gizli alan açılır). */
        {
            size_t sl = strlen(imlec);
            if (sl > 0 && imlec[sl - 1] == '\r') imlec[sl - 1] = 0;
        }
        char *alan[AYRAYUZ_ALAN_AZAMI];
        int n = alanlara_bol(imlec, alan, AYRAYUZ_ALAN_AZAMI);
        const char *tur = alan[0];
        if (satir_no++ == 0) {
            if (!(n >= 2 && strcmp(tur, "KEMGU-ARAYUZ") == 0 && strcmp(alan[1], "1") == 0)) ok = 0;
        } else if (strcmp(tur, "OPAK") == 0 && n == 2 && y.acik && !y.baslik
                   && strcmp(alan[1], y.ad) == 0) {
            y.opak = 1;
        } else if (strcmp(tur, "ALAN") == 0 && n == 5 && y.acik && strcmp(alan[1], y.ad) == 0) {
            yapi_baslik(&t, &y);
            t_yaz(&t, strcmp(alan[3], "1") == 0 ? "    genel " : "    ");
            t_yaz(&t, alan[2]); t_yaz(&t, ": "); t_yaz(&t, alan[4]); t_yaz(&t, ";\n");
        } else if (strcmp(tur, "VARYANT") == 0 && n >= 4 && cesit_acik) {
            int k = atoi(alan[3]);
            if (k < 0 || 4 + k != n) { ok = 0; break; }
            t_yaz(&t, cesit_ilk ? " " : ", ");
            cesit_ilk = 0;
            t_yaz(&t, alan[2]);
            if (k > 0) {
                t_yaz(&t, "(");
                for (int i = 0; i < k; i++) { if (i) t_yaz(&t, ", "); t_yaz(&t, alan[4 + i]); }
                t_yaz(&t, ")");
            }
        } else {
            if (y.acik) { yapi_baslik(&t, &y); t_yaz(&t, "}\n"); y.acik = 0; }
            if (cesit_acik) { t_yaz(&t, " }\n"); cesit_acik = 0; }
            if (strcmp(tur, "ISLEV") == 0 && n >= 6) {
                int pn = atoi(alan[4]);
                if (pn < 0 || 6 + pn != n) { ok = 0; break; }
                int cip = strcmp(alan[2], "1") == 0, rt = strcmp(alan[3], "1") == 0;
                if (cip && rt) { ok = 0; break; }
                t_yaz(&t, "genel ");
                if (rt) t_yaz(&t, "ger\xc3\xa7" "ekzamanl\xc4\xb1 ");
                if (cip) t_yaz(&t, "\xc3\xa7\xc4\xb1plak ");
                t_yaz(&t, "i\xc5\x9f" "lev "); t_yaz(&t, alan[1]); t_yaz(&t, "(");
                for (int i = 0; i < pn; i++) {
                    char ad[32];
                    snprintf(ad, sizeof(ad), "%sa%d: ", i ? ", " : "", i);
                    t_yaz(&t, ad); t_yaz(&t, alan[5 + i]);
                }
                t_yaz(&t, ") -> "); t_yaz(&t, alan[5 + pn]); t_yaz(&t, ";\n");
            } else if (strcmp(tur, "SABIT") == 0 && n == 4) {
                if (strcmp(alan[3], "?") == 0) { ok = 0; break; }
                t_yaz(&t, "genel sabit "); t_yaz(&t, alan[1]); t_yaz(&t, ": ");
                t_yaz(&t, alan[2]); t_yaz(&t, " = "); t_metin_alani(&t, alan[3]); t_yaz(&t, ";\n");
            } else if (strcmp(tur, "YAPI") == 0 && n == 4 && strlen(alan[1]) < sizeof(y.ad)) {
                memcpy(y.ad, alan[1], strlen(alan[1]) + 1);
                y.tekkez = strcmp(alan[2], "1") == 0;
                y.opak = 0; y.acik = 1; y.baslik = 0;
            } else if (strcmp(tur, "ITHAL") == 0 && n >= 3) {
                /* [D-823] D7e2b: modülün kendi ithalatı imza kaynağına `kullan` olarak döner
                 * (imzalar oradaki adlara başvurabilir; yükleyici geçişli olarak çözer). */
                t_yaz(&t, "kullan "); t_yaz(&t, alan[1]);
                if (strcmp(alan[2], "*") == 0 && n == 3) t_yaz(&t, "::*");
                else if (strcmp(alan[2], "{") == 0 && n >= 4) {
                    t_yaz(&t, "::{");
                    for (int i = 3; i < n; i++) { if (i > 3) t_yaz(&t, ", "); t_yaz(&t, alan[i]); }
                    t_yaz(&t, "}");
                } else if (strcmp(alan[2], "olarak") == 0 && n == 4) {
                    t_yaz(&t, " olarak "); t_yaz(&t, alan[3]);
                } else if (!(strcmp(alan[2], "-") == 0 && n == 3)) { ok = 0; break; }
                t_yaz(&t, ";\n");
            } else if (strcmp(tur, "YENIDEN") == 0 && n == 3) {
                /* [D-823] `genel kullan yol::{ad};` (ad başına; aynı modülün tekrar `kullan`ı
                 * idempotenttir) ya da glob. */
                t_yaz(&t, "genel kullan "); t_yaz(&t, alan[1]);
                if (strcmp(alan[2], "*") == 0) t_yaz(&t, "::*;\n");
                else { t_yaz(&t, "::{"); t_yaz(&t, alan[2]); t_yaz(&t, "};\n"); }
            } else if (strcmp(tur, "CESIT") == 0 && n == 3) {
                t_yaz(&t, "genel \xc3\xa7" "e\xc5\x9f" "it "); t_yaz(&t, alan[1]); t_yaz(&t, " {");
                cesit_acik = 1; cesit_ilk = 1;
            } else if (!(n == 1 && tur[0] == 0)) {
                ok = 0;   /* JENERIK (K4 gövde, A2 — D7e2c), bilinmeyen kayıt → kaynağa düş */
            }
        }
        if (!son) break;
        imlec = son + 1;
    }
    if (ok && y.acik) { yapi_baslik(&t, &y); t_yaz(&t, "}\n"); }
    if (ok && cesit_acik) t_yaz(&t, " }\n");
    free(kopya);
    if (!ok || t.hata) { free(t.b); return NULL; }
    if (!t.b) t_yaz(&t, "");
    return t.b;
}
