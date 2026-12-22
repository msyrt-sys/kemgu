#include "parser.h"
#include "hata.h"

#include <string.h>
#include <stdio.h>

/* === Linked list yardimcilari (parse-zamani cocuk listeleri) ===
 * parser.h'da declare — ifade.c de kullanir. */

void liste_baslat(Liste *l) {
    l->bas = NULL;
    l->son = NULL;
    l->sayi = 0;
}

void liste_ekle(Liste *l, Arena *a, Dugum *d) {
    DugumLink *link = (DugumLink *)arena_ayir(a, sizeof(DugumLink));
    if (!link) return;
    link->dugum = d;
    link->sonraki = NULL;
    if (l->son) {
        l->son->sonraki = link;
    } else {
        l->bas = link;
    }
    l->son = link;
    l->sayi++;
}

Dugum **liste_array_yap(const Liste *l, Arena *a) {
    if (l->sayi == 0) return NULL;
    Dugum **arr = (Dugum **)arena_ayir(a, sizeof(Dugum *) * (size_t)l->sayi);
    if (!arr) return NULL;
    int i = 0;
    for (DugumLink *link = l->bas; link; link = link->sonraki) {
        arr[i++] = link->dugum;
    }
    return arr;
}

/* === Token akisi === */

void parser_baslat(Parser *p, Lexer *l, Arena *a,
                   const char *dosya_adi, const char *kaynak) {
    p->lexer = l;
    p->simdiki = lexer_sonraki_token(l);
    p->sonraki_var = 0;
    p->arena = a;
    p->hata_sayisi = 0;
    p->dosya_adi = dosya_adi;
    p->kaynak = kaynak;
    p->yapi_olusturma_izni = 1;
    p->son_hata_satir = -1;
    p->son_hata_sutun = -1;
    p->son_hata_kod = NULL;
    p->son_hata_tekrar = 0;
    p->ust_imza = 0;
}

Token parser_simdiki(const Parser *p) {
    return p->simdiki;
}

Token parser_onizle(Parser *p) {
    if (!p->sonraki_var) {
        p->sonraki = lexer_sonraki_token(p->lexer);
        p->sonraki_var = 1;
    }
    return p->sonraki;
}

void parser_ilerle(Parser *p) {
    if (p->sonraki_var) {
        p->simdiki = p->sonraki;
        p->sonraki_var = 0;
    } else {
        p->simdiki = lexer_sonraki_token(p->lexer);
    }
}

int parser_eslesir(const Parser *p, TokenTipi t) {
    return p->simdiki.tip == t;
}

int parser_tuket(Parser *p, TokenTipi t) {
    if (p->simdiki.tip == t) {
        parser_ilerle(p);
        return 1;
    }
    return 0;
}

Token parser_bekle(Parser *p, TokenTipi t, const char *kod, const char *mesaj) {
    Token tok = p->simdiki;
    if (p->simdiki.tip == t) {
        parser_ilerle(p);
        return tok;
    }
    parser_hata(p, tok, kod, mesaj, NULL);
    return tok;
}

void parser_hata(Parser *p, Token tok,
                 const char *kod, const char *mesaj, const char *ipucu) {
    if (p->hata_sayisi >= PARSER_MAX_HATA) return;

    /* Ayni-pozisyon-ayni-kod tekrar tespiti: random token streams
     * panik_sync sync-keyword'e takilip ilerlemediginde, ust loop ayni
     * pozisyonda ayni hatayi sonsuz tekrar etmek istiyor. Esik asilinca
     * hata_sayisi'ni MAX'a cekip tum loop'lari kis. */
    int ayni_pozisyon = (tok.satir == p->son_hata_satir &&
                         tok.sutun == p->son_hata_sutun &&
                         p->son_hata_kod != NULL &&
                         kod != NULL &&
                         strcmp(kod, p->son_hata_kod) == 0);
    if (ayni_pozisyon) {
        p->son_hata_tekrar++;
        if (p->son_hata_tekrar > PARSER_MAX_AYNI_HATA) {
            p->hata_sayisi = PARSER_MAX_HATA;
            return;
        }
    } else {
        p->son_hata_satir = tok.satir;
        p->son_hata_sutun = tok.sutun;
        p->son_hata_kod = kod;
        p->son_hata_tekrar = 1;
    }

    p->hata_sayisi++;
    hata_raporla(p->dosya_adi, p->kaynak,
                 tok.satir, tok.sutun, kod, mesaj, ipucu);
}

/* Sync token mu? Panik mod bunlardan birinde durur. */
static int sync_token_mu(TokenTipi t) {
    switch (t) {
        case TOK_NOKTALI_VIRGUL:
        case TOK_SAG_SUSLU:
        case TOK_ISLEV:
        case TOK_GERCEKZAMANLI:   /* Realtime Spec V1 — ust duzey islev modifier */
        case TOK_CIPLAK:          /* D-254 — ust duzey islev modifier */
        case TOK_YAPI:
        case TOK_OZELLIK:
        case TOK_MODUL:
        case TOK_KULLAN:
        case TOK_DISA:
        case TOK_SABIT:
        case TOK_UYGULA:
        case TOK_DOSYA_SONU:
            return 1;
        default:
            return 0;
    }
}

void parser_buyuk_ayir(Parser *p) {
    /* p->simdiki TOK_SAGA_KAYDIR ('>>') ise, onu '>' (TOK_BUYUK) yap
     * ve sonraki olarak da '>' yerlestir. Generic kapanis icin gerekli. */
    if (p->simdiki.tip != TOK_SAGA_KAYDIR) return;

    Token sonraki_buyuk = p->simdiki;
    sonraki_buyuk.baslangic += 1;
    sonraki_buyuk.uzunluk = 1;
    sonraki_buyuk.sutun += 1;
    sonraki_buyuk.tip = TOK_BUYUK;

    p->simdiki.uzunluk = 1;
    p->simdiki.tip = TOK_BUYUK;

    /* Sonraki'yi (eger varsa) korumak icin fallback. Su an siradakini
     * uretiyoruz: var olan sonraki'yi siliyoruz cunku farkli olabilir. */
    p->sonraki = sonraki_buyuk;
    p->sonraki_var = 1;
}

void parser_panik_sync(Parser *p) {
    /* Sync token'a kadar yut */
    while (!sync_token_mu(p->simdiki.tip)) {
        parser_ilerle(p);
    }
    /* ; ve } tuket — bunlar deyim/blok sonu */
    if (p->simdiki.tip == TOK_NOKTALI_VIRGUL ||
        p->simdiki.tip == TOK_SAG_SUSLU) {
        parser_ilerle(p);
    }
    /* Keyword'ler tuketilmez — onlar yeni tanim baslangici */
}

/* === Forward declarations === */

static Dugum *parse_deyim(Parser *p);
static Dugum *parse_ust_oge(Parser *p);
static Dugum *parse_islev_tanimi(Parser *p);
static Dugum *parse_yapi_tanimi(Parser *p);
static Dugum *parse_ozellik_tanimi(Parser *p);
static Dugum *parse_uygula_tanimi(Parser *p);
static char **parse_tip_param_listesi_genis(Parser *p, int *out_sayi,
                                            Dugum ****out_boundlar,
                                            int **out_bound_sayilari);
static Dugum *parse_kullan(Parser *p);
static Dugum *parse_disa(Parser *p);
static Dugum *parse_modul_tanimi(Parser *p);
static Dugum *parse_sabit_tanimi(Parser *p);
static Dugum *parse_degisken_deyimi(Parser *p);
static Dugum *parse_ver_deyimi(Parser *p);
static Dugum *parse_ifade_veya_atama_deyimi(Parser *p);
static Dugum *parse_eger_deyimi(Parser *p);
static Dugum *parse_iken_deyimi(Parser *p);
static Dugum *parse_icin_deyimi(Parser *p);
static Dugum *parse_esles_deyimi(Parser *p);
static Dugum *parse_guvensiz_blogu(Parser *p);
static Dugum *parse_satirici_asm(Parser *p);
static Dugum *parse_desen(Parser *p);
static Dugum *parse_esles_kolu(Parser *p);

/* === Parametre (public — ifade.c lambda icin kullanir) === */

Dugum *parse_parametre(Parser *p) {
    Token ad_tok = parser_simdiki(p);

    /* "kendin" — uygula gövdesi method'unun ilk parametresi olabilir.
     * Sözdizim: kendin / &kendin / &değişken kendin
     * Tip kontrol uygula hedef tipini ekler. */
    int referans_mi = 0;
    int degisken_mi = 0;
    if (ad_tok.tip == TOK_VE_BIT) {
        /* "&" ile baslayabilir: &kendin / &değişken kendin */
        /* [D-869] bu dal ölüydü (önizleme yüklü değildi → P012). [D-883] G6b: önizleme açıldı;
         * alıcı artık ADRESLE geçer (llvm.c kendin_tip_ata + çağrı yerinde alıcının adresi). */
        Token t2 = parser_onizle(p);
        /* Lookahead — yetersizse normal parametre yoluna duser */
        if (t2.tip == TOK_KENDIN ||
            (t2.tip == TOK_DEGISKEN /* &değişken */)) {
            parser_ilerle(p);  /* '&' tuket */
            referans_mi = 1;
            if (parser_eslesir(p, TOK_DEGISKEN)) {
                parser_ilerle(p);
                degisken_mi = 1;
            }
            Token k_tok = parser_simdiki(p);
            if (k_tok.tip == TOK_KENDIN) {
                parser_ilerle(p);
                Dugum *d = dugum_olustur(p->arena, DUGUM_PARAMETRE,
                                          k_tok.satir, k_tok.sutun);
                if (!d) return NULL;
                d->veri.parametre.ad = "kendin";
                d->veri.parametre.ad_uzunluk = 6;
                d->veri.parametre.tip = NULL;
                d->veri.parametre.kendin_mi = 1;
                d->veri.parametre.referans_mi = referans_mi;
                d->veri.parametre.degisken_mi = degisken_mi;
                return d;
            }
            parser_hata(p, k_tok, "P012",
                "& sonrasi 'kendin' veya 'değişken kendin' bekleniyor", NULL);
            return dugum_hata(p->arena, k_tok.satir, k_tok.sutun);
        }
    }
    if (ad_tok.tip == TOK_KENDIN) {
        parser_ilerle(p);
        Dugum *d = dugum_olustur(p->arena, DUGUM_PARAMETRE,
                                  ad_tok.satir, ad_tok.sutun);
        if (!d) return NULL;
        d->veri.parametre.ad = "kendin";
        d->veri.parametre.ad_uzunluk = 6;
        d->veri.parametre.tip = NULL;
        d->veri.parametre.kendin_mi = 1;
        return d;
    }

    if (ad_tok.tip != TOK_TANIMLAYICI) {
        parser_hata(p, ad_tok, "P012", "parametre adi bekleniyor", NULL);
        return dugum_hata(p->arena, ad_tok.satir, ad_tok.sutun);
    }
    parser_ilerle(p);
    parser_bekle(p, TOK_IKI_NOKTA, "P013",
                 "parametre tipi icin ':' bekleniyor");
    Dugum *tip = parse_tip(p);

    Dugum *d = dugum_olustur(p->arena, DUGUM_PARAMETRE,
                             ad_tok.satir, ad_tok.sutun);
    if (!d) return NULL;
    d->veri.parametre.ad =
        ast_string_kopyala(p->arena, ad_tok.baslangic, ad_tok.uzunluk);
    d->veri.parametre.ad_uzunluk = ad_tok.uzunluk;
    d->veri.parametre.tip = tip;
    return d;
}

