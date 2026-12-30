// Beş bağımsız dizi ve beklenen çıktı. Girdi kurulumu ve eşlik saat dışındadır.
#define _POSIX_C_SOURCE 200809L
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "kdl_bolge.h"

typedef struct { void *v; int32_t n, kap, en; KdlBolge *bolge; } Dizi;
typedef int32_t (*Is)(KdlBolge *, Dizi *, Dizi *, Dizi *, Dizi *, Dizi *, int32_t);
#include "isler.h"

uint64_t komut;
void say195(int32_t n) { komut += n; }

static uint64_t saat(void) {
    struct timespec ts;
    if (clock_gettime(CLOCK_MONOTONIC, &ts)) abort();
    return ts.tv_sec * UINT64_C(1000000000) + ts.tv_nsec;
}

static uint64_t tepe(void) {
    // exec öncesindeki Python sürecinin RSS değerini miras alma.
    FILE *f = fopen("/proc/self/status", "r");
    char s[256];
    uint64_t kb = 0;
    if (!f) return 0;
    while (fgets(s, sizeof s, f))
        if (sscanf(s, "VmHWM: %" SCNu64, &kb) == 1) break;
    fclose(f);
    return kb;
}

static uint64_t karma(const uint8_t *p, size_t n) {
    uint64_t h = UINT64_C(14695981039346656037);
    for (size_t i = 0; i < n; ++i) h = (h ^ p[i]) * UINT64_C(1099511628211);
    return h;
}

int main(int argc, char **argv) {
    if (argc != 4) return 2;
    int32_t no = atoi(argv[1]), tur = atoi(argv[2]), g[8];
    if (no < 0 || (size_t)no >= sizeof isler / sizeof *isler || tur < -1 || tur > 100) return 2;
    FILE *f = fopen(argv[3], "rb");
    if (!f || fread(g, sizeof *g, 8, f) != 8 || g[0] < 1 || (g[1] != 4 && g[1] != 8)) return 2;
    KdlBolge *r = kdl_bolge_olustur();
    Dizi d[5];
    void *ilk[6];
    size_t boy[6];
    for (int32_t i = 0; i < 6; ++i) {
        int32_t m = g[i+2];
        if (m < 0 || m > 4000000) return 2;
        boy[i] = (size_t)m*g[1];
        ilk[i] = malloc(boy[i]+8);
        if (!ilk[i] || fread(ilk[i], 1, boy[i], f) != boy[i]) return 2;
        if (i < 5) {
            d[i] = (Dizi){malloc(boy[i]+8), m, m, g[1], r};
            if (!d[i].v) abort();
        }
    }
    if (fgetc(f) != EOF || g[7] > g[6]) return 2;
    fclose(f);
    if (tur == -1) {
        for (int32_t i = 0; i < 5; ++i) memcpy(d[i].v, ilk[i], boy[i]);
        if (isler[no](r, d, d+1, d+2, d+3, d+4, g[0]) != -1) return 4;
        puts("RET");
        goto temizle;
    }
    uint64_t en = UINT64_MAX;
    for (int32_t t = 0; t <= tur; ++t) {
        for (int32_t i = 0; i < 5; ++i) memcpy(d[i].v, ilk[i], boy[i]);
        komut = 0;
        uint64_t bas = saat();
        int32_t m = isler[no](r, d, d+1, d+2, d+3, d+4, g[0]);
        uint64_t sure = saat()-bas;
        if (t && sure < en) en = sure;
        if (m != g[7] || memcmp(d[4].v, ilk[5], boy[5])) {
            size_t i = 0;
            while (i < boy[5] && ((uint8_t *)d[4].v)[i] == ((uint8_t *)ilk[5])[i]) ++i;
            fprintf(stderr, "FARK %d boy=%d beklenen=%d ilk_bayt=%zu\n", no, m, g[7], i);
            return 3;
        }
    }
    printf("%d %016" PRIx64 " %" PRIu64 " %" PRIu64 " %" PRIu64 "\n",
           g[0], karma(d[4].v, boy[5]), tur ? en : 0, tepe(), komut);
temizle:
    for (int32_t i = 0; i < 5; ++i) free(d[i].v);
    for (int32_t i = 0; i < 6; ++i) free(ilk[i]);
    kdl_bolge_serbest(r);
    return 0;
}
