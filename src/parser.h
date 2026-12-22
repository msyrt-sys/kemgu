#ifndef KEMGU_PARSER_H
#define KEMGU_PARSER_H

#include "lexer.h"
#include "ast.h"
#include "arena.h"

/*
 * KEMGU Parser
 * ============
 *
 * Hibrit parser:
 *   - Recursive descent: ust duzey, tanimlar, deyimler (parser.c)
 *   - Pratt: ifadeler (ifade.c)
 *
 * Hata kurtarma: panik mod sync points (`;`, `}`, ust duzey keyword'leri).
 * Maksimum hata: PARSER_MAX_HATA — bunu asinca parser durur.
 *
 * Tum tahsisler arena'dan (parse-zamani linked list -> arena'da array kopya).
 */

#define PARSER_MAX_HATA 100

/* Ayni pozisyonda ayni hata kodu N+1 kez tekrarlandiginda parser durur.
 * Random token streams (fuzzer) panik mod sync sonrasi keyword'e
 * takildiginda parser_panik_sync token tuketmiyor -> sonsuz loop.
 * Bu sabit, ayni hatanin tekrar esigini belirler. */
#define PARSER_MAX_AYNI_HATA 3

typedef struct Parser {
    Lexer *lexer;
    Token simdiki;            /* henuz tuketilmemis token */
    Token sonraki;            /* 2-token lookahead (lazy) */
    int sonraki_var;          /* sonraki dolu mu */
    Arena *arena;
    int hata_sayisi;
    const char *dosya_adi;
    const char *kaynak;
    /* Tanimlayici sonrasi '{' yapi_olusturma olarak yorumlanir mi?
     * Default: 1 (evet). Kondisyonel ifadelerde (eger/iken/icin/esles
     * sonrasi) 0'a cekilir, cunku '{' blok basini gosterir. */
    int yapi_olusturma_izni;

    /* Ayni-pozisyon-ayni-kod tekrar izleme (sonsuz loop koruma) */
    int son_hata_satir;
    int son_hata_sutun;
    const char *son_hata_kod;
    int son_hata_tekrar;
    /* [D-822] D7e2: arayüzden üretilmiş İMZA KAYNAĞI — üst düzey işlev gövdesiz
     * (`;`) olabilir (`imza_yeterli` yolu). Yalnız yükleyici kurar; kullanıcı
     * kaynağında gövdesiz bildirim hâlâ P017 (dil yüzeyi değişmedi, K1). */
    int ust_imza;
} Parser;

/* === Public API === */

void parser_baslat(Parser *p, Lexer *l, Arena *a,
                   const char *dosya_adi, const char *kaynak);

/* DUGUM_PROGRAM doner. Hata olsa bile gecerli AST doner.
 * Hata sayisi icin p->hata_sayisi'na bak. */
Dugum *parser_calistir(Parser *p);

/* === Token akisi yardimcilari (parser.c, ifade.c paylasir) === */

Token parser_simdiki(const Parser *p);
Token parser_onizle(Parser *p);          /* 2-token lookahead */
void  parser_ilerle(Parser *p);
int   parser_eslesir(const Parser *p, TokenTipi t);
int   parser_tuket(Parser *p, TokenTipi t);
Token parser_bekle(Parser *p, TokenTipi t,
                   const char *kod, const char *mesaj);

void parser_hata(Parser *p, Token tok,
                 const char *kod, const char *mesaj, const char *ipucu);
void parser_panik_sync(Parser *p);

/* === Ifade ve tip parser (ifade.c'de implement) === */

/* Dizge/ham dizge sozcugunun icerigi (ayraclar haric). 1 = metin sozcugu. */
int metin_token_icerik(Token t, const char **bas, int *uz);
Dugum *parse_ifade(Parser *p);    /* Pratt parser - ADIM 9'da tam */
Dugum *parse_tip(Parser *p);      /* tip context — ADIM 10'da karmasik tipler */

/* === Cocuk listesi yardimcisi (parser.c, ifade.c paylasir) ===
 * Parse-zamani linked list — sonra arena'da array kopyalanir. */

typedef struct DugumLink {
    Dugum *dugum;
    struct DugumLink *sonraki;
} DugumLink;

typedef struct Liste {
    DugumLink *bas;
    DugumLink *son;
    int sayi;
} Liste;

void   liste_baslat(Liste *l);
void   liste_ekle(Liste *l, Arena *a, Dugum *d);
Dugum **liste_array_yap(const Liste *l, Arena *a);

/* === Yardimci parse fonksiyonlari (parser.c'de, ifade.c paylasir) === */

Dugum *parse_blok(Parser *p);          /* lambda govdesi icin */
Dugum *parse_parametre(Parser *p);     /* lambda parametresi icin */

/* Generic kapanisi olarak '>' beklenirken, eger '>>' (TOK_SAGA_KAYDIR)
 * varsa onu iki ayri '>' tokenina boler. C++'taki klasik <T<U>> sorunu. */
void parser_buyuk_ayir(Parser *p);

#endif /* KEMGU_PARSER_H */
