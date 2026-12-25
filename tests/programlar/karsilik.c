// Yalnız basarim.py'nin ürettiği geçerli girdilerin hesap yolları.
// Genel komut satırı aracı olarak kullanılmaz.
#define _POSIX_C_SOURCE 200809L
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void desen(char *p) {
    char *s = strchr(p, '\n');
    *s++ = 0;
    int n = (int)strlen(p) / 2;
    int *a = calloc(n+1, sizeof(int)), *b = calloc(n+1, sizeof(int));
    a[0] = 1;
    for (int j = 0; j < n; ++j)
        a[j+1] = a[j] && p[2*j+1] != '+';
    for (; *s; ++s) {
        b[0] = 0;
        for (int j = 0; j < n; ++j) {
            int k = p[2*j+1];
            b[j+1] = (k != '+' && b[j]) ||
                (*s == p[2*j] && (a[j] || (k != '?' && a[j+1])));
        }
        int *tmp = a;
        a = b;
        b = tmp;
    }
    printf("%d\n", a[n]);
    free(a);
    free(b);
}

static int satirlar(char *s, char **d) {
    int n = 0;
    for (char *p = strtok(s, "\n"); p; p = strtok(NULL, "\n")) d[n++] = p;
    return n;
}

static void fark(char *s) {
    char *a[1024], *b[1024], *sag = strchr(s, 30);
    *sag++ = 0;
    int m = satirlar(s, a), n = satirlar(sag, b);
    int (*d)[n+1] = calloc(m+1, sizeof(*d));
    for (int i = m-1; i >= 0; --i) {
        for (int j = n-1; j >= 0; --j) {
            d[i][j] = !strcmp(a[i], b[j]) ? 1 + d[i+1][j+1]
                : d[i+1][j] >= d[i][j+1] ? d[i+1][j] : d[i][j+1];
        }
    }
    int i = 0, j = 0;
    while (i < m || j < n) {
        if (i < m && j < n && !strcmp(a[i], b[j])) {
            printf(" %s\n", a[i++]);
            j++;
        } else if (i < m && (j == n || d[i+1][j] >= d[i][j+1])) {
            printf("-%s\n", a[i++]);
        } else printf("+%s\n", b[j++]);
    }
    free(d);
}

typedef struct { int no, gelis, sure, on; } Is;
static long long durum;
static int cek(int n) {
    durum = durum * 48271 % 2147483647;
    return durum % n;
}

static int once(Is a, Is b) {
    return a.on * 100001 + a.no < b.on * 100001 + b.no;
}

static void zaman(char *s) {
    int adet;
    if (sscanf(s, "%lld%d", &durum, &adet) != 2) exit(2);
    Is *d = calloc(adet, sizeof(Is)), *q = calloc(adet, sizeof(Is));
    int gelis = 0, n = 0, saat = 0, mesgul = 0, uzun = 0, kuyruk = 0;
    long long toplam = 0, iz = 0;
    for (int i = 0; i < adet; ++i) {
        gelis += cek(8);
        int sure = 1 + cek(9);
        d[i] = (Is){i, gelis, sure, cek(5)};
    }
    int i = 0;
    while (i < adet || n) {
        if (!n && saat < d[i].gelis) saat = d[i].gelis;
        while (i < adet && d[i].gelis <= saat) {
            int j = n++;
            while (j && once(d[i], q[(j-1)/2])) {
                q[j] = q[(j-1)/2];
                j = (j-1)/2;
            }
            q[j] = d[i++];
        }
        if (n > kuyruk) kuyruk = n;
        Is x = q[0], son = q[--n];
        int k = 0;
        while (2*k+1 < n) {
            int j = 2*k+1;
            if (j+1 < n && once(q[j+1], q[j])) j++;
            if (!once(q[j], son)) break;
            q[k] = q[j];
            k = j;
        }
        q[k] = son;
        int bekle = saat - x.gelis;
        toplam += bekle;
        if (bekle > uzun) uzun = bekle;
        saat += x.sure;
        mesgul += x.sure;
        iz = (iz * 131 + x.no) % 1000000007;
    }
    printf("%d %d %lld %d %d %lld\n", saat, mesgul, toplam, uzun, kuyruk, iz);
    free(q);
    free(d);
}

static int f[512], sol[512], sag[512], uzunluk[256], adet, kalan, birikim;
static unsigned kod[256];

static void bitler(unsigned x, int n) {
    for (int i = n-1; i >= 0; --i) {
        birikim = 2*birikim + ((x >> i) & 1);
        if (++kalan == 4) {
            putchar("0123456789abcdef"[birikim]);
            birikim = kalan = 0;
        }
    }
}

