#include "ortak.h"

typedef struct { double x, y; } Konum;
typedef struct { Konum k; } Nokta;

static i64 is(int n, int t) {
    Nokta *a = ayir(1024, sizeof *a);
    for (int i = 0; i < 1024; ++i) GOZ(a,i,1024) = (Nokta){{i,t}};
    for (int tur = 0; tur < n; ++tur)
        for (int i = 0; i < 1024; ++i) {
            GOZ(a,i,1024).k.x += GOZ(a,i,1024).k.y;
            GOZ(a,i,1024).k.y += 1.0;
        }
    double s = 0;
    for (int i = 0; i < 1024; ++i) s += GOZ(a,i,1024).k.x + GOZ(a,i,1024).k.y;
    free(a);
    return (i64)s;
}
