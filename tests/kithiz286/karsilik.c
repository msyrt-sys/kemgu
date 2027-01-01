// C11 karşılığı yalnız ölçülen girdi alanını kapsar. Bellek iki kolda da bölgeden.
#include "ortak.h"
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static char *kes(B *b, M s, size_t n) {
    char *r = kdl_bolge_ayir(b, n+1);
    memcpy(r, s, n);
    r[n] = 0;
    return r;
}

static D *dizi(B *b, T n) {
    D *r = kdl_bolge_ayir(b, sizeof *r);
    *r = (D){kdl_bolge_ayir(b, 4u*n+1), 0, n, 4, b};
    return r;
}

T karakter286(B *b, M s) {
    T adet = 0;
    size_t n = strlen(s);
    for (size_t i = 0; i < n; ++i) adet += (s[i]&192) != 128;
    return adet;
}

M ayna286(B *b, M s) {
    size_t n = strlen(s), i = n;
    char *r = kdl_bolge_ayir(b, n+1);
    while (i) {
        size_t j = i-1;
        while (j && (s[j]&192) == 128) --j;
        for (size_t k = j; k < i; ++k) r[n-i+k-j] = s[k];
        i = j;
    }
    r[n] = 0;
    return r;
}

T harf286(B *b, M s) {
    size_t n = strlen(s);
    for (size_t i = 0; i < n; ++i) {
        unsigned c = (unsigned char)s[i];
        if ((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z')) continue;
        if (++i == n) return 0;
        unsigned d = (unsigned char)s[i];
        if (c == 195 && (d == 135 || d == 150 || d == 156 || d == 167 || d == 182 || d == 188)) continue;
        if (c == 196 && (d == 158 || d == 159 || d == 176 || d == 177)) continue;
        if (c == 197 && (d == 158 || d == 159)) continue;
        return 0;
    }
    return n != 0;
}

T rakam286(B *b, M s) {
    size_t n = strlen(s);
    for (size_t i = 0; i < n; ++i) if (s[i] < '0' || s[i] > '9') return 0;
    return n != 0;
}

static int bos(char c) { return c == ' ' || c == '\t' || c == '\r' || c == '\n'; }
M sol286(B *b, M s) {
    size_t i = 0, n = strlen(s);
    while (i < n && bos(s[i])) ++i;
    return kes(b, s+i, n-i);
}
M sag286(B *b, M s) {
    size_t n = strlen(s);
    while (n && bos(s[n-1])) --n;
    return kes(b, s, n);
}

// Örtüşmesiz KMP. Sonuç konumları istenmiyorsa yalnız adedi tut.
T say286(B *b, M s, M p) {
    size_t n = strlen(s), m = strlen(p), j = 0;
    if (!m || m > n) return 0;
    size_t *onek = kdl_bolge_ayir(b, m*sizeof *onek);
    onek[0] = 0;
    for (size_t i = 1; i < m; ++i) {
        while (j && p[i] != p[j]) j = onek[j-1];
        j += p[i] == p[j];
        onek[i] = j;
    }
    j = 0;
    T adet = 0;
    for (size_t i = 0; i < n; ++i) {
        while (j && s[i] != p[j]) j = onek[j-1];
        j += s[i] == p[j];
        if (j == m) { ++adet; j = 0; }
    }
    return adet;
}

D *bul286(B *b, M s, M p) {
    T n = strlen(s);
    D *r = dizi(b, n);
    for (T i = 0; i < n; ++i) if (s[i] == *p) r->v[r->n++] = i;
    return r;
}

// Ölçüm kümesi geçerli UTF-8 dizgiler, tırnak, ters bölü ve kısa kaçışlar.
static M ham = "\"\\\n\t\r\b\f", kod = "\"\\ntrbf";
M oku286(B *b, M s) {
    size_t n = strlen(s), j = 0;
    if (n < 2 || *s != '"' || s[n-1] != '"') return "ret";
    char *r = kdl_bolge_ayir(b, n);
    for (size_t i = 1; i < n-1; ++i) {
        unsigned char u = s[i];
        if (u < 32 || u == '"') return "ret";
        if (u == '\\') {
            if (++i == n-1) return "ret";
            M q = strchr(kod, s[i]);
            if (!q) return "ret";
            u = ham[q-kod];
        } else if (u >= 128) {
            int kalan = u < 194 ? -1 : u < 224 ? 1 : u < 240 ? 2 : u < 245 ? 3 : -1;
            if (kalan < 0 || i+kalan >= n-1) return "ret";
            unsigned char v = s[i+1];
            if ((u == 224 && v < 160) || (u == 237 && v >= 160) ||
                (u == 240 && v < 144) || (u == 244 && v >= 144)) return "ret";
            while (kalan--) {
                r[j++] = u;
                u = s[++i];
                if ((u&192) != 128) return "ret";
            }
        }
        r[j++] = u;
    }
    r[j] = 0;
    return r;
}
M yaz286(B *b, M s) {
    size_t n = strlen(s), boy = n+2, j = 0;
    for (size_t i = 0; i < n; ++i) boy += strchr(ham, s[i]) != NULL;
    char *r = kdl_bolge_ayir(b, boy+1);
    r[j++] = '"';
    for (size_t i = 0; i < n; ++i) {
        M q = strchr(ham, s[i]);
        if (q) { r[j++] = '\\'; r[j++] = kod[q-ham]; }
        else r[j++] = s[i];
    }
    r[j++] = '"';
    r[j] = 0;
    return r;
}

M uzanti286(B *b, M s) {
    size_t n = strlen(s);
    for (size_t i = n; i; --i) {
        if (s[i-1] == '/') break;
        if (s[i-1] == '.') return i == 1 || s[i-2] == '/' ? "" : kes(b, s+i, n-i);
    }
    return "";
}

M dosya286(B *b, M s) {
    FILE *f = fopen(s, "rb");
    if (!f) return "ret";
    if (fseek(f, 0, SEEK_END)) abort();
    long n = ftell(f);
    if (n < 0) abort();
    rewind(f);
    char *r = kdl_bolge_ayir(b, n+1);
    if (fread(r, 1, n, f) != (size_t)n || fclose(f)) abort();
    r[n] = 0;
    return strlen(r) == (size_t)n ? r : "ret";
}

// Alttan yukarı kararlı birleştirme.
D *sirala286(B *b, D *d) {
    T n = d->n, *x = d->v, *y = kdl_bolge_ayir(b, 4u*n+1);
    for (T en = 1; en < n; en *= 2) {
        for (T l = 0; l < n; l += 2*en) {
            T m = l+en < n ? l+en : n, son = m+en < n ? m+en : n;
            T i = l, j = m;
            for (T k = l; k < son; ++k)
                y[k] = j == son || (i < m && x[i] <= x[j]) ? x[i++] : x[j++];
        }
        T *t = x; x = y; y = t;
    }
    if (x != d->v) memcpy(d->v, x, 4u*n);
    return d;
}
T sira286(B *b, D *d) {
    for (T i = 1; i < d->n; ++i) if (d->v[i-1] > d->v[i]) return 0;
    return 1;
}
T eslem286(B *b, D *d, D *v, T k) {
    for (T i = 0; i < d->n; ++i) if (d->v[i] == k) return v->v[i];
    return -1;
}
D *sil286(B *b, D *d, T k) {
    D *r = dizi(b, d->n);
    for (T i = 0; i < d->n; ++i) if (d->v[i] != k) r->v[r->n++] = d->v[i];
    return r;
}
D *konum286(B *b, D *d, T k) {
    D *r = dizi(b, d->n);
    for (T i = 0; i < d->n; ++i) if (d->v[i] == k) r->v[r->n++] = i;
    return r;
}
T adet286(B *b, D *d, T k) {
    T r = 0;
    for (T i = 0; i < d->n; ++i) r += d->v[i] == k;
    return r;
}
D *ters286(B *b, D *d) {
    for (T i = 0; i < d->n/2; ++i) {
        T j = d->n-1-i, t = d->v[i];
        d->v[i] = d->v[j]; d->v[j] = t;
    }
    return d;
}
T toplam286(B *b, D *d) {
    int64_t s = 0;
    for (T i = 0; i < d->n; ++i) s += d->v[i];
    if (s < INT_MIN || s > INT_MAX) abort();
    return s;
}
