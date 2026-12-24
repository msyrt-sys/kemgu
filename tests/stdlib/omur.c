// test/test_tahliye_dongu.c ile aynı bölge sayaçları. Her ölçüm yeni süreçte.
#include "kdl_runtime.c"
#include <stdio.h>

extern int64_t gezin(void *, int64_t);

int main(int argc, char **argv) {
    if (argc != 2) return 1;
    KdlBolge *rho = kdl_bolge_olustur();
    uint64_t ilk = kdl_bolge_canli_bayt;
    kdl_bolge_tepe_bayt = ilk;
    int64_t sonuc = gezin(rho, strtoll(argv[1], NULL, 10));
    printf("%lld %llu %llu\n", (long long)sonuc,
           (unsigned long long)(kdl_bolge_tepe_bayt - ilk),
           (unsigned long long)kdl_tahliye_sayisi);
    kdl_bolge_serbest(rho);
    return 0;
}
