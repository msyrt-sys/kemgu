/* x86 kullanıcı ELF'inde kesirli32 sabitlerini hesaplamak için gereken
 * yazılım aritmetiği henüz kurulmadı. Bu yola girilirse tanıyla çık.
 */
extern void kdl_yazdir_hata(const char *metin);
extern void sis_cik(long long kod);

_Noreturn void kemgu_kesir_eksik(void)
{
    kdl_yazdir_hata("kemgu: kesirli32 sabit donusumu desteklenmiyor");
    sis_cik(1);
    __builtin_trap();
}

#define KESIR_EKSIK(ad) _Noreturn void ad(void) __attribute__((alias("kemgu_kesir_eksik")));
KESIR_EKSIK(__adddf3)
KESIR_EKSIK(__eqdf2)
KESIR_EKSIK(__fixdfdi)
KESIR_EKSIK(__floatdidf)
KESIR_EKSIK(__gedf2)
KESIR_EKSIK(__gtdf2)
KESIR_EKSIK(__ltdf2)
KESIR_EKSIK(__muldf3)
KESIR_EKSIK(__nedf2)
KESIR_EKSIK(__subdf3)
KESIR_EKSIK(kdl_kesirli_metin)
KESIR_EKSIK(kdl_metin_kesirli)
KESIR_EKSIK(kdl_metin_kesirli_gecerli)
