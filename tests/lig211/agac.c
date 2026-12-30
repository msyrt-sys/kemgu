#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#ifndef KISIT
#define KISIT
#endif

typedef struct { uint8_t varlık; int indis; } Seçim;
typedef struct { Seçim sol, sağ; int yük; } Dal;

static int64_t gez(const Dal *KISIT d, int i) {
    Dal dal = d[i];
    int64_t s = dal.yük;
    if (dal.sol.varlık) { s += gez(d, dal.sol.indis); }
    if (dal.sağ.varlık) { s += gez(d, dal.sağ.indis); }
    return s;
}

static int64_t hesapla(int n) {
    int m = (1 << n) - 1;
    Dal *KISIT d = malloc(sizeof *d * (m));
    if (!d) abort();
    int i = 0;
    while (i < m) {
        int varlık = i*2+2 < m;
        d[i] = (Dal){{varlık, i*2+1}, {varlık, i*2+2}, i % 97};
        ++i;
    }
    int64_t toplam = gez(d, 0);
    free(d);
    return toplam;
}

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    long n = strtol(argv[1], NULL, 10);
    if (n < 1 || n > 22) return 2;
    printf("%lld\n", (long long)hesapla((int)n));
    return 0;
}