/* === Islev tanimi ===
 * islev_tanimi = "islev" tanimlayici "(" [parametreler] ")" ["->" tip] blok
 *
 * Eger imza_yeterli=1: gövde opsiyonel (";" ile imza, "{" ile tanim).
 * Özellik gövdesi ve uygula imzalari icin kullanilir. */

static Dugum *parse_islev_genel(Parser *p, int imza_yeterli) {
    /* Realtime Spec V1: opsiyonel 'gerçekzamanlı' modifier önek olarak gelir.
     * D-254: opsiyonel 'çıplak' modifier — region-prologue YOK. İki modifier
     * herhangi sırayla gelebilir (çıplak gerçekzamanlı / gerçekzamanlı çıplak).
     * RT006 / P039: aynı modifier iki kez yazılırsa hata. */
    int gercekzamanli_mi = 0;
    int ciplak_mi = 0;
    for (;;) {
        if (parser_eslesir(p, TOK_GERCEKZAMANLI)) {
            if (gercekzamanli_mi) {
                Token tdup = parser_simdiki(p);
                parser_hata(p, tdup, "RT006",
                    "'ger\xc3\xa7" "ekzamanl\xc4\xb1' modifier iki kez yaz\xc4\xb1lm\xc4\xb1\xc5\x9f",
                    NULL);
            }
            gercekzamanli_mi = 1;
            parser_ilerle(p);
        } else if (parser_eslesir(p, TOK_CIPLAK)) {
            if (ciplak_mi) {
                Token tdup = parser_simdiki(p);
                parser_hata(p, tdup, "P039",
                    "'\xc3\xa7\xc4\xb1plak' modifier iki kez yaz\xc4\xb1lm\xc4\xb1\xc5\x9f",
                    NULL);
            }
            ciplak_mi = 1;
            parser_ilerle(p);
        } else {
            break;
        }
    }

    Token islev_tok = parser_simdiki(p);
    if (islev_tok.tip != TOK_ISLEV) {
        parser_hata(p, islev_tok, "P018",
            "de\xc4\x9fi\xc5\x9ftirici (\xc3\xa7\xc4\xb1plak/ger\xc3\xa7" "ekzamanl\xc4\xb1) sonras\xc4\xb1 'i\xc5\x9flev' bekleniyor",
            NULL);
        return dugum_hata(p->arena, islev_tok.satir, islev_tok.sutun);
    }
    parser_ilerle(p);  /* 'islev' */

    Token ad_tok = parser_bekle(p, TOK_TANIMLAYICI, "P014",
                                "islev adi bekleniyor");

    /* Generic tip parametreleri: islev<T, U: Bound>(...) opsiyonel */
    int tip_param_sayi = 0;
    Dugum ***tip_param_boundlari = NULL;
    int *tip_param_bound_sayilari = NULL;
    char **tip_paramlar = parse_tip_param_listesi_genis(p, &tip_param_sayi,
        &tip_param_boundlari, &tip_param_bound_sayilari);

    parser_bekle(p, TOK_SOL_PAREN, "P015", "'(' bekleniyor");

    Liste params;
    liste_baslat(&params);

    if (!parser_eslesir(p, TOK_SAG_PAREN)) {
        do {
            Dugum *param = parse_parametre(p);
            liste_ekle(&params, p->arena, param);
        } while (parser_tuket(p, TOK_VIRGUL));
    }
    parser_bekle(p, TOK_SAG_PAREN, "P016", "')' bekleniyor");

    Dugum *donus = NULL;
    if (parser_tuket(p, TOK_OK)) {
        donus = parse_tip(p);
    }

    Dugum *govde = NULL;
    if (parser_eslesir(p, TOK_SOL_SUSLU)) {
        govde = parse_blok(p);
    } else if (imza_yeterli && parser_tuket(p, TOK_NOKTALI_VIRGUL)) {
        /* Imza yeterli — govde NULL kalir */
    } else {
        parser_hata(p, parser_simdiki(p), "P017",
                    "islev govdesi icin '{' bekleniyor", NULL);
    }

    Dugum *d = dugum_olustur(p->arena, DUGUM_ISLEV,
                             islev_tok.satir, islev_tok.sutun);
    if (!d) return NULL;
    d->veri.islev.ad =
        ast_string_kopyala(p->arena, ad_tok.baslangic, ad_tok.uzunluk);
    d->veri.islev.ad_uzunluk = ad_tok.uzunluk;
    d->veri.islev.tip_paramlar = tip_paramlar;
    d->veri.islev.tip_param_sayi = tip_param_sayi;
    d->veri.islev.tip_param_boundlari = tip_param_boundlari;
    d->veri.islev.tip_param_bound_sayilari = tip_param_bound_sayilari;
    d->veri.islev.parametreler = liste_array_yap(&params, p->arena);
    d->veri.islev.param_sayi = params.sayi;
    d->veri.islev.donus_tipi = donus;
    d->veri.islev.govde = govde;
    d->veri.islev.gercekzamanli_mi = gercekzamanli_mi;
    d->veri.islev.ciplak_mi = ciplak_mi;   /* D-254 */
    return d;
}

static Dugum *parse_islev_tanimi(Parser *p) {
    return parse_islev_genel(p, p->ust_imza);   /* [D-822] */
}

/* === Generic tip parametre listesi yardimcisi ===
 *   < T1, T2, ... >
 *   < T1: Bound1 + Bound2, T2: Bound3, T3 >    (bound'lar opsiyonel)
 *
 * Eger '<' yoksa NULL doner ve *out_sayi = 0.
 *
 * Bound listeleri *out_boundlar (NULL geçilebilir) ve *out_bound_sayilari
 * (NULL geçilebilir) yoluyla dondurulur. Her ikisi paralel dizilerdir;
 * bound olmayan parametre icin sayisi 0 olur.
 */

static char **parse_tip_param_listesi_genis(Parser *p, int *out_sayi,
                                            Dugum ****out_boundlar,
                                            int **out_bound_sayilari) {
    *out_sayi = 0;
    if (out_boundlar) *out_boundlar = NULL;
    if (out_bound_sayilari) *out_bound_sayilari = NULL;
    if (!parser_tuket(p, TOK_KUCUK)) return NULL;

    typedef struct BLink {
        Dugum *bound;
        struct BLink *son;
    } BLink;
    typedef struct PLink {
        const char *bas;
        int uz;
        BLink *bound_bas;
        BLink *bound_son;
        int bound_sayi;
        struct PLink *son;
    } PLink;
    PLink *bas = NULL;
    PLink *son_link = NULL;

    if (!parser_eslesir(p, TOK_BUYUK)) {
        do {
            if (parser_eslesir(p, TOK_BUYUK)) break;
            Token t = parser_bekle(p, TOK_TANIMLAYICI, "P024",
                                    "tip parametre adi bekleniyor");
            PLink *link = (PLink *)arena_ayir_sifir(p->arena, sizeof(PLink));
            if (!link) continue;
            link->bas = t.baslangic;
            link->uz = t.uzunluk;
            link->bound_sayi = 0;

            /* Opsiyonel bound listesi: ":" bound1 ["+" bound2 ...] */
            if (parser_tuket(p, TOK_IKI_NOKTA)) {
                do {
                    Dugum *bound = parse_tip(p);
                    BLink *bl = (BLink *)arena_ayir(p->arena, sizeof(BLink));
                    if (bl) {
                        bl->bound = bound;
                        bl->son = NULL;
                        if (link->bound_son) link->bound_son->son = bl;
                        else link->bound_bas = bl;
                        link->bound_son = bl;
                        link->bound_sayi++;
                    }
                } while (parser_tuket(p, TOK_ARTI));
            }

            if (son_link) son_link->son = link;
            else bas = link;
            son_link = link;
            (*out_sayi)++;
        } while (parser_tuket(p, TOK_VIRGUL));
    }
    parser_buyuk_ayir(p);
    parser_bekle(p, TOK_BUYUK, "P025",
                 "tip parametre listesinde '>' bekleniyor");

    if (*out_sayi == 0) return NULL;
    char **arr = (char **)arena_ayir(p->arena,
                                      sizeof(char *) * (size_t)(*out_sayi));
    if (!arr) return NULL;

    /* Bound dizilerini kur (caller istediyse) */
    Dugum ***boundlar = NULL;
    int *bound_sayilari = NULL;
    if (out_boundlar) {
        boundlar = (Dugum ***)arena_ayir_sifir(p->arena,
            sizeof(Dugum **) * (size_t)(*out_sayi));
    }
    if (out_bound_sayilari) {
        bound_sayilari = (int *)arena_ayir_sifir(p->arena,
            sizeof(int) * (size_t)(*out_sayi));
    }

    int i = 0;
    for (PLink *l = bas; l; l = l->son, i++) {
        arr[i] = ast_string_kopyala(p->arena, l->bas, l->uz);
        if (bound_sayilari) bound_sayilari[i] = l->bound_sayi;
        if (boundlar && l->bound_sayi > 0) {
            Dugum **bda = (Dugum **)arena_ayir(p->arena,
                sizeof(Dugum *) * (size_t)l->bound_sayi);
            if (bda) {
                int j = 0;
                for (BLink *bl = l->bound_bas; bl; bl = bl->son) {
                    bda[j++] = bl->bound;
                }
                boundlar[i] = bda;
            }
        }
    }

    if (out_boundlar) *out_boundlar = boundlar;
    if (out_bound_sayilari) *out_bound_sayilari = bound_sayilari;
    return arr;
}


/* === Yapi tanimi === */
/* alan_tanimi = ["genel"] tanimlayici ":" tip ";"
 * A: 'genel' alan oneki — capraz-modul alan gorunurlugu (D'de tuketilir). */

static Dugum *parse_alan(Parser *p) {
    int genel_mi = 0;
    if (parser_eslesir(p, TOK_GENEL)) {
        parser_ilerle(p);
        genel_mi = 1;
    }
    Token ad_tok = parser_simdiki(p);
    if (ad_tok.tip != TOK_TANIMLAYICI) {
        parser_hata(p, ad_tok, "P018", "alan adi bekleniyor", NULL);
        parser_panik_sync(p);
        return dugum_hata(p->arena, ad_tok.satir, ad_tok.sutun);
    }
    parser_ilerle(p);
    parser_bekle(p, TOK_IKI_NOKTA, "P019",
                 "alan tipi icin ':' bekleniyor");
    Dugum *tip = parse_tip(p);
    parser_bekle(p, TOK_NOKTALI_VIRGUL, "P020",
                 "alan sonunda ';' bekleniyor");

    Dugum *d = dugum_olustur(p->arena, DUGUM_ALAN,
                             ad_tok.satir, ad_tok.sutun);
    if (!d) return NULL;
    d->veri.alan.ad =
        ast_string_kopyala(p->arena, ad_tok.baslangic, ad_tok.uzunluk);
    d->veri.alan.ad_uzunluk = ad_tok.uzunluk;
    d->veri.alan.tip = tip;
    d->veri.alan.genel_mi = genel_mi;
    return d;
}

/* yapi_tanimi = "yapi" tanimlayici "{" alanlar "}" */

