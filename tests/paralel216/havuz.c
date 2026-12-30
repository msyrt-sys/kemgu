// Yalnız deney ikilisinin çağrılarını sar. İşçi boş kanaldan alırken
// ilk gönderimi geciktir ve o işçinin kendi işlemci saatini oku.
#define _POSIX_C_SOURCE 200809L
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdatomic.h>
#ifdef __linux__
#include <pthread.h>
#include <time.h>
static pthread_mutex_t kilit = PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t olay = PTHREAD_COND_INITIALIZER;
static int hazir;
static clockid_t saat;
static long long ns(clockid_t s) {
    struct timespec t;
    if (clock_gettime(s, &t)) abort();
    return t.tv_sec * 1000000000LL + t.tv_nsec;
}
#endif

extern void *kdl_gorev_basla_kapanis(void *, void *, void *, int);
extern int64_t kdl_gorev_birlestir(void *);
extern void kdl_kanal_gonder(void *, int64_t);
extern int64_t kdl_kanal_al(void *);
static int acilan, katilan;
static _Atomic int gonderilen;

void *ac216(void *a, void *b, void *cevre, int kip) {
    const char *sinir = getenv("RED216");
    if (sinir && acilan == atoi(sinir)) {
        if (kip & 2) free(cevre);
        return NULL;
    }
    void *g = kdl_gorev_basla_kapanis(a, b, cevre, kip);
    if (g) ++acilan;
    return g;
}

int64_t katil216(void *g) {
    int64_t s = kdl_gorev_birlestir(g);
    ++katilan;
    return s;
}

int64_t al216(void *k) {
#ifdef __linux__
    if (getenv("UYKU216")) {
        pthread_mutex_lock(&kilit);
        if (!hazir) {
            if (pthread_getcpuclockid(pthread_self(), &saat)) abort();
            hazir = 1;
            pthread_cond_signal(&olay);
        }
        pthread_mutex_unlock(&kilit);
    }
#endif
    return kdl_kanal_al(k);
}

void gonder216(void *k, int64_t x) {
    int ilk = atomic_fetch_add(&gonderilen, 1) == 0;
#ifdef __linux__
    if (ilk && getenv("UYKU216")) {
        pthread_mutex_lock(&kilit);
        while (!hazir) pthread_cond_wait(&olay, &kilit);
        pthread_mutex_unlock(&kilit);
        long long bas = ns(saat);
        struct timespec pencere = {0, 100000000};
        if (nanosleep(&pencere, NULL)) abort();
        fprintf(stderr, "%lld ", ns(saat)-bas);
    }
#else
    (void)ilk;
#endif
    kdl_kanal_gonder(k, x);
}

__attribute__((destructor)) static void yaz(void) {
    fprintf(stderr, "%d %d %d\n", acilan, katilan, (int)gonderilen);
}
