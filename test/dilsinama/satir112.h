// Dalga 110'un C satır okuyucusunun aksine tüm satırları işlemden önce sakla.
// Bu örnekler NUL içermez. KEMGU da satır bölerken UTF-8 doğrulamaz.
#include "ortak.h"
static int hepsi112(FILE *f, char **s, size_t *kap) {
    static char **d;
    static size_t n, i;
    if (!d) {
        size_t k = 16;
        d = ayir(k, sizeof(*d));
        while (satir(f, s, kap)) {
            if (n == k) {
                if (k > SIZE_MAX / 2 / sizeof(*d)) exit(1);
                d = realloc(d, (k *= 2) * sizeof(*d));
                if (!d) exit(1);
            }
            d[n] = strdup(*s);
            if (!d[n++]) exit(1);
        }
        free(*s);
        *s = NULL;
        *kap = 0;
    }
    if (i == n) {
        free(d);
        d = NULL;
        i = n = 0;
        return 0;
    }
    free(*s);
    *s = d[i++];
    return 1;
}
#define satir hepsi112