static Dugum *parse_yapi_tanimi(Parser *p) {
    Token yapi_tok = parser_simdiki(p);
    parser_ilerle(p);  /* 'yapi' */

    /* Linear Types V2 (D-313): `yapı tekkez K { ... }` — LINEER yapı.
     * Kendisi lineerdir (tam bir kez tüketilir) ve LR002'den muaftır:
     * yalnız lineer yapı lineer alan taşıyabilir. Sıradan `yapı` aynen
     * kalır (geriye uyumlu; `tekkez` yoksa lineer_mi = 0). */
    int lineer_mi = 0;
    if (parser_eslesir(p, TOK_TEKKEZ)) {
        lineer_mi = 1;
        parser_ilerle(p);
    }
    /* [D-818] D7c: `yapı [tekkez] opak K` — BAGLAMSAL belirtec (anahtar
     * kelime DEGIL): yalniz ardindan yapi adi geliyorsa. `yapı opak { }` ya
     * da `yapı opak<T>` adi `opak` olan yapidir (geriye uyumlu). */
    int opak_mi = 0;
    {
        Token ot = parser_simdiki(p);
        if (ot.tip == TOK_TANIMLAYICI && ot.uzunluk == 4
            && memcmp(ot.baslangic, "opak", 4) == 0
            && parser_onizle(p).tip == TOK_TANIMLAYICI) {
            opak_mi = 1;
            parser_ilerle(p);
        }
    }

    Token ad_tok = parser_bekle(p, TOK_TANIMLAYICI, "P021",
                                "yapi adi bekleniyor");

    /* Generic tip parametreleri: <T1, T2, ...> opsiyonel (bound destekli) */
    int tip_param_sayi = 0;
    Dugum ***tip_param_boundlari = NULL;
    int *tip_param_bound_sayilari = NULL;
    char **tip_paramlar = parse_tip_param_listesi_genis(p, &tip_param_sayi,
        &tip_param_boundlari, &tip_param_bound_sayilari);

    parser_bekle(p, TOK_SOL_SUSLU, "P022", "'{' bekleniyor");

    Liste alanlar;
    liste_baslat(&alanlar);
    while (!parser_eslesir(p, TOK_SAG_SUSLU) &&
           !parser_eslesir(p, TOK_DOSYA_SONU)) {
        Token once = parser_simdiki(p);
        Dugum *alan = parse_alan(p);
        if (alan) liste_ekle(&alanlar, p->arena, alan);
        if (parser_simdiki(p).baslangic == once.baslangic &&
            !parser_eslesir(p, TOK_DOSYA_SONU)) {
            parser_ilerle(p);
        }
        if (p->hata_sayisi >= PARSER_MAX_HATA) break;
    }
    parser_bekle(p, TOK_SAG_SUSLU, "P023", "'}' bekleniyor");

    Dugum *d = dugum_olustur(p->arena, DUGUM_YAPI,
                             yapi_tok.satir, yapi_tok.sutun);
    if (!d) return NULL;
    d->veri.yapi.ad =
        ast_string_kopyala(p->arena, ad_tok.baslangic, ad_tok.uzunluk);
    d->veri.yapi.ad_uzunluk = ad_tok.uzunluk;
    d->veri.yapi.tip_paramlar = tip_paramlar;
    d->veri.yapi.tip_param_sayi = tip_param_sayi;
    d->veri.yapi.tip_param_boundlari = tip_param_boundlari;
    d->veri.yapi.tip_param_bound_sayilari = tip_param_bound_sayilari;
    d->veri.yapi.alanlar = liste_array_yap(&alanlar, p->arena);
    d->veri.yapi.alan_sayi = alanlar.sayi;
    d->veri.yapi.lineer_mi = lineer_mi;   /* D-313 */
    d->veri.yapi.opak_mi = opak_mi;       /* D-818 */
    return d;
}

/* === Cesit (custom sum type — C2.7) ===
 * cesit_tanimi = "çeşit" tanimlayici "{" [varyant ("," varyant)* [","]] "}"
 * v1: yalnız payloadsuz isim varyantları (virgül veya yenisatır ayraçlı).
 * Varyant(tip) (payload) ve generic <T> v1'de net hatayla reddedilir;
 * keyword forward-compatible kalır. */
static Dugum *parse_cesit_tanimi(Parser *p) {
    Token cesit_tok = parser_simdiki(p);
    parser_ilerle(p);  /* 'çeşit' */

    Token ad_tok = parser_bekle(p, TOK_TANIMLAYICI, "P350",
                                "cesit adi bekleniyor");

    /* Generic çeşit (C-only, D-302): tip parametreleri — yapı ile aynı sözdizim
     * (`çeşit Secim<T> { ... }`). Bound'lar v1'de yok sayılır (parse edilip
     * atılır). C codegen T'yi kullanım yerinin beklenen tipinden çözer;
     * self-host generic çeşit desteklemez (generic yapı gibi). */
    int cesit_tip_param_sayi = 0;
    Dugum ***cesit_tp_bound = NULL;
    int *cesit_tp_bound_say = NULL;
    char **cesit_tip_paramlar = NULL;
    if (parser_eslesir(p, TOK_KUCUK)) {
        cesit_tip_paramlar = parse_tip_param_listesi_genis(p,
            &cesit_tip_param_sayi, &cesit_tp_bound, &cesit_tp_bound_say);
    }

    parser_bekle(p, TOK_SOL_SUSLU, "P351", "cesit govdesi icin '{' bekleniyor");

    Liste varyantlar;
    liste_baslat(&varyantlar);
    /* C3 payload: her varyantın payload tip dizisi + sayısı (geçici, sonra
     * arena'ya kopyalanır). Bildirim-sırası bounded (disc i8/i16). */
    #define PARSER_CESIT_MAX_VARYANT 1024
    Dugum **gecici_payload[PARSER_CESIT_MAX_VARYANT];
    int gecici_payload_sayi[PARSER_CESIT_MAX_VARYANT];
    int vsay = 0;
    while (!parser_eslesir(p, TOK_SAG_SUSLU) &&
           !parser_eslesir(p, TOK_DOSYA_SONU)) {
        Token v = parser_simdiki(p);
        if (v.tip != TOK_TANIMLAYICI) {
            parser_hata(p, v, "P352", "cesit varyant adi bekleniyor", NULL);
            parser_panik_sync(p);
            break;
        }
        parser_ilerle(p);
        /* C3: Varyant(tip1, tip2, ...) — payload tip listesi (opsiyonel) */
        Dugum **pl_tipler = NULL;
        int pl_sayi = 0;
        if (parser_eslesir(p, TOK_SOL_PAREN)) {
            parser_ilerle(p);  /* ( */
            Liste pl;
            liste_baslat(&pl);
            if (!parser_eslesir(p, TOK_SAG_PAREN)) {
                do {
                    if (parser_eslesir(p, TOK_SAG_PAREN)) break;
                    Dugum *t = parse_tip(p);
                    liste_ekle(&pl, p->arena, t);
                } while (parser_tuket(p, TOK_VIRGUL));
            }
            parser_bekle(p, TOK_SAG_PAREN, "P354",
                         "cesit varyant payload'unda ')' bekleniyor");
            pl_tipler = liste_array_yap(&pl, p->arena);
            pl_sayi = pl.sayi;
        }
        Dugum *vd = dugum_tanimlayici(p->arena, v.baslangic, v.uzunluk,
                                      v.satir, v.sutun);
        if (vd) liste_ekle(&varyantlar, p->arena, vd);
        if (vsay < PARSER_CESIT_MAX_VARYANT) {
            gecici_payload[vsay] = pl_tipler;
            gecici_payload_sayi[vsay] = pl_sayi;
            vsay++;
        }
        parser_tuket(p, TOK_VIRGUL);  /* virgül opsiyonel */
        if (p->hata_sayisi >= PARSER_MAX_HATA) break;
    }
    parser_bekle(p, TOK_SAG_SUSLU, "P355", "cesit sonunda '}' bekleniyor");

    Dugum *d = dugum_olustur(p->arena, DUGUM_CESIT,
                             cesit_tok.satir, cesit_tok.sutun);
    if (!d) return NULL;
    d->veri.cesit.ad =
        ast_string_kopyala(p->arena, ad_tok.baslangic, ad_tok.uzunluk);
    d->veri.cesit.ad_uzunluk = ad_tok.uzunluk;
    int n = varyantlar.sayi;
    Dugum **varr = liste_array_yap(&varyantlar, p->arena);
    int kap = n > 0 ? n : 1;
    char **v_adlar = (char **)arena_ayir(p->arena, sizeof(char *) * (size_t)kap);
    int *v_uzlar = (int *)arena_ayir(p->arena, sizeof(int) * (size_t)kap);
    Dugum ***v_payload = (Dugum ***)arena_ayir(p->arena,
                                               sizeof(Dugum **) * (size_t)kap);
    int *v_payload_sayi = (int *)arena_ayir(p->arena,
                                            sizeof(int) * (size_t)kap);
    for (int i = 0; i < n; i++) {
        v_adlar[i] = (char *)varr[i]->veri.tanimlayici.metin;
        v_uzlar[i] = varr[i]->veri.tanimlayici.uzunluk;
        v_payload[i] = (i < vsay) ? gecici_payload[i] : NULL;
        v_payload_sayi[i] = (i < vsay) ? gecici_payload_sayi[i] : 0;
    }
    d->veri.cesit.varyantlar = v_adlar;
    d->veri.cesit.varyant_uzunluklar = v_uzlar;
    d->veri.cesit.varyant_sayi = n;
    d->veri.cesit.varyant_payload_tipleri = v_payload;
    d->veri.cesit.varyant_payload_sayilari = v_payload_sayi;
    d->veri.cesit.tip_paramlar = cesit_tip_paramlar;   /* D-302 generic çeşit */
    d->veri.cesit.tip_param_sayi = cesit_tip_param_sayi;
    (void)cesit_tp_bound; (void)cesit_tp_bound_say;    /* bound v1'de yok sayılır */
    return d;
    #undef PARSER_CESIT_MAX_VARYANT
}

/* === Ozellik (trait) tanimi ===
 * ozellik_tanimi = "ozellik" tanimlayici [tip_param_listesi] "{" uyeler "}"
 *
 * Govde icindeki her uye bir islev imzasi veya tam tanimi olabilir:
 *   islev m() -> tam32;            (imza)
 *   islev m() -> tam32 { ... }     (default impl)
 */

static Dugum *parse_ozellik_tanimi(Parser *p) {
    Token ozellik_tok = parser_simdiki(p);
    parser_ilerle(p);  /* 'ozellik' */

    Token ad_tok = parser_bekle(p, TOK_TANIMLAYICI, "P200",
                                "ozellik adi bekleniyor");

    int tip_param_sayi = 0;
    Dugum ***tip_param_boundlari = NULL;
    int *tip_param_bound_sayilari = NULL;
    char **tip_paramlar = parse_tip_param_listesi_genis(p, &tip_param_sayi,
        &tip_param_boundlari, &tip_param_bound_sayilari);

    parser_bekle(p, TOK_SOL_SUSLU, "P201",
                 "ozellik govdesi icin '{' bekleniyor");

    Liste uyeler;
    liste_baslat(&uyeler);
    while (!parser_eslesir(p, TOK_SAG_SUSLU) &&
           !parser_eslesir(p, TOK_DOSYA_SONU)) {
        Token sm = parser_simdiki(p);
        if (sm.tip == TOK_ISLEV || sm.tip == TOK_GERCEKZAMANLI ||
            sm.tip == TOK_CIPLAK) {
            Dugum *m = parse_islev_genel(p, 1);  /* imza yeterli */
            if (m) liste_ekle(&uyeler, p->arena, m);
        } else {
            parser_hata(p, sm, "P202",
                "ozellik govdesinde 'islev' bekleniyor", NULL);
            parser_panik_sync(p);
            break;
        }
    }
    parser_bekle(p, TOK_SAG_SUSLU, "P203",
                 "ozellik govde sonu '}' bekleniyor");

    Dugum *d = dugum_olustur(p->arena, DUGUM_OZELLIK,
                             ozellik_tok.satir, ozellik_tok.sutun);
    if (!d) return NULL;
    d->veri.ozellik.ad =
        ast_string_kopyala(p->arena, ad_tok.baslangic, ad_tok.uzunluk);
    d->veri.ozellik.ad_uzunluk = ad_tok.uzunluk;
    d->veri.ozellik.tip_paramlar = tip_paramlar;
    d->veri.ozellik.tip_param_sayi = tip_param_sayi;
    d->veri.ozellik.tip_param_boundlari = tip_param_boundlari;
    d->veri.ozellik.tip_param_bound_sayilari = tip_param_bound_sayilari;
    d->veri.ozellik.uyeler = liste_array_yap(&uyeler, p->arena);
    d->veri.ozellik.uye_sayi = uyeler.sayi;
    return d;
}

