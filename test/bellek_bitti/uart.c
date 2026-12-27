/* [D-1142] Çekirdek paniğinin konaktaki karşılığı: UART baytı standart hataya gider. `kem_panik` satırdan sonra sonsuza
 * kadar bekler; burada satır sonu süreci konak paniğinin koduyla (134) bitirir. */
#include <stdint.h>
#include <unistd.h>
void kem_uart_bayt(int32_t b) {
    char c = (char)b;
    if (write(2, &c, 1) != 1 || c == '\n') _exit(134);
}
