// Kitaplığı düz C'yle (duz.c) ve istenirse eski sürümüyle karşılaştırır, süre ölçer.
//   kos vektor yeni.so            RFC 7748, 8032, 8439 vektörleri ve ret örnekleri
//   kos esle ADET TOHUM yeni.so [eski.so]
//   kos sure yeni.so [eski.so]
#ifdef _WIN32
#include <windows.h>
#define dlopen(y, b) ((void *)LoadLibraryA(y))
#define dlsym(h, a) ((void *)GetProcAddress((HMODULE)(h), a))
#define dlerror() "kitaplık yüklenemedi"
#else
#include <dlfcn.h>
#endif
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include "duz.c"

typedef struct { void *v; int32_t n, kap, en; void *b; } D;
typedef struct {
    void *(*ac)(void); void (*kapat)(void *); D *(*yeni)(void *, int32_t);
    D *(*x)(void *, D *, D *), *(*acik)(void *, D *), *(*imzala)(void *, D *, D *), *(*ozet)(void *, D *), *(*poly)(void *, D *, D *);
    int32_t (*dogrula)(void *, D *, D *, D *), (*akis)(void *, D *, D *, w32, D *, D *);
    int32_t (*kapa)(void *, D *, D *, D *, D *, D *, D *), (*coz)(void *, D *, D *, D *, D *, D *, D *);
    int32_t (*kapa32)(void *, D *, D *, D *, int32_t, D *, int32_t, D *, D *), (*coz32)(void *, D *, D *, D *, int32_t, D *, int32_t, D *, D *);
} K;
static void *al(void *h, const char *ad) { void *p = dlsym(h, ad); if (!p) { fprintf(stderr, "simge yok: %s\n", ad); exit(2); } return p; }
static K yukle(const char *yol) {
    void *h = dlopen(yol, RTLD_NOW | RTLD_LOCAL);
    if (!h) { fprintf(stderr, "%s\n", dlerror()); exit(2); }
    K k;
#define AL(alan, ad) *(void **)&k.alan = al(h, ad)
    AL(ac, "kdl_bolge_olustur"); AL(kapat, "kdl_bolge_serbest"); AL(yeni, "kdl_dizi_olustur");
    AL(x, "s_x25519"); AL(acik, "s_acik"); AL(imzala, "s_imzala"); AL(ozet, "s_ozet"); AL(poly, "s_poly");
    AL(dogrula, "s_dogrula"); AL(akis, "s_akis"); AL(kapa, "s_kapat"); AL(coz, "s_ac"); AL(kapa32, "s_kapat32"); AL(coz32, "s_ac32");
    return k;
}
static D dizi(const void *v, int n, int en) { D d = { (void *)v, n, n, en, NULL }; return d; }
#define B(v, n) (&(D[]){ dizi(v, n, 1) }[0])
#define W(v, n) (&(D[]){ dizi(v, n, 4) }[0])
static int kirmizi;
static void bak(int tamam, const char *ad, long i) {
    if (!tamam) { printf("KIRMIZI %s (%ld)\n", ad, i); if (++kirmizi > 20) exit(1); }
}
static int ayni(const D *d, const void *v, int n) { return d->n * d->en == n && !memcmp(d->v, v, (size_t)n); }
static u durum = 88172645463325252ULL;
static u rs(void) { durum ^= durum << 13; durum ^= durum >> 7; durum ^= durum << 17; return durum; }
// Üçte bir düzgün, kalanı 00/ff öbekli: eldenin uzun yayıldığı girdiler sık çıksın.
static void doldur(b8 *p, int n) {
    int t = (int)(rs() % 3);
    for (int i = 0; i < n; i++) p[i] = t == 0 ? (b8)rs() : t == 1 ? (b8)(rs() & 1 ? 255 : 0) : (b8)(rs() % 16 ? 255 : rs());
}
static int hex(b8 *o, const char *s) { int n = 0; unsigned v; for (; *s; s += 2) { sscanf(s, "%2x", &v); o[n++] = (b8)v; } return n; }

