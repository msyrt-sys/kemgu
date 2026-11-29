/* Spark yazmaç adresleri sürücünün derleme tanımlarından bağımsızdır. */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>

extern void kdl_uart_16550_mmio_putc(char c);
static unsigned okuma, yazma;
static const uint8_t girdi[] = {0, 0x7f, 0xff};

uint32_t kdl_mmio32_oku(uintptr_t adres) {
    assert(adres == 0x16a00014u);
    assert(okuma / 3 == yazma);
    ++okuma;
    return okuma % 3 == 0 ? 0x20u : 0x01u;
}
void kdl_mmio32_yaz(uintptr_t adres, uint32_t veri) {
    assert(adres == 0x16a00000u);
    assert(yazma < sizeof girdi && okuma == (yazma + 1) * 3);
    assert(veri == girdi[yazma]);
    ++yazma;
}
int main(void) {
    for (unsigned i = 0; i < sizeof girdi; ++i)
        kdl_uart_16550_mmio_putc((char)girdi[i]);
    assert(yazma == 3 && okuma == 9);
    puts("16550 MMIO32: LSR 0x16a00014 x9, THR 0x16a00000 x3");
    return 0;
}
