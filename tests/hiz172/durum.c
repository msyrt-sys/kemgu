#include "ortak.h"

static i64 is(int n, int t) {
    int d = t%4;
    i64 s = 0;
    for (int i = 0; i < n; ++i) {
        int b = (i+t)%13;
        switch (d) {
        case 0: d = b%4; break;
        case 1: d = (b+3)%4; break;
        case 2: d = (b*b)%4; break;
        default: d = (b/2)%4;
        }
        s += d;
    }
    return s;
}
