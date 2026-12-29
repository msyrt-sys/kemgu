// Linux/glibc teşhisi. Yalnız ölçüm ikilisine bağlanır.
// --wrap doğrudan çalışma zamanı çağrılarını, mallinfo2 libc içini de sayar.
#include <inttypes.h>
#include <malloc.h>
#include <stdio.h>
#include <string.h>
#include "kdl_bolge.h"

static uint64_t al, birak, ac, kapat, girdi, parca, boy;
extern void *__real_malloc(size_t);
extern void *__real_calloc(size_t, size_t);
extern void *__real_realloc(void *, size_t);
extern void __real_free(void *);
extern uint64_t __real_kdl_dosya_ac(const char *, const char *);
extern void __real_kdl_dosya_kapat(uint64_t);

void *__wrap_malloc(size_t n) {
    void *p = __real_malloc(n);
    al += p != NULL;
    return p;
}
void *__wrap_calloc(size_t n, size_t b) {
    void *p = __real_calloc(n, b);
    al += p != NULL;
    // KDL_YUVA_PARCA, runtime/kdl_runtime.c
    if (p && n == 1024) { parca++; boy = b; }
    return p;
}
void *__wrap_realloc(void *eski, size_t n) {
    int vardi = eski != NULL;
    void *p = __real_realloc(eski, n);
    al += p != NULL;
    birak += vardi && (p || !n);
    return p;
}
void __wrap_free(void *p) {
    birak += p != NULL;
    __real_free(p);
}

// ls_oku girişinde önceki isteğin tahliyesi bitmiştir.
uint64_t __wrap_kdl_dosya_ac(const char *yol, const char *kip) {
    uint64_t h = __real_kdl_dosya_ac(yol, kip);
    if (h && !strcmp(yol, "-") && !strcmp(kip, "okuma")) {
        girdi = h;
        if (++ac % 1000 == 0) {
            struct mallinfo2 m = mallinfo2();
            fprintf(stderr, "S168 %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64
                    " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64
                    " %zu %zu\n", ac, kapat, al, birak, parca, boy,
                    kdl_bolge_olustur_sayisi, kdl_bolge_serbest_sayisi,
                    kdl_bolge_canli_bayt, m.uordblks, m.fordblks);
        }
    }
    return h;
}
void __wrap_kdl_dosya_kapat(uint64_t h) {
    // Standart girdinin tek etkin tutamacı en son açılan okumadır.
    __real_kdl_dosya_kapat(h);
    if (h && h == girdi) { kapat++; girdi = 0; }
}