/* === Uygula (impl) ===
 *
 * uygula [tip_param_listesi] tip               "{" islevler "}"   (inherent)
 * uygula [tip_param_listesi] tip "icin" tip2   "{" islevler "}"   (trait impl)
 *
 * "icin" anahtar kelimesi ozellik(trait) ile hedef tip arasini ayirir.
 * Sintaks: ilk olarak parse_tip, eger sonrasi TOK_ICIN ise ikinci parse_tip.
 *
 * AST:
 *   uygula.ozellikler[] — varsa trait yollari (DUGUM_TIP_BASIT/KULLANICI), simdilik 1 tane
 *   uygula.tip          — hedef tip
 *   uygula.islevler[]   — gerçeklenen metotlar (govdeli)
 */

static Dugum *parse_uygula_tanimi(Parser *p) {
    Token uygula_tok = parser_simdiki(p);
    parser_ilerle(p);  /* 'uygula' */

    int tip_param_sayi = 0;
    Dugum ***tip_param_boundlari = NULL;
    int *tip_param_bound_sayilari = NULL;
    char **tip_paramlar = parse_tip_param_listesi_genis(p, &tip_param_sayi,
        &tip_param_boundlari, &tip_param_bound_sayilari);

    Dugum *birinci_tip = parse_tip(p);
    Dugum *hedef_tip = birinci_tip;
    Dugum **ozellikler = NULL;
    int ozellik_sayi = 0;

    if (parser_tuket(p, TOK_ICIN)) {
        /* trait impl: birinci_tip aslinda ozellik, hedef yeni */
        hedef_tip = parse_tip(p);
        ozellikler = (Dugum **)arena_ayir(p->arena, sizeof(Dugum *));
        if (ozellikler) {
            ozellikler[0] = birinci_tip;
            ozellik_sayi = 1;
        }
    }

    parser_bekle(p, TOK_SOL_SUSLU, "P210",
                 "uygula govdesi icin '{' bekleniyor");

    Liste islevler;
    liste_baslat(&islevler);
    while (!parser_eslesir(p, TOK_SAG_SUSLU) &&
           !parser_eslesir(p, TOK_DOSYA_SONU)) {
        Token sm = parser_simdiki(p);
        if (sm.tip == TOK_ISLEV || sm.tip == TOK_GERCEKZAMANLI ||
            sm.tip == TOK_CIPLAK) {
            Dugum *m = parse_islev_tanimi(p);  /* govde zorunlu */
            if (m) liste_ekle(&islevler, p->arena, m);
        } else {
            parser_hata(p, sm, "P211",
                "uygula govdesinde 'islev' bekleniyor", NULL);
            parser_panik_sync(p);
            break;
        }
    }
    parser_bekle(p, TOK_SAG_SUSLU, "P212",
                 "uygula govde sonu '}' bekleniyor");

    Dugum *d = dugum_olustur(p->arena, DUGUM_UYGULA,
                             uygula_tok.satir, uygula_tok.sutun);
    if (!d) return NULL;
    d->veri.uygula.tip_paramlar = tip_paramlar;
    d->veri.uygula.tip_param_sayi = tip_param_sayi;
    d->veri.uygula.tip_param_boundlari = tip_param_boundlari;
    d->veri.uygula.tip_param_bound_sayilari = tip_param_bound_sayilari;
    d->veri.uygula.tip = hedef_tip;
    d->veri.uygula.ozellikler = ozellikler;
    d->veri.uygula.ozellik_sayi = ozellik_sayi;
    d->veri.uygula.islevler = liste_array_yap(&islevler, p->arena);
    d->veri.uygula.islev_sayi = islevler.sayi;
    return d;
}

/* === Sabit ===
 * sabit_tanimi = "sabit" tanimlayici ":" tip "=" ifade ";" */

static Dugum *parse_sabit_tanimi(Parser *p) {
    Token sabit_tok = parser_simdiki(p);
    parser_ilerle(p);

    Token ad_tok = parser_bekle(p, TOK_TANIMLAYICI, "P030",
                                "sabit adi bekleniyor");
    parser_bekle(p, TOK_IKI_NOKTA, "P031", "':' bekleniyor (sabit tipi)");
    Dugum *tip = parse_tip(p);
    parser_bekle(p, TOK_ESIT, "P032", "'=' bekleniyor (sabit degeri)");
    Dugum *deger = parse_ifade(p);
    parser_bekle(p, TOK_NOKTALI_VIRGUL, "P033", "';' bekleniyor");

    Dugum *d = dugum_olustur(p->arena, DUGUM_SABIT,
                             sabit_tok.satir, sabit_tok.sutun);
    if (!d) return NULL;
    d->veri.sabit.ad =
        ast_string_kopyala(p->arena, ad_tok.baslangic, ad_tok.uzunluk);
    d->veri.sabit.ad_uzunluk = ad_tok.uzunluk;
    d->veri.sabit.tip = tip;
    d->veri.sabit.deger = deger;
    return d;
}

/* === Kullan ===
 * kullan_bildirimi = "kullan" modul_yolu
 *                    [ "::" "{" ad ("," ad)* "}" | "olarak" ad ] ";"
 *
 * Çok-dosya modül A biçimleri:
 *   kullan dizi;                  -> nitelikli erişim bağı (dizi::...)
 *   kullan dizi::{Liste, ekle};   -> seçili adlar niteliksiz
 *   kullan dizi olarak d;         -> alias (d::...)
 * Çok-segment çıplak yol (kullan a::b::c;) legacy düzleştirme olarak
 * korunur (drivers/ + test/crossfile tüketicileri). Seçili/alias
 * biçimleri v1'de tek-segment modül adı gerektirir. */

static Dugum *parse_kullan(Parser *p) {
    Token kullan_tok = parser_simdiki(p);
    parser_ilerle(p);

    /* Yol icindeki tum tanimlayicilari topla, "::" ile birlestirip arena'da sakla */
    Token ilk = parser_bekle(p, TOK_TANIMLAYICI, "P040", "yol bekleniyor");

    /* Ham toplam uzunluk hesapla */
    int toplam_uz = ilk.uzunluk;
    int segment_sayi = 1;
    /* Geçici depolama icin counter+arena gerek - basit: tek pass yap */
    /* Stratejimiz: arena'da parca parca buyut. Once ilk yaz, sonra ekle. */
    char *yol = (char *)arena_ayir(p->arena, (size_t)ilk.uzunluk + 1);
    if (yol) {
        memcpy(yol, ilk.baslangic, (size_t)ilk.uzunluk);
        yol[ilk.uzunluk] = '\0';
    }

    /* Seçili import listesi (kullan m::{a, b};) */
    char **secili_adlar = NULL;
    int *secili_uzunluklar = NULL;
    int secili_sayi = 0;

    int glob_mi = 0;
    while (parser_eslesir(p, TOK_CIFT_IKI_NOKTA)) {
        parser_ilerle(p);
        /* [D-814] "::*" -> glob import: adlar yüklemede modülün `genel` öğelerinden gelir. */
        if (parser_eslesir(p, TOK_YILDIZ)) {
            parser_ilerle(p);
            glob_mi = 1;
            break;  /* `*` yoldan sonra son öğe */
        }
        /* "::{" -> seçili import listesi */
        if (parser_eslesir(p, TOK_SOL_SUSLU)) {
            parser_ilerle(p);
            Liste adlar;
            liste_baslat(&adlar);
            for (;;) {
                Token ad_tok = parser_bekle(p, TOK_TANIMLAYICI, "P043",
                                            "secili import adi bekleniyor");
                /* Adi DUGUM_TANIMLAYICI olarak gecici tasi (liste Dugum* ister) */
                Dugum *ad_d = dugum_tanimlayici(p->arena, ad_tok.baslangic,
                                                ad_tok.uzunluk,
                                                ad_tok.satir, ad_tok.sutun);
                if (ad_d) liste_ekle(&adlar, p->arena, ad_d);
                if (parser_eslesir(p, TOK_VIRGUL)) { parser_ilerle(p); continue; }
                break;
            }
            parser_bekle(p, TOK_SAG_SUSLU, "P044",
                         "secili import listesi icin '}' bekleniyor");
            secili_sayi = adlar.sayi;
            if (secili_sayi > 0) {
                Dugum **arr = liste_array_yap(&adlar, p->arena);
                secili_adlar = (char **)arena_ayir(p->arena,
                    sizeof(char *) * (size_t)secili_sayi);
                secili_uzunluklar = (int *)arena_ayir(p->arena,
                    sizeof(int) * (size_t)secili_sayi);
                if (secili_adlar && secili_uzunluklar && arr) {
                    for (int i = 0; i < secili_sayi; i++) {
                        secili_adlar[i] =
                            (char *)arr[i]->veri.tanimlayici.metin;
                        secili_uzunluklar[i] =
                            arr[i]->veri.tanimlayici.uzunluk;
                    }
                } else {
                    secili_sayi = 0;
                    secili_adlar = NULL;
                    secili_uzunluklar = NULL;
                }
            }
            break;  /* liste yoldan sonra son oge */
        }
        Token sonra = parser_bekle(p, TOK_TANIMLAYICI, "P041",
                                   "yol devami bekleniyor");
        /* Yeni boyut: eski + 2 (::) + sonra.uzunluk + 1 (null) */
        int yeni_uz = toplam_uz + 2 + sonra.uzunluk;
        char *yeni = (char *)arena_ayir(p->arena, (size_t)yeni_uz + 1);
        if (yeni && yol) {
            memcpy(yeni, yol, (size_t)toplam_uz);
            memcpy(yeni + toplam_uz, "::", 2);
            memcpy(yeni + toplam_uz + 2, sonra.baslangic, (size_t)sonra.uzunluk);
            yeni[yeni_uz] = '\0';
            yol = yeni;
            toplam_uz = yeni_uz;
        }
        segment_sayi++;
    }

    /* "olarak d" -> alias */
    const char *alias_ad = NULL;
    int alias_ad_uz = 0;
    if (parser_eslesir(p, TOK_OLARAK)) {
        parser_ilerle(p);
        Token a_tok = parser_bekle(p, TOK_TANIMLAYICI, "P045",
                                   "alias adi bekleniyor");
        alias_ad = ast_string_kopyala(p->arena, a_tok.baslangic, a_tok.uzunluk);
        alias_ad_uz = a_tok.uzunluk;
    }

    /* [D-580] P046 KALDIRILDI. Eski v1 siniri seçili/alias importu TEK
     * segmentle sinirliyordu; bunun sonucu, ic ice dizindeki bir modulun
     * YALNIZ legacy duzlestirmeyle (cok-segment + ciplak ad) erisilebilir
     * olmasiydi ve o yol T041'i (private-by-default) HIC uygulamiyor
     * (D-520: 67 ithalatin 37'si bu yolda). Yani kisit, gizlilik kacagini
     * KACINILMAZ kiliyordu.
     * ⚠ Bu, D-520'yi tek basina KAPATMAZ; onu ASAMALI goce ACAR: artik
     * ic ice bir modul yeni-bicimde (alias/secili) ithal edilebilir ve
     * dosyalar teker teker goc edebilir, her adimda yesil kalarak. */

    parser_bekle(p, TOK_NOKTALI_VIRGUL, "P042", "';' bekleniyor");

    Dugum *d = dugum_olustur(p->arena, DUGUM_KULLAN,
                             kullan_tok.satir, kullan_tok.sutun);
    if (!d) return NULL;
    d->veri.kullan.yol = yol;
    d->veri.kullan.yol_uzunluk = toplam_uz;
    d->veri.kullan.segment_sayi = segment_sayi;
    d->veri.kullan.secili_adlar = secili_adlar;
    d->veri.kullan.secili_uzunluklar = secili_uzunluklar;
    d->veri.kullan.secili_sayi = secili_sayi;
    d->veri.kullan.alias_ad = alias_ad;
    d->veri.kullan.alias_ad_uz = alias_ad_uz;
    d->veri.kullan.glob_mi = glob_mi;
    return d;
}

