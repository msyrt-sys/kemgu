#include "ortak.h"

static i64 is(int n, int t) {
    i64 x = t;
    for (int i = 0; i < n; ++i) x = x * 48271 % 2147483647;
    return x;
}
