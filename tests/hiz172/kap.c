#include "ortak.h"

static int degis(int *a, int j, int v) {
    int eski = GOZ(a,j,127);
    GOZ(a,j,127) = v;
    return eski;
}
static i64 is(int n, int t) {
    int a[127];
    for (int k = 0; k < 127; ++k) GOZ(a,k,127) = t+k;
    i64 s = 0;
    for (int i = 0; i < n; ++i) {
        int j = (i+t)%127;
        s += degis(a,j,i%259);
    }
    return s;
}