/* === Disa === */

static Dugum *parse_disa(Parser *p) {
    Token disa_tok = parser_simdiki(p);
    parser_ilerle(p);

    Dugum *tanim = NULL;
    Token sonra = parser_simdiki(p);
    switch (sonra.tip) {
        case TOK_CIPLAK:          /* D-254: 'dışa çıplak işlev ...' */
        case TOK_GERCEKZAMANLI:   /* Realtime Spec V1: 'dışa gerçekzamanlı işlev ...' */
        case TOK_ISLEV:  tanim = parse_islev_tanimi(p); break;
        case TOK_YAPI:   tanim = parse_yapi_tanimi(p);  break;
        case TOK_CESIT:  tanim = parse_cesit_tanimi(p); break;
        case TOK_SABIT:  tanim = parse_sabit_tanimi(p); break;
        default:
            parser_hata(p, sonra, "P050",
                "'disa' sonrasi tanim bekleniyor (islev/yapi/sabit)", NULL);
            tanim = dugum_hata(p->arena, sonra.satir, sonra.sutun);
            parser_panik_sync(p);
            break;
    }

    Dugum *d = dugum_olustur(p->arena, DUGUM_DISA,
                             disa_tok.satir, disa_tok.sutun);
    if (!d) return NULL;
    d->veri.disa.tanim = tanim;
    return d;
}

/* === Genel (Çok-dosya modül A: çapraz-modül export işareti) ===
 * 'genel' tanımı SARMALAMAZ (dışa'nın aksine) — tanım düğümünde
 * genel_mi bayrağını kurar. Görünürlük yalnız dosya-modüllerinde
 * uygulanır (tip_kontrol DUGUM_YOL); dosya-içi modüller etkilenmez. */

static Dugum *parse_genel(Parser *p) {
    parser_ilerle(p);  /* 'genel' */
    Token sonra = parser_simdiki(p);
    Dugum *tanim = NULL;
    switch (sonra.tip) {
        case TOK_CIPLAK:          /* D-254: 'genel çıplak işlev ...' */
        case TOK_GERCEKZAMANLI:   /* 'genel gerçekzamanlı işlev ...' */
        case TOK_ISLEV:  tanim = parse_islev_tanimi(p); break;
        case TOK_YAPI:   tanim = parse_yapi_tanimi(p);  break;
        case TOK_CESIT:  tanim = parse_cesit_tanimi(p); break;
        case TOK_SABIT:  tanim = parse_sabit_tanimi(p); break;
        case TOK_KULLAN: {
            /* [D-819] D7d yeniden dışa verme: yalnız seçili liste ya da glob
             * (`genel kullan m;` / `olarak` biçimi P051 — düğüm sıradan
             * `kullan` olarak kalır, ithalat yine yapılır). */
            tanim = parse_kullan(p);
            if (tanim && tanim->tip == DUGUM_KULLAN) {
                if (tanim->veri.kullan.secili_sayi > 0 || tanim->veri.kullan.glob_mi)
                    tanim->veri.kullan.genel_mi = 1;
                else
                    parser_hata(p, sonra, "P051",
                        "'genel kullan' yalniz secili liste ya da glob alir "
                        "(kullan m::{a, b}; / kullan m::*;)", NULL);
            }
            return tanim;
        }
        default:
            parser_hata(p, sonra, "P051",
                "'genel' sonrasi tanim bekleniyor (islev/yapi/cesit/sabit)",
                NULL);
            tanim = dugum_hata(p->arena, sonra.satir, sonra.sutun);
            parser_panik_sync(p);
            return tanim;
    }
    if (tanim) {
        switch (tanim->tip) {
            case DUGUM_ISLEV: tanim->veri.islev.genel_mi = 1; break;
            case DUGUM_YAPI:  tanim->veri.yapi.genel_mi = 1;  break;
            case DUGUM_CESIT: tanim->veri.cesit.genel_mi = 1; break;
            case DUGUM_SABIT: tanim->veri.sabit.genel_mi = 1; break;
            default: break;
        }
    }
    return tanim;
}

/* === Modul ===
 * modul_tanimi = "modul" tanimlayici "{" ust_oge* "}" */

static Dugum *parse_modul_tanimi(Parser *p) {
    Token modul_tok = parser_simdiki(p);
    parser_ilerle(p);
    Token ad_tok = parser_bekle(p, TOK_TANIMLAYICI, "P060",
                                "modul adi bekleniyor");
    parser_bekle(p, TOK_SOL_SUSLU, "P061", "'{' bekleniyor");

    Liste uyeler;
    liste_baslat(&uyeler);
    while (!parser_eslesir(p, TOK_SAG_SUSLU) &&
           !parser_eslesir(p, TOK_DOSYA_SONU)) {
        Dugum *uye = parse_ust_oge(p);
        if (uye) liste_ekle(&uyeler, p->arena, uye);
        if (p->hata_sayisi >= PARSER_MAX_HATA) break;
    }
    parser_bekle(p, TOK_SAG_SUSLU, "P062", "'}' bekleniyor");

    Dugum *d = dugum_olustur(p->arena, DUGUM_MODUL,
                             modul_tok.satir, modul_tok.sutun);
    if (!d) return NULL;
    d->veri.modul.ad =
        ast_string_kopyala(p->arena, ad_tok.baslangic, ad_tok.uzunluk);
    d->veri.modul.ad_uzunluk = ad_tok.uzunluk;
    d->veri.modul.uyeler = liste_array_yap(&uyeler, p->arena);
    d->veri.modul.sayi = uyeler.sayi;
    return d;
}

/* === Ust oge === */

/* D-252: küresel değişken ad: tip = init;  — modül-düzeyi mutable global.
 * DUGUM_DEGISKEN(kuresel_mi=1) döner. Bootstrap-circularity çözümü (WALL-1):
 * allocator'ın kalıcı durumunu (bump-pointer) tutar. Güvensiz-scoped erişim
 * (checker E010 enforce); yalnız skaler/ptr tip (checker enforce). */
static Dugum *parse_kuresel_tanimi(Parser *p) {
    Token kuresel_tok = parser_simdiki(p);
    parser_ilerle(p);  /* 'küresel' */
    parser_bekle(p, TOK_DEGISKEN, "P034", "'degisken' bekleniyor (kuresel sonrasi)");
    Token ad_tok = parser_bekle(p, TOK_TANIMLAYICI, "P035",
                                "kuresel degisken adi bekleniyor");
    parser_bekle(p, TOK_IKI_NOKTA, "P036", "':' bekleniyor (kuresel tipi)");
    Dugum *tip = parse_tip(p);
    parser_bekle(p, TOK_ESIT, "P037", "'=' bekleniyor (kuresel baslangic degeri)");
    Dugum *deger = parse_ifade(p);
    parser_bekle(p, TOK_NOKTALI_VIRGUL, "P038", "';' bekleniyor");

    Dugum *d = dugum_olustur(p->arena, DUGUM_DEGISKEN,
                             kuresel_tok.satir, kuresel_tok.sutun);
    if (!d) return NULL;
    d->veri.degisken.ad =
        ast_string_kopyala(p->arena, ad_tok.baslangic, ad_tok.uzunluk);
    d->veri.degisken.ad_uzunluk = ad_tok.uzunluk;
    d->veri.degisken.tip = tip;
    d->veri.degisken.deger = deger;
    d->veri.degisken.kuresel_mi = 1;
    return d;
}

static Dugum *parse_ust_oge(Parser *p) {
    Token t = parser_simdiki(p);
    switch (t.tip) {
        case TOK_KURESEL: return parse_kuresel_tanimi(p);
        case TOK_CIPLAK:          /* D-254: 'çıplak işlev ...' */
        case TOK_GERCEKZAMANLI:   /* Realtime Spec V1: 'gerçekzamanlı işlev ...' */
        case TOK_ISLEV:   return parse_islev_tanimi(p);
        case TOK_YAPI:    return parse_yapi_tanimi(p);
        case TOK_CESIT:   return parse_cesit_tanimi(p);
        case TOK_OZELLIK: return parse_ozellik_tanimi(p);
        case TOK_UYGULA:  return parse_uygula_tanimi(p);
        case TOK_KULLAN:  return parse_kullan(p);
        case TOK_DISA:    return parse_disa(p);
        case TOK_GENEL:   return parse_genel(p);
        case TOK_MODUL:   return parse_modul_tanimi(p);
        case TOK_SABIT:   return parse_sabit_tanimi(p);
        default:
            parser_hata(p, t, "P001",
                "ust duzey tanim bekleniyor (islev/yapi/cesit/ozellik/uygula/kullan/disa/modul/sabit)",
                NULL);
            parser_panik_sync(p);
            return NULL;
    }
}

/* === Blok ve deyimler === */
/* parse_blok public — ifade.c lambda govdesi icin kullanir */

Dugum *parse_blok(Parser *p) {
    Token sus_tok = parser_simdiki(p);
    parser_bekle(p, TOK_SOL_SUSLU, "P070", "'{' bekleniyor");

    Liste deyimler;
    liste_baslat(&deyimler);

    while (!parser_eslesir(p, TOK_SAG_SUSLU) &&
           !parser_eslesir(p, TOK_DOSYA_SONU)) {
        Token once = parser_simdiki(p);
        Dugum *deyim = parse_deyim(p);
        if (deyim) liste_ekle(&deyimler, p->arena, deyim);
        /* Sonsuz dongu korumasi: token ilerlemediyse zorla ilerle */
        if (parser_simdiki(p).baslangic == once.baslangic &&
            !parser_eslesir(p, TOK_DOSYA_SONU)) {
            parser_ilerle(p);
        }
        if (p->hata_sayisi >= PARSER_MAX_HATA) break;
    }
    parser_bekle(p, TOK_SAG_SUSLU, "P071", "'}' bekleniyor");

    return dugum_blok(p->arena,
                      liste_array_yap(&deyimler, p->arena),
                      deyimler.sayi,
                      sus_tok.satir, sus_tok.sutun);
}

