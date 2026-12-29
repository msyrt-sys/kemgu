/* Ölçüm kopyasında ortak başlıkları adresle, eş metinleri içerikle ayır. */
#define _GNU_SOURCE
#include <search.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct { char *veri; int n, kapasite, en; void *bolge; } Dizi;
typedef void (*Gez)(void *, int);
static void *adresler, *icerikler;
static size_t toplam[6];

static int adres(const void *a, const void *b) {
    return ((uintptr_t)a > (uintptr_t)b) - ((uintptr_t)a < (uintptr_t)b);
}
static int icerik(const void *a, const void *b) { return strcmp(a, b); }

static int yeni(const void *p) {
    if (!p || tfind(p, &adresler, adres)) return 0;
    if (!tsearch(p, &adresler, adres)) abort();
    return 1;
}
static void metin(char *s) {
    if (!yeni(s)) return;
    size_t n = strlen(s) + 1;
    toplam[3] += n;
    if (tfind(s, &icerikler, icerik)) toplam[5] += n;
    else if (!tsearch(s, &icerikler, icerik)) abort();
}
static void dizi(Dizi *a, int g, Gez fn) {
    if (!yeni(a)) return;
    if (a->n < 0 || a->kapasite < a->n || a->en < 1) abort();
    toplam[g] += sizeof *a + (size_t)a->kapasite * a->en;
    toplam[4] += (size_t)(a->kapasite - a->n) * a->en;
    if (fn) for (int i = 0; i < a->n; ++i) fn(a->veri + (size_t)i * a->en, g);
}
static void gez_metin(void *p, int g) { (void)g; metin(*(char **)p); }
static void dizi_sayi(void *p, int g) { dizi(*(Dizi **)p, g, NULL); }
static void dizi_metin(void *p, int g) { dizi(*(Dizi **)p, g, gez_metin); }
#include "gez.h"

static void dokunma(void *p) { (void)p; }

void dokum138(Ayr *a) {
    if (a->alt_modul) return;
    gez_Arsiv(&a->arsiv, 2);
    for (int i = 0; i < 6; ++i) fprintf(stderr, "%zu%c", toplam[i], i == 5 ? '\n' : ' ');
    tdestroy(adresler, dokunma);
    tdestroy(icerikler, dokunma);
    adresler = icerikler = NULL;
    memset(toplam, 0, sizeof toplam);
}
