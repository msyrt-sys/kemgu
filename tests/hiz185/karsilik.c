// Yalnız sure.py'nin sabit veri aileleri için C karşılıkları.
// Çıktının tamamı zaman aralığı dışında özetlenir.
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <inttypes.h>

void bas185(void *);
void bit185(void *);

static void ozet(const int32_t *a, int n) {
    uint32_t h = 0;
    for (int i = 0; i < n; i++) h = h * 31u + (uint32_t)a[i];
    printf("%d\n%d\n", n, (int32_t)h);
}

static void matris(int n) {
    int32_t *a = malloc(4*n*n), *b = malloc(4*n*n);
    for (int i = 0; i < n*n; i++) {
        a[i] = (i/n)*(i%n)%7;
        b[i] = (i/n+i%n)%5;
    }
    bas185(a);
    int32_t *c = calloc(n*n, 4);
    if (HIZLI) {
        // Bu girdide 24*n <= INT_MAX. Sağ paneli dört satır paylaşır.
        for (int j = 0; j < n; j += 64)
            for (int k = 0; k < n; k += 128)
                for (int i = 0; i < n; i += 4)
                    for (int t = k; t < k+128 && t < n; t++)
                        for (int r = 0; r < 4; r++) {
                            int32_t x = a[(i+r)*n+t];
                            for (int z = j; z < j+64 && z < n; z++)
                                c[(i+r)*n+z] += x*b[t*n+z];
                        }
    } else {
        for (int i = 0; i < n; i++)
            for (int j = 0; j < n; j++) {
                int64_t s = 0;
                for (int k = 0; k < n; k++) s += (int64_t)a[i*n+k]*b[k*n+j];
                c[i*n+j] = (int32_t)s;
            }
    }
    bit185(c);
    ozet(c, n*n);
    free(c); free(b); free(a);
}

static int karsilastir(const void *a, const void *b) {
    int x = *(const int32_t *)a, y = *(const int32_t *)b;
    return (x > y) - (x < y);
}

static void taban(int32_t *a, int n) {
    int32_t *b = malloc(4*n);
    for (int bit = 0; bit < 32; bit += 8) {
        int yer[256] = {0};
        for (int i = 0; i < n; i++) yer[(((uint32_t)a[i]^0x80000000u)>>bit)&255]++;
        int t = 0;
        for (int i = 0; i < 256; i++) {
            int z = yer[i];
            yer[i] = t;
            t += z;
        }
        for (int i = 0; i < n; i++) b[yer[(((uint32_t)a[i]^0x80000000u)>>bit)&255]++] = a[i];
        int32_t *gec = a; a = b; b = gec;
    }
    free(b);
}

static int yuva(int x, int k, const int *a, const unsigned char *iz) {
    uint32_t u = (uint32_t)x;
    if (HIZLI) u = ((u ^ (u >> 16))*1664525u) >> 7;
    int j = (int)(u % k);
    while (iz[j] && (iz[j] == 2 || a[j] != x)) j = (j+1 == k) ? 0 : j+1;
    return j;
}

static void tablo(int n) {
    int k = 2*n;
    int *a = calloc(k, 4), *b = calloc(k, 4);
    unsigned char *iz = calloc(k, 1);
    int64_t s = 0;
    bas185(a);
    for (int i = 0; i < n; i++) {
        int j = yuva(i*k, k, a, iz);
        s += !iz[j];
        a[j] = i*k; b[j] = i; iz[j] = 1;
    }
    bit185(iz);
    bas185(iz);
    for (int i = 0; i < n; i++) {
        int j = yuva(i*k, k, a, iz);
        if (iz[j]) s += b[j];
    }
    bit185(a);
    bas185(a);
    for (int i = 0; i < n; i++) {
        int j = yuva(i*k, k, a, iz);
        if (iz[j]) { s++; iz[j] = 2; }
    }
    bit185(iz);
    printf("%" PRId64 "\n", s);
    free(iz); free(b); free(a);
}

// Bu veri ailesi ASCII. Tırnak, kaçış, kontrol ve ASCII dışı baytta reddet.
static int duz_metin(const unsigned char *p, int n) {
    if (p[0] != 34 || p[n] != 34) return 0;
    unsigned hatali = 0;
    for (int i = 1; i < n; i++) {
        unsigned c = p[i];
        hatali |= (c < 32) | (c >= 128) | (c == 34) | (c == 92);
        if (!HIZLI && hatali) return 0;
    }
    return !hatali;
}

