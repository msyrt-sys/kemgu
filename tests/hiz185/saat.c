// Yalnız ölçüm ikilisine bağlanır. Başlatma ve birleştirme duvar süresine girer.
#define _POSIX_C_SOURCE 200809L
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
#include <time.h>
#include <stdlib.h>

static uint64_t simdi(void) {
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC, &t)) abort();
    return (uint64_t)t.tv_sec * 1000000000 + t.tv_nsec;
}
static uint64_t ilk;
void bas185(void *p) { (void)p; ilk = simdi(); }
void bit185(void *p) { (void)p; fprintf(stderr, "%" PRIu64 "\n", simdi() - ilk); }