static const char *IMZA[][4] = {   // RFC 8032 §7.1: tohum, açık anahtar, ileti, imza
  {"9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60","d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a","",
   "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b"},
  {"4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb","3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c","72",
   "92a009a9f0d4cab8720e820b5f642540a2b27b5416503f8fb3762223ebdb69da085ac1e43e15996e458f3613d0f11d8c387b2eaeb4302aeeb00d291612bb0c00"},
  {"c5aa8df43f9f837bedb7442f31dcb7b166d38535076f094b85ce3a2e0b4458f7","fc51cd8e6218a1a38da47ed00230f0580816ed13ba3303ac5deb911548908025","af82",
   "6291d657deec24024827e69c3abe01a30ce548a284743a445e3680d7db5ac3ac18ff9b538d16f290ae67f760984dc6594a7c15e9716ed28dc027beceea1ec40a"},
};
static const char *X[][3] = {      // RFC 7748 §5.2 ve §6.1: skaler, u, sonuç
  {"a546e36bf0527c9d3b16154b82465edd62144c0ac1fc5a18506a2244ba449ac4","e6db6867583030db3594c1a424b15f7c726624ec26b3353b10a903a6d0ab1c4c",
   "c3da55379de9c6908e94ea4df28d084f32eccf03491c71f754b4075577a28552"},
  {"4b66e9d4d1b4673c5ad22691957d6af5c11b6421e0ea01d42ca4169e7918ba0d","e5210f12786811d3f4b7959d0538ae2c31dbe7106fc03c3efc4cd549c715a493",
   "95cbde9476e8907d7aade45cb4b873f88b595a68799fa152e6f8f7647aac7957"},
  {"77076d0a7318a57d3c16c17251b26645df4c2f87ebc0992ab177fba51db92c2a","de9edb7d7b7dc1b4d35b61c2ece435373f8343c85b78674dadfc7e146f882b4f",
   "4a5d9d5ba4ce2de1728e3bf480350f25e07e21c947d19e3376f09b3c1e161742"},
};
// Düşük mertebeli noktaların kodları (kanonik olmayanlar dâhil). İşaret biti ayrıca denenir.
static const char *DUSUK[] = {
  "0000000000000000000000000000000000000000000000000000000000000000","0100000000000000000000000000000000000000000000000000000000000000",
  "26e8958fc2b227b045c3f489f2ef98f0d5dfac05d3c63339b13802886d53fc05","c7176a703d4dd84fba3c0b760d10670f2a2053fa2c39ccc64ec7fd7792ac037a",
  "ecffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff7f","edffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff7f",
  "eeffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff7f",
};
static const char *DUSUK_U[] = {
  "0000000000000000000000000000000000000000000000000000000000000000","0100000000000000000000000000000000000000000000000000000000000000",
  "e0eb7a7c3b41b8ae1656e3faf19fc46ada098deb9c32b1fd866205165f49b800","5f9c95bca3508c24b1d0b1559c83ef5b04445cc4581c8e86d8224eddd09f1157",
  "ecffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff7f","edffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff7f",
  "eeffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff7f",
};
#include "karisik.inc"