static void metin(int n) {
    char *x = malloc(n+2), *y = malloc(n+1);
    memset(x, 'a', n); x[n] = ','; x[n+1] = 0;
    memset(y, 'a', n); y[n] = 0;
    bas185(x);
    int yer = 0;
    if (HIZLI) yer = (int)((char *)memchr(x, ',', n+1) - x);
    else while (yer <= n && x[yer] != ',') yer++;
    bit185(x);
    printf("%d\n", yer);
    bas185(x);
    int say = 0;
    for (int i = 0; i <= n; i++) say += x[i] == ',';
    bit185(x);
    printf("%d\n", say);
    bas185(x);
    int fark = 0;
    if (HIZLI) fark = strcmp(x, y);
    else {
        int i = 0;
        while (i < n && x[i] == y[i]) i++;
        fark = x[i]-y[i];
    }
    bit185(y);
    printf("%d\n", (fark > 0)-(fark < 0));
    bas185(x);
    char *parca = malloc(n+2);
    memcpy(parca, x, n+2);
    int adet = 1;
    for (int i = 0; i <= n; i++)
        if (parca[i] == ',') { parca[i] = 0; adet++; }
    bit185(parca);
    printf("%d\n%zu\n%zu\n", adet, strlen(parca), strlen(parca+strlen(parca)+1));
    bas185(x);
    int32_t *kod = malloc(4*(n+1));
    for (int i = 0; i <= n; i++) kod[i] = (unsigned char)x[i];
    bit185(kod);
    ozet(kod, n+1);
    x[0] = x[n] = 34;
    bas185(x);
    if (!duz_metin((const unsigned char *)x, n)) abort();
    char *s = malloc(n);
    memcpy(s, x+1, n-1); s[n-1] = 0;
    bit185(s);
    printf("%zu\n", strlen(s));
    free(s); free(kod); free(parca); free(y); free(x);
}

// Ölçülen tek sayı 18 basamaklı pozitif tamsayı.
__attribute__((noinline)) static uint64_t sayi(const char *s) {
    if (!HIZLI) return strtoull(s, NULL, 10);
    uint64_t t = 0;
    for (int i = 0; i < 18; i++) {
        unsigned d = s[i] - '0';
        if (d > 9) abort();
        t = t*10 + d;
    }
    return t;
}

static int32_t oge(uint32_t x) {
    for (int j = 0; j < 512; j++) x = x*x+17;
    return (int32_t)x;
}

int main(int argc, char **argv) {
    if (argc != 4) return 1;
    int n = atoi(argv[2]);
    if (n < 4 || n > 1048576) return 1;
    const char *is = argv[1];
    if (!strcmp(is, "matris")) {
        if (n > 1024 || n%4) return 1;
        matris(n);
    } else if (!strcmp(is, "tablo")) {
        if (n > 8192) return 1;
        tablo(n);
    } else if (!strcmp(is, "metin")) metin(n);
    else if (!strcmp(is, "sayi")) {
        if (strlen(argv[3]) != 18) return 1;
        uint64_t s = 0;
        const char *volatile girdi = argv[3];
        bas185(NULL);
        for (int i = 0; i < n; i++) s += sayi(girdi);
        bit185(NULL);
        printf("%" PRId64 "\n", (int64_t)s);
    } else {
        int32_t *a = malloc(4*n);
        int sirala = !strcmp(is, "sirala") || !strcmp(is, "genel");
        for (int i = 0; i < n; i++)
            a[i] = sirala ? (int32_t)(1664525u*i+1013904223u) :
                !strcmp(is, "kume") ? i%(n/2) : i%37-12;
        if (sirala) {
            bas185(a);
            if (HIZLI) taban(a, n);
            else qsort(a, n, sizeof *a, karsilastir);
            bit185(a);
            ozet(a, n);
        } else if (!strcmp(is, "kume")) {
            bas185(a);
            int32_t *b = malloc(4*n);
            int m = 0;
            if (HIZLI) {
                unsigned char *var = calloc(n, 1);
                for (int i = 0; i < n; i++) {
                    if (!var[a[i]]) b[m++] = a[i];
                    var[a[i]] = 1;
                }
                free(var);
            } else for (int i = 0; i < n; i++) {
                int j = 0;
                while (j < m && b[j] != a[i]) j++;
                if (j == m) b[m++] = a[i];
            }
            bit185(b);
            ozet(b, m);
            free(b);
        } else if (!strcmp(is, "esle")) {
            bas185(a);
            int32_t *b = malloc(4*n);
            for (int i = 0; i < n; i++) b[i] = oge(a[i]);
            bit185(b);
            ozet(b, n);
            int64_t s = 0;
            bas185(a);
            for (int i = 0; i < n; i++) s += oge(a[i]);
            bit185(a);
            printf("%" PRId64 "\n", s);
            free(b);
        } else if (!strcmp(is, "dizi")) {
            int64_t s = 0;
            bas185(a);
            for (int i = 0; i < n; i++) s += a[i];
            bit185(a);
            printf("%" PRId64 "\n", s);
            bas185(a);
            int alt = a[0];
            for (int i = 1; i < n; i++) if (a[i] < alt) alt = a[i];
            bit185(a);
            printf("%d\n", alt);
            bas185(a);
            int ust = a[0];
            for (int i = 1; i < n; i++) if (a[i] > ust) ust = a[i];
            bit185(a);
            printf("%d\n", ust);
            bas185(a);
            int32_t *b = malloc(4*n);
            int m = 0;
            for (int i = 0; i < n; i++) {
                if (HIZLI) { b[m] = a[i]; m += a[i] > 2; }
                else if (a[i] > 2) b[m++] = a[i];
            }
            bit185(b);
            ozet(b, m);
            free(b);
        } else return 1;
        free(a);
    }
    return 0;
}
