/*
 * [D-834] E4k-A2b — `iken doğru` döngü bölgesi + geri dönüş kenarında tahliye, host ölçümü.
 * test/tahliye/dongu.kem (bayraksız ya da `--tahliye`) ile bağlanır; runtime aynı çeviri biriminde.
 * Her n için: calis(rho, n) sonucu, çağıranın bölgesi + küresel bölge KAPASİTE baytı ve başlatılan
 * tahliye sayısı yazdırılır. Kapı betiği (test/tahliye_dongu_harness.sh) karşılaştırır.
 */
#include "kdl_runtime.c"

#include <stdio.h>

extern int64_t calis(void *rho, int64_t n);
extern int64_t calis_ref(void *rho, int64_t n);
extern const char *calis_son(void *rho, int64_t n);
extern int64_t calis_dizi(void *rho, int64_t n);

int main(int argc, char **argv) {
    for (int a = 1; a < argc; a++) {
        int64_t n = (int64_t)strtoll(argv[a], NULL, 10);
        KdlBolge *rho = kdl_bolge_olustur();
        uint64_t tah0 = kdl_tahliye_sayisi;
        uint64_t g0 = kdl_bolge_bayt(kdl_global_bolge_al());
        kdl_bolge_tepe_bayt = kdl_bolge_canli_bayt;   /* tepe bu koşum için sıfırlanır */
        uint64_t c0 = kdl_bolge_canli_bayt;
        int64_t r = calis(rho, n);
        uint64_t tepe = kdl_bolge_tepe_bayt - c0;
        uint64_t bayt = kdl_bolge_bayt(rho) + (kdl_bolge_bayt(kdl_global_bolge_al()) - g0);
        int64_t rr = calis_ref(rho, n);            /* kök `&değişken` parametresi */
        const char *son = calis_son(rho, n);       /* `ver` R'deki metni döndürür */
        int64_t dz = calis_dizi(rho, n);           /* kök `&değişken Dizi<metin>` (D-086: yuva başlığı tutar) */
        printf("n=%lld sonuc=%lld bayt=%llu tepe=%llu tahliye=%llu ref=%lld dizi=%lld son=%s\n", (long long)n,
               (long long)r, (unsigned long long)bayt, (unsigned long long)tepe, (unsigned long long)(kdl_tahliye_sayisi - tah0), (long long)rr,
               (long long)dz, son ? son : "(null)");
        kdl_bolge_serbest(rho);
    }
    return 0;
}
