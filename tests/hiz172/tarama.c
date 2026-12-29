#include "ortak.h"

static i64 is(int n, int t) {
    char m[96];
    int boy = snprintf(m,sizeof m,"12,7,345,82,137,916,45,394,795,441,9,92,4%d,",t);
    i64 s = 0;
    for (int i = 0; i < n; ++i) {
        int x = 0;
        for (int j = (i+t)%7; j < boy; ++j) {
            int b = GOZ(m,j,boy);
            if (b == ',') { s += x; x = 0; }
            else x = x*10+b-'0';
        }
    }
    return s;
}
