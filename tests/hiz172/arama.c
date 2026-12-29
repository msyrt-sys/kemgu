#include "ortak.h"

static i64 is(int n, int t) {
    int *a = ayir(65536, sizeof *a);
    for (int i = 0; i < 65536; ++i) GOZ(a,i,65536) = i*3;
    i64 s = 0;
    int x = t;
    for (int i = 0; i < n; ++i) {
        x = (x*73+17)%196608;
        int l = 0, h = 65536;
        while (l < h) {
            int m = l+(h-l)/2;
            if (GOZ(a,m,65536) < x) l = m+1;
            else h = m;
        }
        s += l;
    }
    free(a);
    return s;
}
