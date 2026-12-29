// Ölçücü her iki dile de aynı sınırlı tur sayısını ve tohumu geçirir.
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <inttypes.h>

typedef int64_t i64;
typedef uint32_t u32;

static inline int indis(int i, int boy) {
#ifdef DENETLE
    if ((unsigned)i >= (unsigned)boy) abort();
#else
    (void)boy;
#endif
    return i;
}
#define GOZ(a,i,n) ((a)[indis((i),(n))])

static inline void *ayir(size_t n, size_t boy) {
    void *p = malloc(n * boy);
    if (!p) abort();
    return p;
}

static i64 is(int n, int tohum);

int main(int argc, char **argv) {
    if (argc != 3) return 2;
    char *son;
    long n = strtol(argv[1], &son, 10);
    if (*son || n < 1 || n > 500000000) return 2;
    long t = strtol(argv[2], &son, 10);
    if (*son || t < 1 || t > 999) return 2;
    printf("%" PRId64 "\n", is(n, t));
    return 0;
}
