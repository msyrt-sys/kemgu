// Ana görev bütün işçileri birleştirdikten sonra oku.
#include <inttypes.h>
#include <stdio.h>
extern uint64_t say185_oku, say185_yaz, say185_yukle, say185_sakla, say185_carp,
    say185_sec, say185_esit, say185_gorev, say185_katil, say185_metin, say185_buyu;
__attribute__((destructor)) static void yaz(void) {
    uint64_t olay[] = {say185_oku, say185_yaz, say185_yukle, say185_sakla, say185_carp,
                       say185_sec, say185_esit, say185_gorev, say185_katil, say185_metin, say185_buyu};
    for (unsigned i = 0; i < sizeof olay / sizeof *olay; i++)
        fprintf(stderr, "%" PRIu64 " ", olay[i]);
    fputc('\n', stderr);
}
