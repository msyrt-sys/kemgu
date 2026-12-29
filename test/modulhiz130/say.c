// Tek iş parçacıklı derleyicide iç içe gövde yüklemelerini bir kez ölç.
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
static unsigned long long sayi[6];
static int derinlik;
static clock_t bas, toplam;
void say130(int i) {
    if (i < 0) {
        if (--derinlik == 0) toplam += clock() - bas;
    } else if (i == 5) {
        if (derinlik++ == 0) bas = clock();
    } else {
        sayi[i == 6 ? 5 : i]++;
    }
}
__attribute__((destructor)) static void dok(void) {
    if (derinlik) abort();
    fprintf(stderr, "M130");
    for (int i = 0; i < 6; i++) fprintf(stderr, " %llu", sayi[i]);
    fprintf(stderr, " %lld %lld\n", (long long)toplam, (long long)clock());
}
