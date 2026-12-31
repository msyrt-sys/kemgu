#include <stdint.h>

extern int32_t tek287(void *, const char *, int);
extern int32_t gec287(void *, const char *, int);
extern int32_t duz287(void *, const char *, int);

int main(void) {
    // 65 + (-1) + 66 = 130. Sonraki iki okuma NUL ve ötesi.
    const char m[] = {'A', (char)255, 'B', 0, 'C', 0};
    if (tek287(0, m, 5) != 130 || gec287(0, m, 5) != 133) return 21;
    if (duz287(0, m, -1) != 3 || duz287(0, m, 1) != 2) return 22;
    if (duz287(0, m, 3) != 3 || duz287(0, m, INT32_MAX) != 3) return 23;
    if (tek287(0, "", 1) || gec287(0, "", 1)) return 24;
    return 0;
}
