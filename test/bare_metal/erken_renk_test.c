#include "../../boot/erken_renk.h"
#include <stdio.h>

int main(void) {
    uint64_t b[40] = {0};
    if (renk(b,0xf02107) != 0x0721f0) return 1;
    b[35] = 1;
    if (renk(b,0xf02107) != 0xf02107 || piksel_bayti(b) != 4) return 2;
    b[35] = 2;
    b[36] = 0xf800; b[37] = 0x7e0; b[38] = 0x1f;
    if (renk(b,0xff8000) != 0xfc00 || piksel_bayti(b) != 2) return 3;
    b[36] = 0x000000ff; b[37] = 0x00ff0000; b[38] = 0x0000ff00; b[39] = 0xff000000;
    if (renk(b,0x112233) != 0x223311 || piksel_bayti(b) != 4) return 4;
    puts("GOP RGB, BGR, RGB565 ve sıra dışı kanal maskeleri doğrulandı");
    return 0;
}
