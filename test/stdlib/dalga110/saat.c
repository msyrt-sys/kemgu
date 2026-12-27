// Her işlevin alt çağrılar dahil geçen süresi. İş parçacıkları sayaçları paylaşır.
#include <stdatomic.h>
#include <stdint.h>
#include <stdio.h>
#include <time.h>

static _Atomic uint64_t toplam[ADET], sayi[ADET];

uint64_t simdi110(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (uint64_t)ts.tv_sec * 1000000000 + ts.tv_nsec;
}

void ekle110(unsigned i, uint64_t bas) {
    toplam[i] += simdi110() - bas;
    sayi[i]++;
}

__attribute__((destructor)) static void yaz110(void) {
    for (unsigned i = 0; i < ADET; ++i)
        if (sayi[i]) fprintf(stderr, "STD110 %u %lu %lu\n", i,
                             (unsigned long)sayi[i], (unsigned long)toplam[i]);
}
