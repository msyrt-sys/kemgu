/* Firmware'in kurduğu hat hızı korunur. Kayma bayt adresine uygulanır,
 * veri sayfasındaki UART yazmaçlarına yalnız 32 bitlik MMIO erişimi yapılır. */
#include <stdint.h>

#ifndef KDL_16550_TABAN
#error "KDL_16550_TABAN gerekli"
#endif
#ifndef KDL_16550_KAYMA
#error "KDL_16550_KAYMA gerekli"
#endif
_Static_assert(KDL_16550_KAYMA >= 0 && KDL_16550_KAYMA <= 6, "geçersiz yazmaç kayması");

#ifdef KEMGU_UART_MOCK
extern uint32_t kdl_mmio32_oku(uintptr_t adres);
extern void kdl_mmio32_yaz(uintptr_t adres, uint32_t veri);
#elif defined(KEMGU_BARE_METAL) && defined(__aarch64__)
static uint32_t kdl_mmio32_oku(uintptr_t adres) {
    return *(volatile uint32_t *)adres;
}
static void kdl_mmio32_yaz(uintptr_t adres, uint32_t veri) {
    *(volatile uint32_t *)adres = veri;
}
#else
#error "ARM64 çıplak metal ya da KEMGU_UART_MOCK seçilmeli"
#endif

void kdl_uart_16550_mmio_putc(char c) {
    uintptr_t taban = (uintptr_t)KDL_16550_TABAN;
    uintptr_t durum = taban + ((uintptr_t)5 << KDL_16550_KAYMA);
    while ((kdl_mmio32_oku(durum) & 0x20u) == 0u) {
    }
    kdl_mmio32_yaz(taban, (uint8_t)c);
}
