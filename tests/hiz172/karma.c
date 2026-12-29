#include "ortak.h"

static i64 is(int n, int t) {
    int *a = ayir(8192, sizeof *a);
    for (int i = 0; i < 8192; ++i) GOZ(a,i,8192) = -1;
    int x = t;
    i64 s = 0;
    for (int i = 0; i < n; ++i) {
        x = (x*73+1)%16384;
        int j = (x*31+x/5)%8192;
        while (GOZ(a,j,8192) != -1 && GOZ(a,j,8192) != x) j = (j+1)%8192;
        if (i < 4096) GOZ(a,j,8192) = x;
        if (GOZ(a,j,8192) == x) s += j;
    }
    free(a);
    return s;
}
