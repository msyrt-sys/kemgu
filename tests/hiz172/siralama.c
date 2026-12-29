#include "ortak.h"

static void sirala(int *a, int n, int l, int h) {
    if (l >= h) return;
    int p = GOZ(a,l+(h-l)/2,n), i = l, j = h;
    while (i <= j) {
        while (GOZ(a,i,n) < p) ++i;
        while (GOZ(a,j,n) > p) --j;
        if (i <= j) {
            int x = GOZ(a,i,n);
            GOZ(a,i,n) = GOZ(a,j,n);
            GOZ(a,j,n) = x;
            ++i; --j;
        }
    }
    sirala(a,n,l,j);
    sirala(a,n,i,h);
}
static i64 is(int n, int t) {
    int *a = ayir(n, sizeof *a);
    i64 x = t, s = 0;
    for (int i = 0; i < n; ++i) {
        x = x * 48271 % 2147483647;
        GOZ(a,i,n) = x;
    }
    sirala(a,n,0,n-1);
    for (int i = 0; i < n; ++i) s += (i64)GOZ(a,i,n) * (i%7+1);
    free(a);
    return s;
}