static void vektor(K *k) {
    void *b = k->ac();
    b8 t[64], a[64], m[256], im[64], z[64];
    for (int i = 0; i < 3; i++) {
        int n = hex(m, IMZA[i][2]); hex(t, IMZA[i][0]); hex(a, IMZA[i][1]); hex(im, IMZA[i][3]);
        bak(ayni(k->acik(b, B(t, 32)), a, 32), "8032 açık anahtar", i);
        bak(ayni(k->imzala(b, B(t, 32), B(m, n)), im, 64), "8032 imza", i);
        bak(k->dogrula(b, B(a, 32), B(m, n), B(im, 64)) == 1, "8032 doğrulama", i);
        for (int j = 0; j < 64; j++) { memcpy(z, im, 64); z[j] ^= 1; bak(!k->dogrula(b, B(a, 32), B(m, n), B(z, 64)), "bozuk imza", j); }
        for (int j = 0; j < 32; j++) { memcpy(z, a, 32); z[j] ^= 4; bak(!k->dogrula(b, B(z, 32), B(m, n), B(im, 64)), "bozuk anahtar", j); }
        // S + L: denklem sağlanır, kanonik değildir.
        static const u L[4] = { 0x5812631a5cf5d3edULL, 0x14def9dea2f79cd6ULL, 0, 0x1000000000000000ULL };
        memcpy(z, im, 64); __uint128_t c = 0;
        for (int j = 0; j < 4; j++) { u s; memcpy(&s, z + 32 + 8 * j, 8); c += (__uint128_t)s + L[j]; s = (u)c; memcpy(z + 32 + 8 * j, &s, 8); c >>= 64; }
        bak(!k->dogrula(b, B(a, 32), B(m, n), B(z, 64)), "S + L", i);
        bak(!k->dogrula(b, B(a, 31), B(m, n), B(im, 64)) && !k->dogrula(b, B(a, 32), B(m, n), B(im, 63)), "boy", i);
    }
    // Düşük mertebeli anahtar: R = S·B seçilince [k]A = 0 olan k'de denklem sağlanır; anahtar yine reddedilmeli.
    for (int i = 0; i < 7; i++) for (int g = 0; g < 2; g++) {
        hex(a, DUSUK[i]); a[31] |= (b8)(g << 7);
        for (int j = 0; j < 40; j++) {
            m[0] = (b8)j; memset(im, 0, 64); im[0] = 1;   // S = 0, R = birim
            bak(!k->dogrula(b, B(a, 32), B(m, 1), B(im, 64)) && !duz_dogrula(im, a, m, 1), "düşük mertebeli anahtar", i);
        }
    }
    // Karışık mertebeli anahtar A + T; k ≡ 0 (mod 8) olduğundan denklem sağlanır, yalnız [L]A denetimi yakalar.
    for (unsigned i = 0; i < sizeof KARISIK / sizeof KARISIK[0]; i++) {
        hex(a, KARISIK[i][0]); int n = hex(m, KARISIK[i][1]); hex(im, KARISIK[i][2]);
        bak(!k->dogrula(b, B(a, 32), B(m, n), B(im, 64)), "karışık mertebeli anahtar", i);
        hex(a, KARISIK[i][3]);
        bak(k->dogrula(b, B(a, 32), B(m, n), B(im, 64)) == (int)(KARISIK[i][4][0] - '0'), "aynı imza, temiz anahtar", i);
    }
    for (int i = 0; i < 3; i++) {
        hex(t, X[i][0]); hex(a, X[i][1]); hex(z, X[i][2]);
        bak(ayni(k->x(b, B(t, 32), B(a, 32)), z, 32), "7748", i);
    }
    memset(t, 0, 32); t[0] = 9; memcpy(a, t, 32);          // §5.2 yinelemesi
    for (int i = 1; i <= 1000; i++) {
        D *r = k->x(b, B(t, 32), B(a, 32)); memcpy(a, t, 32); memcpy(t, r->v, 32);
        if (i == 1) { hex(z, "422c8e7a6227d7bca1350b3e2bb7279f7897b87bb6854b783c60e80311ae3079"); bak(!memcmp(t, z, 32), "7748 yineleme", 1); }
    }
    hex(z, "684cf59ba83309552800ef566f2f4d3c1c3887c49360e3875f2eb94d99532c51"); bak(!memcmp(t, z, 32), "7748 yineleme", 1000);
    for (int i = 0; i < 7; i++) { hex(a, DUSUK_U[i]); bak(k->x(b, B(t, 32), B(a, 32))->n == 0, "sıfır ortak sır", i); }
    bak(k->x(b, B(t, 31), B(a, 32))->n == 0, "x25519 boyu", 0);
    // RFC 8439 §2.8.2
    w32 anahtar[8], tek[3] = { 0x00000007, 0x43424140, 0x47464544 }, e[4];
    for (int i = 0; i < 32; i++) ((b8 *)anahtar)[i] = (b8)(0x80 + i);
    const char *metin = "Ladies and Gentlemen of the class of '99: If I could offer you only one tip for the future, sunscreen would be it.";
    b8 sifre[114], beklenen[114], aad[12], geri[114];
    hex(beklenen, "d31a8d34648e60db7b86afbc53ef7ec2a4aded51296e08fea9e2b5a736ee62d63dbea45e8ca9671282fafb69da92728b1a71de0a9e060b2905d6a5b67ecd3b36"
        "92ddbd7f2d778b8c9803aee328091b58fab324e4fad675945585808b4831d7bc3ff4def08e4b7a9de576d26586cec64b6116");
    hex(aad, "50515253c0c1c2c3c4c5c6c7"); hex(z, "1ae10b594f09e26a7e902ecbd0600691");
    bak(k->kapa(b, W(anahtar, 8), W(tek, 3), B(aad, 12), B(metin, 114), B(sifre, 114), W(e, 4)) == 0 && !memcmp(sifre, beklenen, 114) && !memcmp(e, z, 16),
        "8439 AEAD", 0);
    bak(k->coz(b, W(anahtar, 8), W(tek, 3), B(aad, 12), B(sifre, 114), W(e, 4), B(geri, 114)) == 1 && !memcmp(geri, metin, 114), "8439 açma", 0);
    e[3] ^= 1U << 31; memset(geri, 7, 114);
    bak(k->coz(b, W(anahtar, 8), W(tek, 3), B(aad, 12), B(sifre, 114), W(e, 4), B(geri, 114)) == 0 && geri[0] == 7 && geri[113] == 7, "bozuk etiket", 0);
    // §2.5.2 ve A.3'ün indirgeme sınırları
    static const char *P[][3] = {
      {"85d6be7857556d337f4452fe42d506a80103808afb0db2fd4abff6af4149f51b","43727970746f6772617068696320466f72756d2052657365617263682047726f7570","a8061dc1305136c6c22b8baf0c0127a9"},
      {"0200000000000000000000000000000000000000000000000000000000000000","ffffffffffffffffffffffffffffffff","03000000000000000000000000000000"},
      {"02000000000000000000000000000000ffffffffffffffffffffffffffffffff","02000000000000000000000000000000","03000000000000000000000000000000"},
      {"0100000000000000000000000000000000000000000000000000000000000000","fffffffffffffffffffffffffffffffff0ffffffffffffffffffffffffffffff11000000000000000000000000000000","05000000000000000000000000000000"},
      {"0100000000000000000000000000000000000000000000000000000000000000","fffffffffffffffffffffffffffffffffbfefefefefefefefefefefefefefefe01010101010101010101010101010101","00000000000000000000000000000000"},
      {"0200000000000000000000000000000000000000000000000000000000000000","fdffffffffffffffffffffffffffffff","faffffffffffffffffffffffffffffff"},
    };
    for (int i = 0; i < 6; i++) { hex((b8 *)anahtar, P[i][0]); int n = hex(m, P[i][1]); hex(z, P[i][2]); bak(ayni(k->poly(b, W(anahtar, 8), B(m, n)), z, 16), "8439 Poly1305", i); }
    // Sayaç 2^32'yi aşamaz; son blok geçerlidir.
    static b8 g[4096], c[4096];
    bak(k->akis(b, W(anahtar, 8), W(tek, 3), 0xffffffffU, B(g, 64), B(c, 64)) == 0, "son sayaç", 0);
    bak(k->akis(b, W(anahtar, 8), W(tek, 3), 0xffffffffU, B(g, 65), B(c, 65)) == -1, "sayaç taşması", 0);
    bak(k->akis(b, W(anahtar, 8), W(tek, 3), 0xffffffe0U, B(g, 2048), B(c, 2048)) == 0, "son sayaç, geniş", 0);
    bak(k->akis(b, W(anahtar, 8), W(tek, 3), 0xffffffe0U, B(g, 2049), B(c, 2049)) == -1, "sayaç taşması, geniş", 0);
    k->kapat(b);
}

