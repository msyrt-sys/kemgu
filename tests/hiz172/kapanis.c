#include "ortak.h"

typedef struct { int (*cagir)(int,int); int cevre; } Kapanis;
static int hesap(int t, int x) { return (x*37+t)%65521; }
static Kapanis kur(int t) { return (Kapanis){hesap,t}; }
static i64 is(int n, int t) {
    Kapanis f = kur(t);
    int x = t;
    i64 s = 0;
    for (int i = 0; i < n; ++i) {
        x = f.cagir(f.cevre,x);
        s += x;
    }
    return s;
}
