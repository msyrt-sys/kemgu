#include "ortak.h"

static i64 is(int n, int t) {
    int *a = ayir(n, sizeof *a);
    for (int i = 0; i < n; ++i) GOZ(a,i,n) = 1;
    for (int i = 2; i <= (n - 1) / i; ++i)
        if (GOZ(a,i,n))
            for (int j = i*i; j < n; j += i) GOZ(a,j,n) = 0;
    i64 s = 0;
    for (int i = t + 2; i < n; ++i) s += GOZ(a,i,n);
    free(a);
    return s;
}
