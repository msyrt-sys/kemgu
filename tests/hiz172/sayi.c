#include "ortak.h"

static i64 is(int n, int t) {
    i64 s = 0;
    for (int i = 0; i < n; ++i) {
        char *m = ayir(24,1);
        int x = i+t, j = 0;
        char ters[24];
        do {
            GOZ(ters,j,24) = '0'+x%10;
            ++j;
            x /= 10;
        } while (x);
        int boy = j;
        while (j) {
            --j;
            GOZ(m,boy-1-j,24) = GOZ(ters,j,24);
        }
        GOZ(m,boy,24) = 0;
        s += strtoll(m,NULL,10);
        free(m);
    }
    return s;
}
