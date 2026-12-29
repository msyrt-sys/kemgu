// Yalnız deneyin IR'sine bağlanır. Tek iş parçacığında her aralığa yeni tepe.
#include "kdl_bolge.h"
#include <inttypes.h>
#include <stdio.h>
#include <string.h>

static uint64_t say[10], ilk;
static int etkin;

void olcum175(int no) {
    if (no) {
        etkin = no;
        memset(say, 0, sizeof say);
        ilk = kdl_bolge_canli_bayt;
        kdl_bolge_tepe_bayt = ilk;
    } else {
        fprintf(stderr, "%d", etkin);
        for (int i = 0; i < 10; i++) fprintf(stderr, " %" PRIu64, say[i]);
        fprintf(stderr, " %" PRIu64 "\n", kdl_bolge_tepe_bayt - ilk);
        etkin = 0;
    }
}

void say175(int no) {
    if (etkin) say[no]++;
}

// Önbelleksiz yerleşiğin gerçekten denetlediği önek, NUL dahil.
void onek175(const char *s, int i) {
    if (!etkin || !s || i < 0) return;
    const char *p = memchr(s, 0, (size_t)i + 1);
    say[0] += p ? (size_t)(p - s) + 1 : (size_t)i + 1;
}
