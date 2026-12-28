#pragma once
#define _POSIX_C_SOURCE 200809L
#include <ctype.h>
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define ES(a, b) (strcmp((a), (b)) == 0)
static inline FILE *ac(const char *yol, const char *kip) {
    FILE *f = fopen(yol, kip);
    if (!f) {
        perror(yol);
        exit(1);
    }
    return f;
}
static inline void *ayir(size_t n, size_t boy) {
    void *p = calloc(n ? n : 1, boy);
    if (!p)
        exit(1);
    return p;
}
#ifdef _WIN32
/* MinGW'de getline yok. */
static inline int64_t satir_al(char **s, size_t *kap, FILE *f) {
    size_t n = 0;
    int c;
    while ((c = getc(f)) != EOF) {
        if (n + 2 > *kap) {
            size_t yeni = *kap ? *kap * 2 : 128;
            char *p = realloc(*s, yeni);
            if (!p)
                return -1;
            *s = p;
            *kap = yeni;
        }
        (*s)[n++] = (char)c;
        if (c == '\n')
            break;
    }
    if (!n)
        return -1;
    (*s)[n] = 0;
    return (int64_t)n;
}
#else
#define satir_al getline
#endif
static inline int satir(FILE *f, char **s, size_t *kap) {
    int64_t n = satir_al(s, kap, f);
    if (n < 0) {
        if (ferror(f))
            exit(1);
        return 0;
    }
    while (n > 0 && ((*s)[n - 1] == '\n' || (*s)[n - 1] == '\r'))
        (*s)[--n] = 0;
    return 1;
}
static inline char *kirp(char *s) {
    while (isspace((unsigned char)*s))
        s++;
    size_t i = strlen(s);
    while (i && isspace((unsigned char)s[i - 1]))
        s[--i] = 0;
    return s;
}
