// Dalga 62 gibi derlenmiş KEMGU çağrılarını konakta ölç.
#define _POSIX_C_SOURCE 200809L
#include <inttypes.h>
#include <stdio.h>
#include <time.h>

extern void *kdl_global_bolge_al(void);
extern void *kopya264(void *, const char *);
extern void *ac264(void *, void *);
extern void *satir264(void *, void *);
extern int32_t harf264(void *, void *);
extern int32_t say264(void *, void *);
extern int64_t kay264(void *, void *, void *);

static int64_t saat(void) {
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC, &t)) return -1;
    return INT64_C(1000000000) * t.tv_sec + t.tv_nsec;
}

int main(void) {
    static char sayfa[1048577];
    if (fread(sayfa, 1, sizeof sayfa, stdin) != sizeof sayfa - 1 || ferror(stdin)) return 1;
    void *r = kdl_global_bolge_al();
    void *b = kopya264(r, sayfa);
    int64_t t = saat();
    void *d = ac264(r, b);
    int64_t a = saat();
    void *s = satir264(r, d);
    int64_t p = saat();
    if (say264(r, s) < 16) return 2;
    int64_t toplam = kay264(r, d, s);
    int64_t son = saat();
    if (t < 0 || a <= t || p <= a || son <= p) return 3;
    printf("%" PRId32 " %" PRId32 " %" PRId64 " %" PRId64 " %" PRId64 " %" PRId64 "\n",
           harf264(r, d), say264(r, s), toplam, a-t, p-a, son-p);
    return 0;
}