static Dugum *parse_deyim(Parser *p) {
    Token t = parser_simdiki(p);
    switch (t.tip) {
        case TOK_DEGISKEN:    return parse_degisken_deyimi(p);
        case TOK_VER:         return parse_ver_deyimi(p);
        case TOK_SOL_SUSLU:   return parse_blok(p);
        case TOK_EGER:        return parse_eger_deyimi(p);
        case TOK_IKEN:        return parse_iken_deyimi(p);
        case TOK_ICIN:        return parse_icin_deyimi(p);
        case TOK_ESLES:       return parse_esles_deyimi(p);
        case TOK_GUVENSIZ:    return parse_guvensiz_blogu(p);
        case TOK_SATIRICI_ASM: return parse_satirici_asm(p);
        default:
            return parse_ifade_veya_atama_deyimi(p);
    }
}

/* degisken_tanimi = "degisken" tanimlayici [":" tip] "=" ifade ";" */

static Dugum *parse_degisken_deyimi(Parser *p) {
    Token deg_tok = parser_simdiki(p);
    parser_ilerle(p);
    Token ad_tok = parser_bekle(p, TOK_TANIMLAYICI, "P080",
                                "degisken adi bekleniyor");

    Dugum *tip = NULL;
    if (parser_tuket(p, TOK_IKI_NOKTA)) {
        tip = parse_tip(p);
    }
    parser_bekle(p, TOK_ESIT, "P081",
                 "'=' bekleniyor (degisken degeri)");
    Dugum *deger = parse_ifade(p);
    parser_bekle(p, TOK_NOKTALI_VIRGUL, "P082", "';' bekleniyor");

    Dugum *d = dugum_olustur(p->arena, DUGUM_DEGISKEN,
                             deg_tok.satir, deg_tok.sutun);
    if (!d) return NULL;
    d->veri.degisken.ad =
        ast_string_kopyala(p->arena, ad_tok.baslangic, ad_tok.uzunluk);
    d->veri.degisken.ad_uzunluk = ad_tok.uzunluk;
    d->veri.degisken.tip = tip;
    d->veri.degisken.deger = deger;
    return d;
}

/* ver_deyimi = "ver" [ifade] ";" */

static Dugum *parse_ver_deyimi(Parser *p) {
    Token ver_tok = parser_simdiki(p);
    parser_ilerle(p);

    Dugum *deger = NULL;
    if (!parser_eslesir(p, TOK_NOKTALI_VIRGUL)) {
        deger = parse_ifade(p);
    }
    parser_bekle(p, TOK_NOKTALI_VIRGUL, "P090", "';' bekleniyor");
    return dugum_ver(p->arena, deger, ver_tok.satir, ver_tok.sutun);
}

/* ifade veya atama: ifade parse, sonra '=' varsa atama, ';' varsa ifade_deyimi */

static Dugum *parse_ifade_veya_atama_deyimi(Parser *p) {
    int satir = p->simdiki.satir;
    int sutun = p->simdiki.sutun;
    Dugum *ifade = parse_ifade(p);

    if (parser_tuket(p, TOK_ESIT)) {
        Dugum *deger = parse_ifade(p);
        parser_bekle(p, TOK_NOKTALI_VIRGUL, "P100", "';' bekleniyor");
        Dugum *d = dugum_olustur(p->arena, DUGUM_ATAMA, satir, sutun);
        if (!d) return NULL;
        d->veri.atama.hedef = ifade;
        d->veri.atama.deger = deger;
        return d;
    }
    parser_bekle(p, TOK_NOKTALI_VIRGUL, "P101", "';' bekleniyor");
    Dugum *d = dugum_olustur(p->arena, DUGUM_IFADE_DEYIMI, satir, sutun);
    if (!d) return NULL;
    d->veri.ifade_deyimi.ifade = ifade;
    return d;
}

/* === Kondisyonel ifade yardimcisi ===
 * eger/iken/icin/esles sonrasi ifade parse ederken, tanimlayici sonrasi
 * '{' yapi_olusturma yerine blok basi sayilmali. Flag ile yonetilir. */

static Dugum *parse_kosul_ifadesi(Parser *p) {
    int eski_izin = p->yapi_olusturma_izni;
    p->yapi_olusturma_izni = 0;
    Dugum *d = parse_ifade(p);
    p->yapi_olusturma_izni = eski_izin;
    return d;
}

/* === Eger deyimi ===
 * eger_deyimi = "eger" ifade blok { "degilse" "eger" ifade blok } [ "degilse" blok ] */

static Dugum *parse_eger_deyimi(Parser *p) {
    Token eger_tok = parser_simdiki(p);
    parser_ilerle(p);  /* 'eger' */

    Dugum *kosul = parse_kosul_ifadesi(p);
    Dugum *gozdoldur = parse_blok(p);

    Dugum *yan = NULL;
    if (parser_tuket(p, TOK_DEGILSE)) {
        if (parser_eslesir(p, TOK_EGER)) {
            /* degilse eger -> recursive (else if zinciri) */
            yan = parse_eger_deyimi(p);
        } else {
            yan = parse_blok(p);
        }
    }

    return dugum_eger(p->arena, kosul, gozdoldur, yan,
                      eger_tok.satir, eger_tok.sutun);
}

/* === Iken deyimi ===
 * iken_deyimi = "iken" ifade blok */

static Dugum *parse_iken_deyimi(Parser *p) {
    Token iken_tok = parser_simdiki(p);
    parser_ilerle(p);

    Dugum *kosul = parse_kosul_ifadesi(p);
    Dugum *govde = parse_blok(p);

    Dugum *d = dugum_olustur(p->arena, DUGUM_IKEN,
                             iken_tok.satir, iken_tok.sutun);
    if (!d) return NULL;
    d->veri.iken.kosul = kosul;
    d->veri.iken.govde = govde;
    return d;
}

/* === Icin deyimi ===
 * icin_deyimi = "icin" tanimlayici ":" ifade blok */

static Dugum *parse_icin_deyimi(Parser *p) {
    Token icin_tok = parser_simdiki(p);
    parser_ilerle(p);

    Token deg_tok = parser_bekle(p, TOK_TANIMLAYICI, "P200",
                                  "degisken adi bekleniyor (icin dongusu)");
    parser_bekle(p, TOK_IKI_NOKTA, "P201", "':' bekleniyor (icin dongusu)");
    Dugum *koleksiyon = parse_kosul_ifadesi(p);
    Dugum *govde = parse_blok(p);

    Dugum *d = dugum_olustur(p->arena, DUGUM_ICIN,
                             icin_tok.satir, icin_tok.sutun);
    if (!d) return NULL;
    d->veri.icin.degisken_adi =
        ast_string_kopyala(p->arena, deg_tok.baslangic, deg_tok.uzunluk);
    d->veri.icin.degisken_adi_uzunluk = deg_tok.uzunluk;
    d->veri.icin.koleksiyon = koleksiyon;
    d->veri.icin.govde = govde;
    return d;
}

/* === Desen ve esles kolu === */

static Dugum *parse_desen(Parser *p) {
    Token t = parser_simdiki(p);

    /* Joker: tanımlayıcı "_" */
    if (t.tip == TOK_TANIMLAYICI && t.uzunluk == 1 && t.baslangic[0] == '_') {
        parser_ilerle(p);
        return dugum_olustur(p->arena, DUGUM_DESEN_JOKER, t.satir, t.sutun);
    }

    /* Tanımlayıcı veya yapıcı (TipAdi(alt_desenler)).
     * Anahtar kelime desenleri (hic, deger, tamam, hata) da burada —
     * secimlik<T> ve sonuc<T,E> pattern matching icin:
     *   secimlik:  'hic' (None), 'deger(v)' (Some(v))
     *   sonuc:     'tamam(v)' (Ok), 'hata(m)' (Err)
     * (Kirmizi C: parser fix — runtime primitifler oturumu) */
    if (t.tip == TOK_TANIMLAYICI || t.tip == TOK_HIC || t.tip == TOK_DEGER ||
        t.tip == TOK_TAMAM || t.tip == TOK_HATA) {
        const char *ad_baslangic = t.baslangic;
        int ad_uzunluk = t.uzunluk;
        int satir = t.satir;
        int sutun = t.sutun;
        parser_ilerle(p);

        /* C2.7: Cesit::Varyant deseni (payloadsuz sum-type varyantı). */
        if (parser_eslesir(p, TOK_CIFT_IKI_NOKTA)) {
            parser_ilerle(p);
            Token vt = parser_bekle(p, TOK_TANIMLAYICI, "P212",
                "Cesit::Varyant deseninde varyant adi bekleniyor");
            Dugum *d = dugum_olustur(p->arena, DUGUM_DESEN_YOL, satir, sutun);
            if (d) {
                d->veri.desen_yol.cesit_ad =
                    ast_string_kopyala(p->arena, ad_baslangic, ad_uzunluk);
                d->veri.desen_yol.cesit_uz = ad_uzunluk;
                d->veri.desen_yol.varyant_ad =
                    ast_string_kopyala(p->arena, vt.baslangic, vt.uzunluk);
                d->veri.desen_yol.varyant_uz = vt.uzunluk;
            }
            /* C3: payload bağlama deseni Cesit::V(a, b) — alt-desenler */
            if (d && parser_eslesir(p, TOK_SOL_PAREN)) {
                parser_ilerle(p);  /* ( */
                Liste alt;
                liste_baslat(&alt);
                if (!parser_eslesir(p, TOK_SAG_PAREN)) {
                    do {
                        if (parser_eslesir(p, TOK_SAG_PAREN)) break;
                        liste_ekle(&alt, p->arena, parse_desen(p));
                    } while (parser_tuket(p, TOK_VIRGUL));
                }
                parser_bekle(p, TOK_SAG_PAREN, "P213",
                             "Cesit::V payload deseninde ')' bekleniyor");
                d->veri.desen_yol.alt_desenler = liste_array_yap(&alt, p->arena);
                d->veri.desen_yol.alt_sayi = alt.sayi;
            }
            return d;
        }

        /* D-318: `YapiAdi { alan1, alan2 }` — yapi destructuring deseni.
         * Desen POZISYONUNDA `{` belirsiz DEGILDIR: kol govdesi `=>` sonrasi
         * gelir, dolayisiyla burada gorulen `{` yalniz yapi deseni olabilir. */
        if (t.tip == TOK_TANIMLAYICI && parser_eslesir(p, TOK_SOL_SUSLU)) {
            parser_ilerle(p);  /* { */
            Liste adlar;
            liste_baslat(&adlar);
            Liste uzlar;
            liste_baslat(&uzlar);
            if (!parser_eslesir(p, TOK_SAG_SUSLU)) {
                do {
                    if (parser_eslesir(p, TOK_SAG_SUSLU)) break;
                    Token at = parser_bekle(p, TOK_TANIMLAYICI, "P214",
                        "yapi deseninde alan adi bekleniyor");
                    liste_ekle(&adlar, p->arena,
                        (Dugum *)ast_string_kopyala(p->arena,
                                                    at.baslangic, at.uzunluk));
                    liste_ekle(&uzlar, p->arena, (Dugum *)(size_t)at.uzunluk);
                } while (parser_tuket(p, TOK_VIRGUL));
            }
            parser_bekle(p, TOK_SAG_SUSLU, "P215",
                         "yapi deseninde '}' bekleniyor");
            Dugum *d = dugum_olustur(p->arena, DUGUM_DESEN_YAPI, satir, sutun);
            if (d) {
                d->veri.desen_yapi.yapi_ad =
                    ast_string_kopyala(p->arena, ad_baslangic, ad_uzunluk);
                d->veri.desen_yapi.yapi_uz = ad_uzunluk;
                d->veri.desen_yapi.alan_sayi = adlar.sayi;
                d->veri.desen_yapi.alan_adlar =
                    (const char **)liste_array_yap(&adlar, p->arena);
                int *uz_dizi = (int *)arena_ayir(p->arena,
                                   sizeof(int) * (size_t)(uzlar.sayi ? uzlar.sayi : 1));
                Dugum **uz_ham = liste_array_yap(&uzlar, p->arena);
                for (int i = 0; i < uzlar.sayi; i++)
                    uz_dizi[i] = (int)(size_t)uz_ham[i];
                d->veri.desen_yapi.alan_uzlar = uz_dizi;
            }
            return d;
        }

        if (parser_eslesir(p, TOK_SOL_PAREN)) {
            parser_ilerle(p);
            Liste alt;
            liste_baslat(&alt);
            if (!parser_eslesir(p, TOK_SAG_PAREN)) {
                do {
                    if (parser_eslesir(p, TOK_SAG_PAREN)) break;
                    Dugum *alt_d = parse_desen(p);
                    liste_ekle(&alt, p->arena, alt_d);
                } while (parser_tuket(p, TOK_VIRGUL));
            }
            parser_bekle(p, TOK_SAG_PAREN, "P210",
                         "yapici deseninde ')' bekleniyor");

            Dugum *d = dugum_olustur(p->arena, DUGUM_DESEN_YAPICI,
                                     satir, sutun);
            if (d) {
                d->veri.desen_yapici.ad =
                    ast_string_kopyala(p->arena, ad_baslangic, ad_uzunluk);
                d->veri.desen_yapici.ad_uzunluk = ad_uzunluk;
                d->veri.desen_yapici.alt_desenler =
                    liste_array_yap(&alt, p->arena);
                d->veri.desen_yapici.sayi = alt.sayi;
            }
            return d;
        }

        Dugum *d = dugum_olustur(p->arena, DUGUM_DESEN_TANIMLAYICI,
                                 satir, sutun);
        if (d) {
            d->veri.desen_tanimlayici.ad =
                ast_string_kopyala(p->arena, ad_baslangic, ad_uzunluk);
            d->veri.desen_tanimlayici.ad_uzunluk = ad_uzunluk;
        }
        return d;
    }

    /* Literal desenler — parse_ifade safe (operator yok arasinda, => durdurur) */
    if (t.tip == TOK_TAMSAYI || t.tip == TOK_ONDALIK ||
        t.tip == TOK_METIN   || t.tip == TOK_HAM_METIN || t.tip == TOK_KARAKTER ||
        t.tip == TOK_DOGRU   || t.tip == TOK_YANLIS || t.tip == TOK_BOS) {
        Dugum *lit = parse_ifade(p);
        Dugum *d = dugum_olustur(p->arena, DUGUM_DESEN_LITERAL,
                                 t.satir, t.sutun);
        if (d) d->veri.desen_literal.deger = lit;
        return d;
    }

    parser_hata(p, t, "P211", "desen bekleniyor", NULL);
    return dugum_hata(p->arena, t.satir, t.sutun);
}

