// İki dilde aynı veri, aynı doğrusal eşlem ve aynı tabandan birleştirmeli sıralama.
#include "ortak.h"

int main(int argc, char **argv) {
    if (argc != 4) return 1;
    int n = atoi(argv[2]), tur = atoi(argv[3]);
    int64_t t = 0;
    if (n < 1 || tur < 1 || tur > n) return 1;
#if defined(akis)
    for (int j = 0; j < tur; j++) {
        FILE *f = ac(argv[1], "rb");
        int c;
        while ((c = fgetc(f)) != EOF) t += c;
        if (ferror(f) || fclose(f)) return 2;
    }
#elif defined(dizi)
    int *d = ayir(n, sizeof(int));
    for (int i = 0; i < n; i++) d[i] = i % 997;
    for (int j = 0; j < tur; j++) {
        d[j] = j;
        for (int i = 0; i < n; i++) t += d[i];
    }
    free(d);
#elif defined(birlesim)
    size_t kap = 16, boy = 0, uz = strlen(argv[3]);
    char *s = ayir(kap, 1);
    for (int i = 0; i < n; i++) {
        if (boy + uz + 1 > kap) {
            kap *= 2;
            s = realloc(s, kap);
            if (!s) return 1;
        }
        memcpy(s + boy, argv[3], uz + 1);
        boy += uz;
    }
    for (int j = 0; j < tur; j++)
        for (size_t i = 0; i < boy; i++) t += s[i];
    free(s);
#elif defined(sozluk)
    int *k = ayir(n, sizeof(int)), *v = ayir(n, sizeof(int));
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < i; j++)
            if (k[j] == i) return 1;
        k[i] = i;
        v[i] = i % 997;
    }
    for (int i = n-1; i >= 0; i--) {
        int j = 0;
        while (j < n && k[j] != i) j++;
        t += j < n ? v[j] : -1;
    }
    free(k);
    free(v);
#elif defined(sirala)
    int *d = ayir(n, sizeof(int)), *a = ayir(n, sizeof(int));
    for (int i = 0; i < n; i++) a[i] = d[i] = (i * 65537) % 999983;
    for (int en = 1; en < n; en *= 2) {
        for (int b = 0; b < n-en; b += 2*en) {
            int m = b + en, z = m+en < n ? m+en : n;
            int l = b, r = m;
            for (int i = b; i < z; i++)
                a[i] = r == z || (l < m && d[l] <= d[r]) ? d[l++] : d[r++];
            for (int i = b; i < z; i++) d[i] = a[i];
        }
    }
    for (int i = 0; i < n; i++) t += (int64_t)d[i] * (i % 101);
    free(a);
    free(d);
#else
#error Is secilmedi
#endif
    printf("%" PRId64 "\n", t);
    return 0;
}
