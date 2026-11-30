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
            case DUGUM_KULLAN: if (u->veri.kullan.genel_mi) yeniden_yaz(o, u); break;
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
