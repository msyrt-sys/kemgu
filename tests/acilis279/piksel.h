// Dalga 253 girişini ve sonuç kanalını paylaş. Asıl main yerine yalnız
// iki üretim yordamının sınırlarını ve piksel sırasını çalıştır.
#include <stdint.h>
static _Noreturn void sonuc(const char *);
#ifdef __x86_64__
extern void lfb_satir_kopyala(uint64_t, uint64_t, uint64_t, int);
#else
extern int arf_masa_doldur(uint64_t, int, int, int);
#endif

int main(void) {
    // Python ile sınırlar: 2*2*range(65) için en çok 1+64 piksel.
    _Alignas(16) uint32_t hedef[68], kaynak[68];
    for (int i=0; i<68; ++i) kaynak[i] = 0xaf123456u + i*0x10101u;
    for (int x=0; x<2; ++x) for (int y=0; y<2; ++y) for (int n=0; n<=64; ++n) {
        for (int i=0; i<68; ++i) hedef[i] = 0xdeadbeef;
#ifdef __x86_64__
        lfb_satir_kopyala((uintptr_t)(hedef+2+x), (uintptr_t)(kaynak+y), n, 1);
#else
        arf_masa_doldur((uintptr_t)hedef, 2+x, 2+x+n, kaynak[y]&0xffffff);
#endif
        for (int i=0; i<68; ++i) {
            uint32_t beklenen = 0xdeadbeef;
            if (i>=2+x && i<2+x+n) {
#ifdef __x86_64__
                beklenen = kaynak[y+i-2-x]&0xffffff;
#else
                beklenen = kaynak[y]&0xffffff;
#endif
            }
            if (hedef[i]!=beklenen) sonuc("piksel");
        }
    }
    sonuc("PIKSEL279 260");
}
#define main ilkel253_main
