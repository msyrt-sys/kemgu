#include "ortak.h"

static i64 is(int n, int t) {
    char on[24]; snprintf(on,sizeof on,"%d",t);
    i64 s = 0;
    for (int i = 0; i < n; ++i) {
        const char *b = (i+t)%3 ? "kirmizi" : "mavi";
        int p = strlen(on), q = strlen(b);
        char *m = ayir(p+q+1,1);
        memcpy(m,on,p);
        memcpy(m+indis(p,p+q+1),b,q+1);
        int boy = strlen(m);
        s += GOZ(m,(i+t)%boy,boy);
        free(m);
    }
    return s;
}
