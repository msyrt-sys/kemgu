// Konuk birimini konakta koşturur. `k_` ile başlayanlar kem_heap.kem'in kendi malloc/memcpy/memset/memmove'udur.
#define _GNU_SOURCE
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>

extern void kem_heap_kur(int64_t, int64_t), kem_bolge_yedek_ac(void);
extern int64_t yigin_ucu(void), yuva_oku(void);
extern void esik_koy(int64_t);
extern void *k_memcpy(void *, const void *, int64_t), *k_memmove(void *, const void *, int64_t), *k_memset(void *, int32_t, int64_t);
extern int32_t kdl_metin_uzunluk(const char *);
extern int8_t kdl_metin_bayt(const char *, int32_t);
extern void yuva_koy(int64_t);
extern void *kdl_bolge_ayir_dene(void *, int64_t), *kdl_bolge_olustur(void), *kdl_bolge_ayir(void *, int64_t);
extern void kdl_bolge_serbest(void *);
extern int64_t sizan(void *, int32_t), sinir(void *, int32_t, int32_t), kapali(void *, int32_t);
extern uint64_t ust_yari(void *, uint64_t, uint64_t);
extern int32_t birikim(void *, int32_t), iki_birikim(void *, int32_t), cok_parca(void *);

void kdl_mimari_dizi_oob(int32_t i, int32_t n) { printf("dizi sinir ihlali (i=%d, boyut=%d)\n", i, n); exit(134); }
void kem_uart_bayt(int32_t b) { putchar(b); if (b == 10) exit(134); }

static _Alignas(4096) char h[4 << 20];
#define OL(k) do { if (!(k)) { printf("YANLIS satir %d: %s\n", __LINE__, #k); return 1; } } while (0)

