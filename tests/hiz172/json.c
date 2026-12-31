#include "ortak.h"

static i64 is(int n, int t) {
    char m[96];
    int boy = snprintf(m,sizeof m,"[[18,2],[73,32,7],[[14],23],12,%d]",t);
    i64 s = 0;
    for (int i = 0; i < n; ++i) {
        int d = 0, carpan = (i+t)%5;
        for (int j = 0; j < boy; ++j) {
            int b = GOZ(m,j,boy);
            if (b == '[') ++d;
            else if (b == ']') --d;
            else if (b != ',') {
                int x = 0;
                while (j < boy && b >= '0' && b <= '9') {
                    x = x*10+b-'0';
                    ++j;
                    if (j < boy) b = GOZ(m,j,boy);
                }
                s += x*(carpan+d);
                --j;
            }
        }
    }
    return s;
}
