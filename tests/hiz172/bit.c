#include "ortak.h"

static i64 is(int n, int t) {
    u32 x = t;
    for (int i = 0; i < n; ++i) {
        x ^= x << 13;
        x ^= x >> 17;
        x ^= x << 5;
    }
    return (int32_t)x;
}