static int bellek(void) {
    long s = sysconf(_SC_PAGESIZE);
    char *m = mmap(0, (size_t)(3 * s), PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    OL(m != MAP_FAILED);
    OL(!mprotect(m, (size_t)s, PROT_NONE) && !mprotect(m + 2 * s, (size_t)s, PROT_NONE));
    unsigned char *o = (unsigned char *)m + s, hedef[256];
    // Kaynak sayfanın iki ucuna dayanır: istenenin dışındaki sözcük okunursa süreç SIGSEGV alır.
    for (int uc = 0; uc < 2; uc++) for (int ka = 0; ka < 8; ka++) for (int he = 0; he < 8; he++) for (int n = 0; n <= 100; n++) {
        unsigned char *k = uc ? o + s - n - ka : o + ka;
        for (int i = 0; i < n; i++) k[i] = (unsigned char)(i * 37 + ka + 1);
        memset(hedef, 0xEE, sizeof hedef);
        k_memcpy(hedef + 16 + he, k, n);
        OL(!memcmp(hedef + 16 + he, k, (size_t)n));
        for (int i = 0; i < 16 + he; i++) OL(hedef[i] == 0xEE);
        for (int i = 16 + he + n; i < 256; i++) OL(hedef[i] == 0xEE);
    }
    // memmove iki yönde örtüşür, memset komşu bayta değmez; ikisi de sayfa ucunda.
    static unsigned char model[400];
    for (int n = 0; n <= 140; n++) for (int bas = 0; bas < 8; bas++) for (int kay = -72; kay <= 72; kay++) {
        unsigned char *k = o + s - 72 - n - bas, *h2 = k + kay;
        unsigned char *t = k - 80;
        long boy = o + s - t;
        for (long i = 0; i < boy; i++) model[i] = t[i] = (unsigned char)(i * 29 + n);
        memmove(model + (h2 - t), model + (k - t), (size_t)n);
        OL(k_memmove(h2, k, n) == h2);
        OL(!memcmp(t, model, (size_t)boy));
        if (kay) continue;
        memset(model + (k - t), bas * 40, (size_t)n);
        OL(k_memset(k, bas * 40, n) == k);
        OL(!memcmp(t, model, (size_t)boy));
    }
    for (int n = 0; n <= 70; n++) for (int ka = 0; ka < 9; ka++) for (int ek = 0; ek < 2; ek++) {
        char *k = ek ? (char *)o + ka : (char *)o + s - n - 1;
        memset(o, 0xC3, (size_t)s);   // NUL'dan sonrası dolu; yüksek bitli bayt ve 0x01 yanlış alarm biçimleri
        for (int i = 0; i < n; i++) k[i] = (char)(i % 3 ? 0xC4 : 1);
        k[n] = 0;
        OL(kdl_metin_uzunluk(k) == n);
        for (int i = 0; i < n; i++) OL(kdl_metin_bayt(k, i) == (int8_t)k[i]);
        OL(kdl_metin_bayt(k, n) == 0 && kdl_metin_bayt(k, -1) == 0);
        if (n) OL(kdl_metin_bayt(k, n + 1) == 0 && kdl_metin_bayt(k, n + 500) == 0);
    }
    return 0;
}
static int yuva(void) {
    kem_bolge_yedek_ac();
    kdl_bolge_serbest(kdl_bolge_olustur());
    int64_t b = yigin_ucu();
    for (int i = 0; i < 1000; i++) {
        void *x = kdl_bolge_olustur(), *y = kdl_bolge_olustur();
        OL(x != y);
        char *p = kdl_bolge_ayir(x, 100), *q = kdl_bolge_ayir(y, 100);
        k_memset(p, 1, 100); k_memset(q, 2, 100);
        OL(p[99] == 1 && q[0] == 2);
        kdl_bolge_serbest(x); kdl_bolge_serbest(y);
        if (!i) b = yigin_ucu();
    }
    OL(yigin_ucu() == b);
    void *g = kdl_bolge_olustur();
    kdl_bolge_ayir(g, 200000);       // büyümüş bölge yuvaya konmaz
    kdl_bolge_serbest(g);
    OL(yuva_oku() == 1);
    // Boşta bekleyen blok yığın bitince geri verilir: yuva açıkken de kapalıykenki kadar blok ayrılır.
    int say[2] = { 0, 0 };
    for (int a = 0; a < 2; a++) {
        kem_heap_kur((intptr_t)h, (intptr_t)h + 300000);
        void *x = kdl_bolge_olustur();
        yuva_koy(a);
        kdl_bolge_serbest(kdl_bolge_olustur());
        OL((yuva_oku() > 1) == a);
        while (kdl_bolge_ayir_dene(x, 60000)) say[a]++;
        yuva_koy(1);
    }
    OL(say[0] == 4 && say[1] == 4);
    return 0;
}
int main(int c, char **v) {
    setvbuf(stdout, 0, _IONBF, 0);
    if (c < 2) return 99;
    kem_heap_kur((intptr_t)h, (intptr_t)h + (int64_t)sizeof h);
    if (!strcmp(v[1], "bellek")) return bellek();
    if (!strcmp(v[1], "yuva")) return yuva();
    kem_bolge_yedek_ac();
    void *b = kdl_bolge_olustur();
    if (!strcmp(v[1], "sinir")) { printf("%lld\n", (long long)sinir(b, atoi(v[2]), atoi(v[3]))); return 0; }
    if (!strcmp(v[1], "ust")) {
        uint64_t r = 88172645463325252u;
        for (int i = 0; i < 100000; i++) {
            uint64_t x, y; r ^= r << 13; r ^= r >> 7; r ^= r << 17; x = i % 5 ? r : ~0ull; r ^= r << 13; r ^= r >> 7; r ^= r << 17; y = i % 7 ? r : ~0ull;
            OL(ust_yari(b, x, y) == (uint64_t)(((unsigned __int128)x * y) >> 64));
        }
        return 0;
    }
    if (!strcmp(v[1], "metin")) { int k = birikim(b, 3000); if (k) printf("birikim %d\n", k); int j = iki_birikim(b, 1000); if (j) puts("iki birikim"); int p = cok_parca(b); if (p) printf("parca %d\n", p); return k || j || p; }
    if (!strcmp(v[1], "kapali")) {
        int32_t n = atoi(v[2]); int64_t s = 0;
        esik_koy(atoi(v[3]));
        for (int32_t i = 0; i < n; i++) s += 2 * ((int64_t)i + 3 + 1) + i / 2;
        s += 512 + 512 * 511 / 2;
        int64_t g = kapali(b, n), ks = s;
        if (g != ks) printf("kapali %lld, beklenen %lld\n", (long long)g, (long long)s);
        s = 0;
        for (int32_t i = 0; i < n; i += 100) s += 2 * (int64_t)i + 4;
        int64_t z = sizan(b, n);
        if (z != s) printf("sizan %lld, beklenen %lld\n", (long long)z, (long long)s);
        return g != ks || z != s;
    }
    return 98;
}
