#include "ortak.h"

typedef struct { int var, x; } Secim;
typedef struct { int tamam, x; } Sonuc;
static Secim sec(int x) { return (Secim){x%3 != 0,x}; }
static Sonuc bol(int x) {
    if (x%5 == 0) return (Sonuc){0,x};
    return (Sonuc){1,4096/(x%5)};
}
static i64 is(int n, int t) {
    i64 s = 0;
    for (int i = 0; i < n; ++i) {
        Secim v = sec((i+t)%257);
        if (v.var) {
            Sonuc r = bol(v.x);
            s += r.tamam ? r.x : -r.x;
        } else ++s;
    }
    return s;
}