static int enaz(void) {
    int j = -1;
    for (int i = 0; i < adet; ++i)
        if (f[i] && (j < 0 || f[i] < f[j])) j = i;
    return j;
}

static void agac(int j, unsigned on, int n) {
    bitler(j < 256, 1);
    if (j < 256) {
        bitler(j, 8);
        kod[j] = on;
        uzunluk[j] = n;
    } else {
        agac(sol[j], 2*on, n+1);
        agac(sag[j], 2*on+1, n+1);
    }
}

static void sikistir(char *s) {
    int n = (int)strlen(s), m = 0;
    unsigned char *d = malloc(n);
    for (int i = 0; i < n;) {
        int uzun = 0, uzak = 0;
        for (int j = 1; j <= i && j <= 255 && uzun < 255; ++j) {
            int k = 0;
            while (k < 255 && i+k < n && s[i+k] == s[i+k-j]) ++k;
            if (k > uzun) { uzun = k; uzak = j; }
        }
        if (uzun > 3) {
            d[m++] = 0;
            d[m++] = uzak;
            d[m++] = uzun;
            i += uzun;
        } else d[m++] = s[i++];
    }
    for (int i = 0; i < m; ++i) ++f[d[i]];
    adet = 256;
    bitler(m, 17);
    for (;;) {
        int a = enaz(), v = f[a];
        f[a] = 0;
        int b = enaz();
        if (b < 0) { agac(a, 0, 0); break; }
        sol[adet] = a;
        sag[adet] = b;
        f[adet++] = v + f[b];
        f[b] = 0;
    }
    for (int i = 0; i < m; ++i) bitler(kod[d[i]], uzunluk[d[i]]);
    if (kalan) bitler(0, 4-kalan);
    putchar('\n');
    free(d);
}

// Aynı iki görev ve 64 öğeli sınırlı kanal.
static int boy, kay, tampon[64], bas, dolu;
static pthread_mutex_t kilit = PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t haber = PTHREAD_COND_INITIALIZER;

static int piksel(int i) {
    int x = 2*(i%boy)+1-boy, y = 2*(i/boy)+1-boy;
    int z = 9999, renk = (12<<16) | (22<<8) | (40 + i/boy*80/boy);
    for (int j = 0; j < 2; ++j) {
        int a = (j ? boy/3 : kay)-x, b = (j ? boy/4 : 0)-y;
        int r = boy/2, d = r*r - a*a - b*b;
        if (d < 0) continue;
        int alt = 0, ust = 1024;
        while (ust-alt > 1) {
            int t = (ust+alt)/2;
            if (t*t <= d) alt = t;
            else ust = t;
        }
        int yeni = boy + (j ? boy/3 : 0) - alt;
        if (yeni >= z) continue;
        z = yeni;
        int u = a + 2*b + 2*alt, l = 24 + (u > 0 ? 231*u/(3*r) : 0);
        renk = ((j ? l/4 : l)<<16) | ((l/2)<<8) | (j ? l : l/4);
    }
    return renk;
}

static void *uret(void *arg) {
    for (int i = 1; i < boy*boy; i += 2) {
        int x = piksel(i);
        pthread_mutex_lock(&kilit);
        while (dolu == 64) pthread_cond_wait(&haber, &kilit);
        tampon[(bas+dolu++)%64] = x;
        pthread_cond_signal(&haber);
        pthread_mutex_unlock(&kilit);
    }
    return arg;
}

static void isin(char *s) {
    pthread_t t;
    if (sscanf(s, "%d%d", &boy, &kay) != 2 || pthread_create(&t, NULL, uret, NULL)) exit(2);
    printf("P3\n%d %d\n255\n", boy, boy);
    for (int i = 0; i < boy*boy; ++i) {
        int x;
        if (i%2) {
            pthread_mutex_lock(&kilit);
            while (!dolu) pthread_cond_wait(&haber, &kilit);
            x = tampon[bas++ % 64];
            dolu--;
            pthread_cond_signal(&haber);
            pthread_mutex_unlock(&kilit);
        } else x = piksel(i);
        printf("%d %d %d\n", x>>16, (x>>8)&255, x&255);
    }
    pthread_join(t, NULL);
}

int main(int argc, char **argv) {
    if (argc != 3) return 2;
    if (!strcmp(argv[1], "zaman")) zaman(argv[2]);
    else if (!strcmp(argv[1], "isin")) isin(argv[2]);
    else if (!strcmp(argv[1], "desen")) desen(argv[2]);
    else if (!strcmp(argv[1], "sikistir")) sikistir(argv[2]+1);
    else if (!strcmp(argv[1], "fark")) fark(argv[2]);
    else return 2;
    return 0;
}
