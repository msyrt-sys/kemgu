#include "ortak.h"

typedef struct { int ileri, yuk; } Dugum;

static i64 is(int n, int t) {
    Dugum *a = ayir(8192, sizeof *a);
    for (int i = 0; i < 8192; ++i) GOZ(a,i,8192) = (Dugum){(i*5+1)%8192,(i+t)%197};
    i64 s = 0;
    int j = t;
    for (int i = 0; i < n; ++i) {
        s += GOZ(a,j,8192).yuk;
        j = GOZ(a,j,8192).ileri;
    }
    free(a);
    return s;
}
