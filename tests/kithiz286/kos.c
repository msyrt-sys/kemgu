// Kurulum, çıktı ve denetim ölçülen çağrının dışında kalır.
#define _POSIX_C_SOURCE 200809L
#include "ortak.h"
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static uint64_t komut, ayirma;
void say286_ir(int n) { komut += n; }
void __cyg_profile_func_enter(void *f, void *yer) {
    (void)yer;
    if (f == (void *)kdl_bolge_ayir_dene) ++ayirma;
}
void __cyg_profile_func_exit(void *f, void *yer) { (void)f; (void)yer; }

static uint64_t simdi(void) {
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC, &t)) abort();
    return (uint64_t)t.tv_sec * 1000000000 + t.tv_nsec;
}

static long tepe(void) {
    // Önceki sürecin belleğini sayma.
    FILE *f = fopen("/proc/self/status", "r");
    long kb = 0;
    char s[256];
    if (!f) return 0;
    while (fgets(s, sizeof s, f))
        if (sscanf(s, "VmHWM: %ld", &kb) == 1) break;
    fclose(f);
    return kb;
}

int main(int argc, char **argv) {
    if (argc != 5) return 2;
    int is = atoi(argv[1]), tur = atoi(argv[2]);
    if (tur < 0 || tur > 1000 || is < 0 || is >= 20) return 2;
    FILE *f = fopen(argv[3], "rb");
    if (!f || fseek(f, 0, SEEK_END)) return 2;
    long boy = ftell(f);
    if (boy < 0 || boy > 4000000 || (is >= 12 && boy % 4)) return 2;
    rewind(f);
    char *s = malloc(boy + 1);
    if (!s || fread(s, 1, boy, f) != (size_t)boy || fclose(f)) return 2;
    s[boy] = 0;
    M p = argv[4];
    T k = atoi(p), n = boy/4;
    // Saatin 16 ns adımından kısa çağrıları toplu ölç. Her çağrı taze dizi alır.
    int grup = !tur || boy > 4096 ? 1 : boy > 256 ? 4 : 32;
    T *x = malloc(grup*boy + 1), *v = malloc(boy + 1);
    if (!x || !v) abort();
    for (T i = 0; i < n; ++i) v[i] = 3*i + 7;
    uint64_t en = UINT64_MAX;
    for (int t = 0; t <= tur; ++t) {
        B *b = kdl_bolge_olustur();
        if (!b) abort();
        D d[32], deger = {v, n, n, 4, b};
        for (int j = 0; j < grup; ++j) {
            d[j] = (D){x+j*n, n, n, 4, b};
            if (is >= 12) memcpy(d[j].v, s, boy);
        }
        M m = NULL;
        D *r = NULL;
        T a = 0;
        komut = ayirma = 0;
        uint64_t bas = simdi();
        for (int j = 0; j < grup; ++j) {
            switch (is) {
                case 0: a = karakter286(b, s); break;
                case 1: m = ayna286(b, s); break;
                case 2: a = harf286(b, s); break;
                case 3: a = rakam286(b, s); break;
                case 4: m = sol286(b, s); break;
                case 5: m = sag286(b, s); break;
                case 6: a = say286(b, s, p); break;
                case 7: r = bul286(b, s, p); break;
                case 8: m = oku286(b, s); break;
                case 9: m = yaz286(b, s); break;
                case 10: m = uzanti286(b, s); break;
                case 11: m = dosya286(b, argv[3]); break;
                case 12: r = sirala286(b, d+j); break;
                case 13: a = sira286(b, d+j); break;
                case 14: a = eslem286(b, d+j, &deger, k); break;
                case 15: r = sil286(b, d+j, k); break;
                case 16: r = konum286(b, d+j, k); break;
                case 17: a = adet286(b, d+j, k); break;
                case 18: r = ters286(b, d+j); break;
                case 19: a = toplam286(b, d+j); break;
            }
        }
        uint64_t fark = simdi()-bas;
        if (t && fark < en) en = fark;
        if (t == tur) {
            fprintf(stderr, "%" PRIu64 " %" PRIu64 " %ld %" PRIu64 "\n",
                    komut, tur ? (en+grup/2)/grup : 0, tepe(), ayirma);
            if (r) {
                if (r->n < 0 || r->n > r->kap || r->en != 4) return 3;
                if (r->n) fwrite(r->v, 4, r->n, stdout);
            } else if (m) fputs(m, stdout);
            else fwrite(&a, 4, 1, stdout);
        }
        kdl_bolge_serbest(b);
    }
    free(x); free(v); free(s);
    return ferror(stdout) ? 4 : 0;
}
