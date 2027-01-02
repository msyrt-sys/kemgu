/* İşlemi ayrı bir yığında koşturur, sonra sürecin yazılabilir belleğinin tümünde gizli ara değerleri arar.
 *   sizinti KİTAPLIK.so SİMGE ÇÖZ ANAHTAR IV AAD VERİ ad=iğne...
 * İğneler sekiz bayt, tümleyenleriyle verilir ki düzeneğin kendi kopyası bulunmasın.
 * Çıktı: dönen boy, sonra bulunan her iğnenin adı ve yeri. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ucontext.h>

typedef struct { void *v; int32_t n, kap, en; void *b; } D;
typedef D *(*F)(void *, D *, D *, D *, D *, int32_t);
enum { YIGIN = 1 << 18, IGNE = 128 };
static F f;
static D a[4], *volatile son;
static void *bolge;
static int coz;
static ucontext_t ana, alt;
static _Alignas(64) uint8_t yigin[YIGIN];

static int hex(uint8_t *o, const char *s) {
    int n = 0;
    unsigned v;
    for (; s[0] && s[1] && sscanf(s, "%2x", &v) == 1; s += 2) o[n++] = (uint8_t)v;
    return n;
}
static void git(void) { son = f(bolge, &a[0], &a[1], &a[2], &a[3], coz); }

int main(int n, char **v) {
    if (n < 9 || n - 8 > IGNE) return 2;
    void *h = dlopen(v[1], RTLD_NOW);
    if (!h) { fprintf(stderr, "%s\n", dlerror()); return 2; }
    f = (F)dlsym(h, v[2]);
    void *(*ac)(void) = (void *(*)(void))dlsym(h, "kdl_bolge_olustur");
    if (!f || !ac) return 2;
    coz = atoi(v[3]);
    for (int i = 0; i < 4; i++) {
        uint8_t *p = malloc(4096);
        if (!p || strlen(v[4 + i]) > 8192) return 2;
        int k = hex(p, v[4 + i]);
        a[i] = (D){ p, k, k, 1, 0 };
    }
    uint64_t igne[IGNE];
    const char *ad[IGNE];
    int adet = 0;
    for (int i = 8; i < n; i++) {
        char *e = strchr(v[i], '=');
        if (!e) return 2;
        *e = 0;
        ad[adet] = v[i];
        if (hex((uint8_t *)&igne[adet++], e + 1) != 8) return 2;
    }
    bolge = ac();
    getcontext(&alt);
    alt.uc_stack.ss_sp = yigin;
    alt.uc_stack.ss_size = YIGIN;
    alt.uc_link = &ana;
    makecontext(&alt, git, 0);
    swapcontext(&ana, &alt);
    printf("%d\n", son->n);
    FILE *m = fopen("/proc/self/maps", "r");
    char s[512], izin[8];
    uint64_t b, e, bakilan = 0;
    if (!m) return 2;
    while (fgets(s, sizeof s, m)) {
        if (sscanf(s, "%" SCNx64 "-%" SCNx64 " %7s", &b, &e, izin) != 3 || izin[0] != 'r' || izin[1] != 'w') continue;
        bakilan += e - b;
        for (uint64_t p = b; p + 8 <= e; p++) {
            uint64_t x;
            memcpy(&x, (const void *)(uintptr_t)p, 8);
            for (int i = 0; i < adet; i++) {
                if (x != ~igne[i]) continue;
                uint64_t t = (uint64_t)(uintptr_t)yigin;
                printf("%s %s\n", ad[i], p >= t && p < t + YIGIN ? "yığın" : "öbek");
            }
        }
    }
    fclose(m);
    return bakilan < YIGIN ? 3 : 0;
}