static void esle(K *k, int kac, long adet) {
    static b8 m[5000], c[5000], c2[5000], g[5000];
    b8 t[32], u8[32], a[32], im[64], z[64], iv[12], e[16];
    for (long i = 0; i < adet; i++) {
        doldur(t, 32); doldur(u8, 32); doldur(iv, 12); int n = (int)(rs() % 200); doldur(m, 5000);
        void *b[2]; for (int s = 0; s < kac; s++) b[s] = k[s].ac();
        duz_acik(a, t); duz_imzala(im, t, m, (u)n); int sifir = duz_x25519(z, t, u8);
        b8 bozuk[64], anahtar[32]; memcpy(bozuk, im, 64); memcpy(anahtar, a, 32);
        switch (rs() % 6) {
        case 0: bozuk[rs() % 64] ^= (b8)(1 << rs() % 8); break;
        case 1: anahtar[rs() % 32] ^= (b8)(1 << rs() % 8); break;
        case 2: doldur(anahtar, 32); break;
        case 3: doldur(bozuk + 32, 32); bozuk[63] &= 31; break;
        case 4: hex(anahtar, DUSUK[rs() % 7]); break;
        default: break;
        }
        int kabul = duz_dogrula(bozuk, anahtar, m, (u)n);
        // Akış: boy 0…4999, kimi yerinde, kimi daha uzun çıktıya.
        int boy = (int)(rs() % 4 ? rs() % 300 : rs() % 5000), an = (int)(rs() % 40), yerinde = (int)(rs() & 1);
        w32 ks[8], ns[3], sayac = (w32)(rs() % 8 ? rs() % 1000 : 0xffffffffU - rs() % 80);
        memcpy(ks, t, 32); memcpy(ns, iv, 12);
        b8 dp[16]; duz_poly(dp, m, (u)boy, t); b8 da[16]; duz_aead(c, da, m, (u)boy, u8, (u)(an > 32 ? 32 : an), t, iv); an = an > 32 ? 32 : an;
        int tasar = (u)sayac + ((u)boy + 63) / 64 > (1ULL << 32);
        static b8 ca[5000]; duz_chacha(ca, m, (u)boy, t, iv, sayac);
        for (int s = 0; s < kac; s++) {
            K *q = &k[s]; void *r = b[s];
            bak(ayni(q->acik(r, B(t, 32)), a, 32), s ? "eski açık anahtar" : "açık anahtar", i);
            bak(ayni(q->imzala(r, B(t, 32), B(m, n)), im, 64), s ? "eski imza" : "imza", i);
            bak(q->dogrula(r, B(anahtar, 32), B(m, n), B(bozuk, 64)) == kabul, s ? "eski doğrulama" : "doğrulama", i);
            D *x = q->x(r, B(t, 32), B(u8, 32)); bak(sifir ? x->n == 0 : ayni(x, z, 32), s ? "eski x25519" : "x25519", i);
            bak(ayni(q->poly(r, W(ks, 8), B(m, boy)), dp, 16), s ? "eski poly" : "poly", i);
            memcpy(g, m, 5000); memset(c2, 9, 5000);
            int rc = q->akis(r, W(ks, 8), W(ns, 3), sayac, B(g, boy), yerinde ? B(g, boy) : B(c2, boy + 5 > 5000 ? 5000 : boy + 5));
            b8 *cik = yerinde ? g : c2;
            bak(rc == (tasar ? -1 : 0), s ? "eski akış dönüşü" : "akış dönüşü", i);
            if (!tasar) bak(!memcmp(cik, ca, (size_t)boy) && (yerinde || boy > 4990 || cik[boy] == 9), s ? "eski akış" : "akış", i);
            else bak(!memcmp(g, m, 5000), "akış ret", i);
            memset(c2, 0, 5000);
            bak(q->kapa(r, W(ks, 8), W(ns, 3), B(u8, an), B(m, boy), B(c2, boy), W(e, 4)) == 0 && !memcmp(c2, c, (size_t)boy) && !memcmp(e, da, 16), s ? "eski kapatma" : "kapatma", i);
            int bz = (int)(rs() & 1); if (bz) e[rs() % 16] ^= (b8)(1 << rs() % 8);
            memset(g, 5, 5000);
            int ac = q->coz(r, W(ks, 8), W(ns, 3), B(u8, an), B(c2, boy), W(e, 4), B(g, boy));
            bak(ac == !bz && (bz ? boy == 0 || (g[0] == 5 && g[boy - 1] == 5) : !memcmp(g, m, (size_t)boy)), s ? "eski açma" : "açma", i);
            int sz = boy / 4; static w32 mw[1250], cw[1250]; w32 aw[8]; memcpy(mw, m, 5000); memcpy(aw, u8, 32);
            b8 dw[5000], de[16]; duz_aead(dw, de, m, (u)(4 * sz), u8, (u)(an / 4 * 4), t, iv);
            bak(q->kapa32(r, W(ks, 8), W(ns, 3), W(aw, 8), an / 4, W(mw, 1250), sz, W(cw, 1250), W(e, 4)) == 0 && !memcmp(cw, dw, (size_t)(4 * sz)) && !memcmp(e, de, 16), "sözcük kapatma", i);
            if (rs() & 1) { e[3] ^= 2; bz = 1; } else bz = 0;
            memset(mw, 3, sizeof mw);
            ac = q->coz32(r, W(ks, 8), W(ns, 3), W(aw, 8), an / 4, W(cw, 1250), sz, W(e, 4), W(mw, 1250));
            bak(ac == !bz && (bz ? ((b8 *)mw)[0] == 3 : !memcmp(mw, m, (size_t)(4 * sz))), "sözcük açma", i);
            // Boy hataları
            bak(q->akis(r, W(ks, 7), W(ns, 3), 0, B(m, 9), B(c2, 9)) == -1 && q->akis(r, W(ks, 8), W(ns, 2), 0, B(m, 9), B(c2, 9)) == -1 &&
                q->akis(r, W(ks, 8), W(ns, 3), 0, B(m, 2000), B(c2, 1999)) == -1, "akış boyu", i);
            bak(q->kapa(r, W(ks, 8), W(ns, 3), B(u8, 0), B(m, 9), B(c2, 8), W(e, 4)) == -1 && q->kapa(r, W(ks, 8), W(ns, 3), B(u8, 0), B(m, 9), B(c2, 9), W(e, 3)) == -1 &&
                !q->coz(r, W(ks, 8), W(ns, 3), B(u8, 0), B(m, 9), W(e, 3), B(c2, 9)) && !q->coz(r, W(ks, 8), W(ns, 3), B(u8, 0), B(m, 9), W(e, 4), B(c2, 8)), "aead boyu", i);
        }
        for (int s = 0; s < kac; s++) k[s].kapat(b[s]);
    }
}