static Dugum *parse_esles_kolu(Parser *p) {
    int satir = p->simdiki.satir;
    int sutun = p->simdiki.sutun;
    Dugum *desen = parse_desen(p);
    parser_bekle(p, TOK_KALIN_OK, "P220",
                 "esles kolunda '=>' bekleniyor");

    Dugum *govde;
    if (parser_eslesir(p, TOK_SOL_SUSLU)) {
        govde = parse_blok(p);
    } else {
        govde = parse_ifade(p);
        parser_bekle(p, TOK_NOKTALI_VIRGUL, "P221",
                     "esles kolu sonunda ';' bekleniyor");
    }

    Dugum *d = dugum_olustur(p->arena, DUGUM_ESLES_KOLU, satir, sutun);
    if (!d) return NULL;
    d->veri.esles_kolu.desen = desen;
    d->veri.esles_kolu.govde = govde;
    return d;
}

/* === Esles deyimi ===
 * esles_deyimi = "esles" ifade "{" { esles_kolu } "}" */

static Dugum *parse_esles_deyimi(Parser *p) {
    Token esles_tok = parser_simdiki(p);
    parser_ilerle(p);

    Dugum *deger = parse_kosul_ifadesi(p);
    parser_bekle(p, TOK_SOL_SUSLU, "P230",
                 "esles govdesi icin '{' bekleniyor");

    Liste kollar;
    liste_baslat(&kollar);
    while (!parser_eslesir(p, TOK_SAG_SUSLU) &&
           !parser_eslesir(p, TOK_DOSYA_SONU)) {
        Dugum *kol = parse_esles_kolu(p);
        if (kol) liste_ekle(&kollar, p->arena, kol);
        if (p->hata_sayisi >= PARSER_MAX_HATA) break;
    }
    parser_bekle(p, TOK_SAG_SUSLU, "P231",
                 "esles sonunda '}' bekleniyor");

    Dugum *d = dugum_olustur(p->arena, DUGUM_ESLES,
                             esles_tok.satir, esles_tok.sutun);
    if (!d) return NULL;
    d->veri.esles.deger = deger;
    d->veri.esles.kollar = liste_array_yap(&kollar, p->arena);
    d->veri.esles.kol_sayi = kollar.sayi;
    return d;
}

/* === Guvensiz blok ===
 * guvensiz_blogu = "guvensiz" [ "[" tanimlayici ":" metin_literali "]" ] blok */

static Dugum *parse_guvensiz_blogu(Parser *p) {
    Token guv_tok = parser_simdiki(p);
    parser_ilerle(p);

    const char *aciklama_ad = NULL;
    int aciklama_ad_uz = 0;
    const char *aciklama_metin = NULL;
    int aciklama_metin_uz = 0;

    if (parser_tuket(p, TOK_SOL_KOSELI)) {
        Token ad_tok = parser_bekle(p, TOK_TANIMLAYICI, "P240",
                                     "aciklama adi bekleniyor");
        parser_bekle(p, TOK_IKI_NOKTA, "P241", "':' bekleniyor");
        Token metin_tok = parser_bekle(p, TOK_METIN, "P242",
                                        "metin literali bekleniyor");
        parser_bekle(p, TOK_SAG_KOSELI, "P243",
                     "guvensiz aciklamasinda ']' bekleniyor");

        aciklama_ad = ast_string_kopyala(p->arena,
                                          ad_tok.baslangic, ad_tok.uzunluk);
        aciklama_ad_uz = ad_tok.uzunluk;
        /* metin tirnaklar dahil — icerigi cikar */
        int ic_uz = metin_tok.uzunluk - 2;
        if (ic_uz < 0) ic_uz = 0;
        aciklama_metin = ast_string_kopyala(p->arena,
                                             metin_tok.baslangic + 1, ic_uz);
        aciklama_metin_uz = ic_uz;
    }

    Dugum *blok = parse_blok(p);

    Dugum *d = dugum_olustur(p->arena, DUGUM_GUVENSIZ,
                             guv_tok.satir, guv_tok.sutun);
    if (!d) return NULL;
    d->veri.guvensiz.aciklama_ad = aciklama_ad;
    d->veri.guvensiz.aciklama_ad_uzunluk = aciklama_ad_uz;
    d->veri.guvensiz.aciklama_metin = aciklama_metin;
    d->veri.guvensiz.aciklama_metin_uzunluk = aciklama_metin_uz;
    d->veri.guvensiz.blok = blok;
    return d;
}

/* === satıriçi_asm (C5 inline assembly) ===
 * satirici_asm = "satıriçi_asm" "{" clause* "}"
 * clause = "mimari" ":" tanimlayici
 *        | "şablon" ":" (metin | ham_metin)
 *        | "çevrim" ":" tam_literal
 *        | "çıktı"  "(" metin "," "&" ["değişken"] tanimlayici ")"
 *        | "girdi"  "(" metin "," ifade ")"
 *        | "bozulan" "(" metin ")"
 * Clause adlari contextual identifier (keyword degil); ';' ayraci yok —
 * her clause bilinen bir adla basladigi icin gramer belirsizlik icermez.
 * Kisit degerleri ham LLVM/GCC string olarak saklanir. */

/* Token icerigini metin literalinden cikar: "..." veya r#"..."#.
 * 1 = basarili (bas/uz doldurulur), 0 = metin degil. */
int metin_token_icerik(Token t, const char **bas, int *uz) {
    if (t.tip == TOK_METIN) {
        *bas = t.baslangic + 1;
        *uz = t.uzunluk - 2;
        if (*uz < 0) *uz = 0;
        return 1;
    }
    if (t.tip == TOK_HAM_METIN) {
        /* r + N '#' + '"' ... '"' + N '#' */
        const char *ic = t.baslangic + 1;
        int n_hash = 0;
        while (*ic == '#') { ic++; n_hash++; }
        ic++; /* açılış '"' */
        const char *son = t.baslangic + t.uzunluk - n_hash - 1; /* kapanış '"' */
        *bas = ic;
        *uz = (int)(son - ic);
        if (*uz < 0) *uz = 0;
        return 1;
    }
    return 0;
}

static int clause_es(Token t, const char *ad) {
    int uz = (int)strlen(ad);
    return t.tip == TOK_TANIMLAYICI && t.uzunluk == uz &&
           memcmp(t.baslangic, ad, (size_t)uz) == 0;
}

/* "ad" ":" metin_clause yardimcisi: kisit metnini oku, arena'ya kopyala. */
static int asm_kisit_oku(Parser *p, const char **kisit, int *kisit_uz) {
    Token mt = parser_simdiki(p);
    const char *bas; int uz;
    if (!metin_token_icerik(mt, &bas, &uz)) {
        parser_hata(p, mt, "P263",
                    "kisit icin metin literali bekleniyor", NULL);
        return 0;
    }
    parser_ilerle(p);
    *kisit = ast_string_kopyala(p->arena, bas, uz);
    *kisit_uz = uz;
    return 1;
}

