// Lig680 ile aynı dışa işlev arayüzü. Her çağrıda dizi ve bölge yeniden kurulur.
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include "kdl_bolge.h"

typedef struct {
    int32_t *veri;
    int32_t boy, kapasite, en;
    KdlBolge *bolge;
} Dizi;

typedef int64_t Is(KdlBolge *, Dizi *, int32_t);
extern Is *const isler[];
extern const int adet;

int main(int argc, char **argv) {
    setvbuf(stdout, NULL, _IOLBF, 0);
    int ilk = argc == 1 ? 0 : atoi(argv[1]);
    int son = argc == 1 ? adet : ilk + 1;
    for (int i = ilk; i < son; ++i) {
        int32_t v[9] = {1,2,3,4,5,6,7,8,9};
        KdlBolge *b = kdl_bolge_olustur();
        Dizi d = {v, 9, 9, 4, b};
        int64_t sonuc = isler[i](b, &d, d.boy);
        printf("%d %" PRId64, i, sonuc);
        for (int j = 0; j < 9; ++j) printf(" %" PRId32, v[j]);
        puts("");
        kdl_bolge_serbest(b);
    }
    return 0;
}