#ifdef _WIN32
static double sn(void) { LARGE_INTEGER t, f; QueryPerformanceCounter(&t); QueryPerformanceFrequency(&f); return (double)t.QuadPart * 1e9 / (double)f.QuadPart; }
#else
static double sn(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return (double)t.tv_sec * 1e9 + (double)t.tv_nsec; }
#endif
static int ck(const void *a, const void *b) { double x = *(const double *)a, y = *(const double *)b; return x < y ? -1 : x > y; }
#ifdef SODIUM
extern int sodium_init(void), crypto_sign_seed_keypair(b8 *, b8 *, const b8 *), crypto_sign_detached(b8 *, u *, const b8 *, u, const b8 *);
extern int crypto_sign_verify_detached(const b8 *, const b8 *, u, const b8 *), crypto_scalarmult(b8 *, const b8 *, const b8 *);
extern int crypto_onetimeauth_poly1305(b8 *, const b8 *, u, const b8 *), crypto_stream_chacha20_ietf_xor_ic(b8 *, const b8 *, u, const b8 *, w32, const b8 *);
extern int crypto_aead_chacha20poly1305_ietf_encrypt_detached(b8 *, b8 *, u *, const b8 *, u, const b8 *, u, const b8 *, const b8 *, const b8 *);
#endif
enum { YENI, ESKI, DUZ, SAGLAYICI };
static b8 tt[32], pk[32], ii[64], iv[12], ee[16], mm[8192], cikan[8192];
static int boylar[] = { 64, 64, 32, 64, 1024, 8192, 1024, 8192, 1024, 8192 };
static const char *adlar[] = { "Ed25519 imza 64 B", "Ed25519 doğrulama 64 B", "X25519", "ChaCha20 64 B", "ChaCha20 1 KiB", "ChaCha20 8 KiB",
    "Poly1305 1 KiB", "Poly1305 8 KiB", "ChaCha20-Poly1305 1 KiB", "ChaCha20-Poly1305 8 KiB" };
