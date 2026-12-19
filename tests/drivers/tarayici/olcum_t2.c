// Konak zamanlayıcısı. Tamponun boyunu KEMGU bütçesinden Python verir.
#define _POSIX_C_SOURCE 200809L
#include <inttypes.h>
#include <stdio.h>
#include <time.h>

extern void *kdl_global_bolge_al(void);
extern int32_t t2_olc(void *bolge, int64_t adres, int32_t kip);
static uint32_t tuval[PIKSEL];

static int64_t saat(void) {
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC, &t)) return -1;
    return t.tv_sec * INT64_C(1000000000) + t.tv_nsec;
}

int main(int argc, char **argv) {
    if (argc != 2 || argv[1][0] < '0' || argv[1][0] > '2') return 1;
    int64_t bas = saat();
    int32_t sonuc = t2_olc(kdl_global_bolge_al(), (intptr_t)tuval, argv[1][0] - '0');
    int64_t son = saat();
    if (bas < 0 || son <= bas) return 2;
    int mavi = 0;
    for (int i = 0; i < PIKSEL; ++i) mavi += tuval[i] == 255;
    printf("%" PRId32 " %d %" PRId64 "\n", sonuc, mavi, son - bas);
    return 0;
}
