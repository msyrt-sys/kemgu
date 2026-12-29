#include "ortak.h"

static i64 oku(int t) {
    FILE *f = fopen("veri.txt","rb");
    if (!f || fseek(f,0,SEEK_END) || ftell(f) != 8192) abort();
    rewind(f);
    char *m = ayir(8193,1);
    if (fread(m,1,8192,f) != 8192 || fclose(f)) abort();
    GOZ(m,8192,8193) = 0;
    if (strlen(m) != 8192) abort();
    int x = t;
    for (int j = 0; j < 8192; ++j) x = (x*31+GOZ(m,j,8192))%65521;
    free(m);
    return x;
}
static i64 is(int n, int t) {
    i64 s = 0;
    for (int i = 0; i < n; ++i) s += oku(i+t);
    return s;
}