static void bir(int is, int kim, K *k, void *r) {
    int n = boylar[is];
    if (kim < DUZ) switch (is) {
        case 0: k->imzala(r, B(tt, 32), B(mm, n)); return;
        case 1: if (!k->dogrula(r, B(pk, 32), B(mm, n), B(ii, 64))) exit(3); return;
        case 2: k->x(r, B(tt, 32), B(pk, 32)); return;
        case 3: case 4: case 5: k->akis(r, W(tt, 8), W(iv, 3), 1, B(mm, n), B(cikan, n)); return;
        case 6: case 7: k->poly(r, W(tt, 8), B(mm, n)); return;
        default: k->kapa(r, W(tt, 8), W(iv, 3), B(mm, 0), B(mm, n), B(cikan, n), W(ee, 4)); return;
    }
    if (kim == DUZ) switch (is) {
        case 0: duz_imzala(cikan, tt, mm, (u)n); return;
        case 1: if (!duz_dogrula(ii, pk, mm, (u)n)) exit(3); return;
        case 2: duz_x25519(cikan, tt, pk); return;
        case 3: case 4: case 5: duz_chacha(cikan, mm, (u)n, tt, iv, 1); return;
        case 6: case 7: duz_poly(ee, mm, (u)n, tt); return;
        default: duz_aead(cikan, ee, mm, (u)n, mm, 0, tt, iv); return;
    }
#ifdef SODIUM
    static b8 sk[64];
    switch (is) {   // imzada açık anahtar da üretilir: genel yüz yalnız tohum alır
        case 0: crypto_sign_seed_keypair(pk, sk, tt); crypto_sign_detached(cikan, 0, mm, (u)n, sk); return;
        case 1: if (crypto_sign_verify_detached(ii, mm, (u)n, pk)) exit(3); return;
        case 2: if (crypto_scalarmult(cikan, tt, pk)) exit(3); return;
        case 3: case 4: case 5: crypto_stream_chacha20_ietf_xor_ic(cikan, mm, (u)n, iv, 1, tt); return;
        case 6: case 7: crypto_onetimeauth_poly1305(ee, mm, (u)n, tt); return;
        default: crypto_aead_chacha20poly1305_ietf_encrypt_detached(cikan, ee, 0, mm, (u)n, 0, 0, 0, iv, tt); return;
    }
#endif
}
static void sure(K *k, int kac) {
    enum { TUR = 15 };
    int kimler[4], nk = 0; kimler[nk++] = YENI; if (kac > 1) kimler[nk++] = ESKI; kimler[nk++] = DUZ;
#ifdef SODIUM
    if (sodium_init() < 0) exit(2);
    kimler[nk++] = SAGLAYICI;
#endif
    doldur(tt, 32); doldur(iv, 12); doldur(mm, 8192); duz_acik(pk, tt); duz_imzala(ii, tt, mm, 64);
    printf("iş\tyeni_ns\teski_ns\tdüz_C_ns\tsağlayıcı_ns\tyeni/düz_%%\tyeni/sağlayıcı_%%\n");
    for (int is = 0; is < 10; is++) {
        if (getenv("KOS_IS") && atoi(getenv("KOS_IS")) != is) continue;   // tek satır (profil için)
        double z[4][TUR], o[4] = { 0 };
        for (int t = 0; t < TUR; t++) for (int j = 0; j < nk; j++) {      // sıra her turda kayar
            int kim = kimler[(j + t) % nk], n = is < 3 ? 40 : 400;
            if (kim == ESKI) n /= 10;
            void *r = kim < DUZ ? k[kim].ac() : NULL;
            bir(is, kim, &k[kim < DUZ ? kim : 0], r);
            double a = sn();
            for (int i = 0; i < n; i++) bir(is, kim, &k[kim < DUZ ? kim : 0], r);
            z[kim][t] = (sn() - a) / n;
            if (r) k[kim].kapat(r);
        }
        for (int j = 0; j < nk; j++) { qsort(z[kimler[j]], TUR, sizeof(double), ck); o[kimler[j]] = z[kimler[j]][TUR / 2]; }
        printf("%s\t%.0f\t%.0f\t%.0f\t%.0f\t%.0f\t%.0f\n", adlar[is], o[0], o[1], o[2], o[3], 100 * o[2] / o[0], 100 * o[3] / o[0]);
    }
}

int main(int n, char **v) {
    K k[2];
    if (n >= 3 && !strcmp(v[1], "vektor")) { k[0] = yukle(v[2]); vektor(k); }
    else if (n >= 5 && !strcmp(v[1], "esle")) {
        int kac = n - 4; for (int i = 0; i < kac && i < 2; i++) k[i] = yukle(v[4 + i]);
        durum ^= (u)atol(v[3]) * 0x9e3779b97f4a7c15ULL; esle(k, kac, atol(v[2])); printf("%s rastgele örnek, %d sürüm\n", v[2], kac);
    }
    else if (n >= 3 && !strcmp(v[1], "sure")) { for (int i = 2; i < n && i < 4; i++) k[i - 2] = yukle(v[i]); sure(k, n - 2); }
    else return 2;
    puts(kirmizi ? "KIRMIZI" : "yeşil");
    return kirmizi != 0;
}
