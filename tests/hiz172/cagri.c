#include "ortak.h"

static i64 fib(int n) {
    return n < 2 ? n : fib(n - 1) + fib(n - 2);
}
static i64 is(int n, int t) {
    return fib(n + t % 2);
}
