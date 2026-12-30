// 204 ile aynı dizi başlığı. Panikte yalnız o ana kadarki yazmaları bildir.
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

typedef struct { uint32_t *veri; int boy, kapasite, en; void *bolge; } Dizi;
extern uint32_t maske211(void *, Dizi *, int), yarim211(void *, Dizi *, int);
extern int64_t secim211(void *, int);
extern void iz211(void *, Dizi *, Dizi *, int), ters211(void *, Dizi *, Dizi *, int);

static uint32_t iz[16];

static void bildir(int sinyal) {
    (void)sinyal;
    if (write(STDOUT_FILENO, iz, sizeof iz) != sizeof iz) _exit(3);
    // SIGABRT alındı. Çekirdek dökümü beklemeden ayırt edilebilir bir kodla çık.
    _exit(86);
}

int main(int argc, char **argv) {
    uint32_t v[32];
    Dizi a = {v, 32, 32, 4, NULL}, b = {iz, 16, 16, 4, NULL};
    if (argc == 3) {
        for (int j = 0; j < 32; ++j) v[j] = j;
        signal(SIGABRT, bildir);
        if (argv[1][0] == 'm') {
            a.boy = atoi(argv[2]);
            iz211(NULL, &a, &b, 16);
        } else {
            b.boy = atoi(argv[2]);
            ters211(NULL, &a, &b, 32);
        }
        return 4;
    }
    uint32_t tohum = 211;
    for (int i = 0; i < 100000; ++i) {
        for (int j = 0; j < 32; ++j) {
            tohum = tohum*1664525u+1013904223u;
            v[j] = tohum;
        }
        int n = (int)((tohum >> 8) % 36)-3;
        uint32_t m = 0, y = 0;
        int64_t s = 0;
        for (int j = 0; j < n; ++j) {
            m += v[(j*5+1)%8];
            s += j%3 == 0 ? 8589934592LL+j : -1;
        }
        for (int j = 0; j < n/2; ++j) y += v[n-1-j];
        if (maske211(NULL, &a, n) != m || yarim211(NULL, &a, n) != y ||
            secim211(NULL, n) != s) return 1;
        iz211(NULL, &a, &a, 16);
        for (int j = 0; j < 8; ++j) if (v[j+8] != v[j]+1) return 2;
    }
    a.boy = 2;
    if (maske211(NULL, &a, 1) != v[1]) return 5;
    _Alignas(uint32_t) uint8_t dar[] = {1,2,3,4,5,6,7,8};
    Dizi d = {(void *)dar, 8, 8, 1, NULL};
    if (maske211(NULL, &d, 8) != 36 || yarim211(NULL, &d, 8) != 26) return 6;
    puts("100000 eşlik geçti");
}