static Dugum *parse_satirici_asm(Parser *p) {
    Token asm_tok = parser_simdiki(p);
    parser_ilerle(p);

    parser_bekle(p, TOK_SOL_SUSLU, "P260",
                 "satirici_asm govdesi icin '{' bekleniyor");

    const char *mimari = NULL;  int mimari_uz = 0;
    const char *sablon = NULL;  int sablon_uz = 0;
    int64_t cevrim = -1;

    /* Toplama listeleri — cesit deseni: string'ler gecici Dugum'lere
     * sarilir (METIN/TANIMLAYICI), sonda paralel dizilere kopyalanir. */
    Liste cikti_k, cikti_a, cikti_h, girdi_k, girdi_e, bozulan_k;
    liste_baslat(&cikti_k); liste_baslat(&cikti_a); liste_baslat(&cikti_h);
    liste_baslat(&girdi_k); liste_baslat(&girdi_e);
    liste_baslat(&bozulan_k);

    while (!parser_eslesir(p, TOK_SAG_SUSLU) &&
           !parser_eslesir(p, TOK_DOSYA_SONU)) {
        Token c = parser_simdiki(p);

        if (clause_es(c, "mimari")) {
            parser_ilerle(p);
            parser_bekle(p, TOK_IKI_NOKTA, "P262", "':' bekleniyor");
            Token ad = parser_bekle(p, TOK_TANIMLAYICI, "P261",
                                    "mimari adi bekleniyor (x86_64/arm64)");
            if (ad.tip == TOK_TANIMLAYICI) {
                mimari = ast_string_kopyala(p->arena,
                                            ad.baslangic, ad.uzunluk);
                mimari_uz = ad.uzunluk;
            }
        } else if (clause_es(c, "\xc5\x9f" "ablon")) {
            parser_ilerle(p);
            parser_bekle(p, TOK_IKI_NOKTA, "P262", "':' bekleniyor");
            Token mt = parser_simdiki(p);
            const char *bas; int uz;
            if (metin_token_icerik(mt, &bas, &uz)) {
                parser_ilerle(p);
                sablon = ast_string_kopyala(p->arena, bas, uz);
                sablon_uz = uz;
            } else {
                parser_hata(p, mt, "P263",
                    "sablon icin metin literali bekleniyor (r#\"...\"# onerilir)",
                    NULL);
                parser_ilerle(p);
            }
        } else if (clause_es(c, "\xc3\xa7" "evrim")) {
            parser_ilerle(p);
            parser_bekle(p, TOK_IKI_NOKTA, "P262", "':' bekleniyor");
            Dugum *cv = parse_ifade(p);
            if (cv && cv->tip == DUGUM_TAM && cv->veri.tam.deger >= 0) {
                cevrim = cv->veri.tam.deger;
            } else {
                parser_hata(p, c, "P268",
                    "cevrim icin negatif olmayan tam sayi literali bekleniyor",
                    NULL);
            }
        } else if (clause_es(c, "\xc3\xa7\xc4\xb1kt\xc4\xb1")) {
            parser_ilerle(p);
            parser_bekle(p, TOK_SOL_PAREN, "P264", "'(' bekleniyor");
            const char *k; int kuz;
            if (!asm_kisit_oku(p, &k, &kuz)) { parser_panik_sync(p); continue; }
            parser_bekle(p, TOK_VIRGUL, "P264", "',' bekleniyor");
            if (!parser_tuket(p, TOK_VE_BIT)) {
                parser_hata(p, parser_simdiki(p), "P269",
                    "cikti hedefi '&degisken_adi' bekleniyor", NULL);
            }
            parser_tuket(p, TOK_DEGISKEN); /* opsiyonel: &degisken x */
            Token hedef = parser_bekle(p, TOK_TANIMLAYICI, "P269",
                                       "cikti hedef degisken adi bekleniyor");
            /* [D-722] SINIRLI lvalue: `&ad` ardindan `.alan` zinciri. Indeks,
             * cagri, deref YOK — asm ciktisi yalniz adreslenebilir bir alan
             * yuvasina yazar (C3b; genel lvalue ifadesi bilerek kapsam disi). */
            Dugum *hd = NULL;
            if (hedef.tip == TOK_TANIMLAYICI) {
                hd = dugum_tanimlayici(p->arena, hedef.baslangic, hedef.uzunluk,
                                       hedef.satir, hedef.sutun);
                while (hd && parser_simdiki(p).tip == TOK_NOKTA) {
                    Token nt = parser_simdiki(p);
                    parser_ilerle(p);
                    Token at = parser_bekle(p, TOK_TANIMLAYICI, "P269",
                                            "cikti hedefinde alan adi bekleniyor");
                    if (at.tip != TOK_TANIMLAYICI) break;
                    Dugum *e = dugum_olustur(p->arena, DUGUM_ERISIM, nt.satir, nt.sutun);
                    if (!e) { hd = NULL; break; }
                    e->veri.erisim.nesne = hd;
                    e->veri.erisim.alan = ast_string_kopyala(p->arena, at.baslangic, at.uzunluk);
                    e->veri.erisim.alan_uzunluk = at.uzunluk;
                    hd = e;
                }
            }
            parser_bekle(p, TOK_SAG_PAREN, "P264", "')' bekleniyor");
            if (hedef.tip == TOK_TANIMLAYICI && hd) {
                Dugum *kd = dugum_metin(p->arena, k, kuz, c.satir, c.sutun);
                Dugum *ad = dugum_tanimlayici(p->arena, hedef.baslangic,
                                              hedef.uzunluk,
                                              hedef.satir, hedef.sutun);
                if (kd && ad) {
                    liste_ekle(&cikti_k, p->arena, kd);
                    liste_ekle(&cikti_a, p->arena, ad);
                    liste_ekle(&cikti_h, p->arena, hd);
                }
            }
        } else if (clause_es(c, "girdi")) {
            parser_ilerle(p);
            parser_bekle(p, TOK_SOL_PAREN, "P264", "'(' bekleniyor");
            const char *k; int kuz;
            if (!asm_kisit_oku(p, &k, &kuz)) { parser_panik_sync(p); continue; }
            parser_bekle(p, TOK_VIRGUL, "P264", "',' bekleniyor");
            Dugum *e = parse_ifade(p);
            parser_bekle(p, TOK_SAG_PAREN, "P264", "')' bekleniyor");
            if (e) {
                Dugum *kd = dugum_metin(p->arena, k, kuz, c.satir, c.sutun);
                if (kd) {
                    liste_ekle(&girdi_k, p->arena, kd);
                    liste_ekle(&girdi_e, p->arena, e);
                }
            }
        } else if (clause_es(c, "bozulan")) {
            parser_ilerle(p);
            parser_bekle(p, TOK_SOL_PAREN, "P264", "'(' bekleniyor");
            const char *k; int kuz;
            if (!asm_kisit_oku(p, &k, &kuz)) { parser_panik_sync(p); continue; }
            parser_bekle(p, TOK_SAG_PAREN, "P264", "')' bekleniyor");
            Dugum *kd = dugum_metin(p->arena, k, kuz, c.satir, c.sutun);
            if (kd) liste_ekle(&bozulan_k, p->arena, kd);
        } else {
            parser_hata(p, c, "P261",
                "bilinmeyen satirici_asm clause'u "
                "(mimari/sablon/cikti/girdi/bozulan/cevrim)", NULL);
            parser_ilerle(p);
        }
        if (p->hata_sayisi >= PARSER_MAX_HATA) break;
    }
    parser_bekle(p, TOK_SAG_SUSLU, "P260",
                 "satirici_asm sonunda '}' bekleniyor");

    /* Zorunlu clause kontrolleri */
    if (!mimari) {
        parser_hata(p, asm_tok, "P266",
            "satirici_asm 'mimari:' clause'u zorunlu (arch-tag)", NULL);
    }
    if (!sablon) {
        parser_hata(p, asm_tok, "P267",
            "satirici_asm 'sablon:' clause'u zorunlu", NULL);
    }

    Dugum *d = dugum_olustur(p->arena, DUGUM_SATIRICI_ASM,
                             asm_tok.satir, asm_tok.sutun);
    if (!d) return NULL;
    d->veri.satirici_asm.mimari = mimari;
    d->veri.satirici_asm.mimari_uz = mimari_uz;
    d->veri.satirici_asm.sablon = sablon;
    d->veri.satirici_asm.sablon_uz = sablon_uz;
    d->veri.satirici_asm.cevrim = cevrim;

    /* Gecici Dugum listelerini paralel dizilere ac */
    Dugum **ck = liste_array_yap(&cikti_k, p->arena);
    Dugum **ca = liste_array_yap(&cikti_a, p->arena);
    Dugum **ch = liste_array_yap(&cikti_h, p->arena);   /* [D-722] */
    int n_out = cikti_k.sayi;
    int kap = n_out > 0 ? n_out : 1;
    char **o_kisit = (char **)arena_ayir(p->arena, sizeof(char *) * (size_t)kap);
    int *o_kuz = (int *)arena_ayir(p->arena, sizeof(int) * (size_t)kap);
    char **o_ad = (char **)arena_ayir(p->arena, sizeof(char *) * (size_t)kap);
    int *o_auz = (int *)arena_ayir(p->arena, sizeof(int) * (size_t)kap);
    for (int i = 0; i < n_out; i++) {
        o_kisit[i] = (char *)ck[i]->veri.metin_lit.metin;
        o_kuz[i] = ck[i]->veri.metin_lit.uzunluk;
        o_ad[i] = (char *)ca[i]->veri.tanimlayici.metin;
        o_auz[i] = ca[i]->veri.tanimlayici.uzunluk;
    }
    d->veri.satirici_asm.cikti_kisitlar = o_kisit;
    d->veri.satirici_asm.cikti_kisit_uzlar = o_kuz;
    d->veri.satirici_asm.cikti_adlar = o_ad;
    d->veri.satirici_asm.cikti_ad_uzlar = o_auz;
    d->veri.satirici_asm.cikti_hedefler = ch;   /* [D-722] */
    d->veri.satirici_asm.cikti_sayi = n_out;

    Dugum **gk = liste_array_yap(&girdi_k, p->arena);
    int n_in = girdi_k.sayi;
    kap = n_in > 0 ? n_in : 1;
    char **i_kisit = (char **)arena_ayir(p->arena, sizeof(char *) * (size_t)kap);
    int *i_kuz = (int *)arena_ayir(p->arena, sizeof(int) * (size_t)kap);
    for (int i = 0; i < n_in; i++) {
        i_kisit[i] = (char *)gk[i]->veri.metin_lit.metin;
        i_kuz[i] = gk[i]->veri.metin_lit.uzunluk;
    }
    d->veri.satirici_asm.girdi_kisitlar = i_kisit;
    d->veri.satirici_asm.girdi_kisit_uzlar = i_kuz;
    d->veri.satirici_asm.girdi_ifadeler = liste_array_yap(&girdi_e, p->arena);
    d->veri.satirici_asm.girdi_sayi = n_in;

    Dugum **bk = liste_array_yap(&bozulan_k, p->arena);
    int n_clb = bozulan_k.sayi;
    kap = n_clb > 0 ? n_clb : 1;
    char **b_kisit = (char **)arena_ayir(p->arena, sizeof(char *) * (size_t)kap);
    int *b_kuz = (int *)arena_ayir(p->arena, sizeof(int) * (size_t)kap);
    for (int i = 0; i < n_clb; i++) {
        b_kisit[i] = (char *)bk[i]->veri.metin_lit.metin;
        b_kuz[i] = bk[i]->veri.metin_lit.uzunluk;
    }
    d->veri.satirici_asm.bozulanlar = b_kisit;
    d->veri.satirici_asm.bozulan_uzlar = b_kuz;
    d->veri.satirici_asm.bozulan_sayi = n_clb;

    return d;
}

/* === Program (top-level) === */

Dugum *parser_calistir(Parser *p) {
    Liste uyeler;
    liste_baslat(&uyeler);

    int baslangic_satir = p->simdiki.satir;
    int baslangic_sutun = p->simdiki.sutun;
    /* [G48] Bu dosyadan olusan her dugum kaynagini tasir; bitince damga KALKAR
     * (sonradan olusan sentetik dugumler NULL → tani denetleyicinin dosyasiyla). */
    ast_kaynak_ayarla(p->dosya_adi, p->kaynak);

    while (!parser_eslesir(p, TOK_DOSYA_SONU)) {
        Token once = parser_simdiki(p);
        Dugum *uye = parse_ust_oge(p);
        if (uye) liste_ekle(&uyeler, p->arena, uye);
        /* Sonsuz dongu korumasi */
        if (parser_simdiki(p).baslangic == once.baslangic &&
            !parser_eslesir(p, TOK_DOSYA_SONU)) {
            parser_ilerle(p);
        }
        if (p->hata_sayisi >= PARSER_MAX_HATA) break;
    }

    Dugum *prog = dugum_program(p->arena,
                         liste_array_yap(&uyeler, p->arena),
                         uyeler.sayi,
                         baslangic_satir, baslangic_sutun);
    ast_kaynak_ayarla(NULL, NULL);
    return prog;
}
