#include "ortak.h"
typedef unsigned char Bayt;
static uint32_t adler(const Bayt *d, size_t n) {
    uint32_t a = 1, b = 0;
    for (size_t i = 0; i < n; i++) {
        a = (a + d[i]) % 65521;
        b = (b + a) % 65521;
    }
    return a + (b << 16);
}
static void yaz32(Bayt *d, uint32_t n) {
    for (int i = 0; i < 4; i++)
        d[i] = n >> (i * 8);
}
static uint32_t oku32(const Bayt *d) {
    uint32_t x = 0;
    for (int i = 3; i >= 0; i--)
        x = (x << 8) | d[i];
    return x;
}
static size_t kosu(const Bayt *d, size_t n) {
    size_t i = 1;
    while (i < n && i < 130 && d[i] == *d)
        i++;
    return i;
}
static size_t paket(const Bayt *d, size_t n, Bayt *y, int ac, int rapor) {
    size_t i = 0, j = 0, k = 0, tekrar = 0, duz = 0, en = 0;
    if (ac)
        i = 12;
    else {
        memcpy(y, "K110", 4);
        yaz32(y + 4, n);
        yaz32(y + 8, adler(d, n));
        j = 12;
    }
    while (i < n) {
        int r;
        if (ac) {
            int et = d[i++];
            r = et >= 128;
            k = r ? et - 125 : et + 1;
            if (j + k > oku32(d + 4) || i + (r ? 1 : k) > n)
                exit(3);
            if (r) {
                memset(y + j, d[i++], k);
            } else {
                memcpy(y + j, d + i, k);
                i += k;
            }
            j += k;
        } else {
            k = kosu(d + i, n - i);
            r = k >= 3;
            if (r) {
                y[j++] = 125 + k;
                y[j++] = d[i];
            } else {
                for (k = 1; k < 128 && i + k < n && kosu(d + i + k, n - i - k) < 3; k++) {
                }
                y[j++] = k - 1;
                memcpy(y + j, d + i, k);
                j += k;
            }
            i += k;
        }
        if (r)
            tekrar++;
        else
            duz++;
        if (k > en)
            en = k;
    }
    if (ac && (j != oku32(d + 4) || adler(y, j) != oku32(d + 8)))
        exit(3);
    if (rapor)
        printf("%zu\n%zu\n%zu\n%zu\n%zu\n", n, j, duz, tekrar, en);
    return j;
}
int main(int argc, char **argv) {
    if ((argc != 3 && argc != 4) || ES(argv[1], argv[2]))
        return 2;
    int kip = argc == 4;
    if (kip && !ES(argv[3], "ac"))
        return 2;
    FILE *f = ac(argv[1], "rb");
    if (fseek(f, 0, SEEK_END))
        return 1;
    long boy = ftell(f);
    if (boy < 0 || boy > INT32_MAX)
        return 1;
    size_t n = boy;
    rewind(f);
    Bayt *d = ayir(n, 1);
    if (fread(d, 1, n, f) != n)
        return 1;
    fclose(f);
    if (kip && (n < 12 || memcmp(d, "K110", 4) || oku32(d + 4) > 130 * n))
        return 3;
    Bayt *y = ayir(kip ? oku32(d + 4) : 2 * n + 12, 1);
    size_t m = paket(d, n, y, kip, 1);
    if (!kip) {
        Bayt *z = ayir(n, 1);
        if (paket(y, m, z, 1, 0) != n || memcmp(z, d, n))
            return 4;
        free(z);
    }
    f = ac(argv[2], "wb");
    if (fwrite(y, 1, m, f) != m || fclose(f))
        return 1;
    free(d);
    free(y);
    return 0;
}
