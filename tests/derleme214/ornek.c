/* Linux/glibc. Ana ikilinin metnini her dört baytta bir örnekle.
 * PIE yükleme adresini çıkar. Derleyici ve çalışma zamanı değişmez. */
#define _GNU_SOURCE
#include <link.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

static unsigned short *sayac;
static size_t boy;

static int baslat(struct dl_phdr_info *bilgi, size_t n, void *veri) {
    (void)n;
    (void)veri;
    for (int i = 0; i < bilgi->dlpi_phnum; ++i) {
        const ElfW(Phdr) *p = bilgi->dlpi_phdr + i;
        if (p->p_type == PT_LOAD && (p->p_flags & PF_X)) {
            boy = (p->p_vaddr + p->p_memsz + 3) / 4;
            sayac = calloc(boy, sizeof *sayac);
            if (!sayac || profil(sayac, boy * sizeof *sayac, bilgi->dlpi_addr, 32768))
                abort();
            return 1;
        }
    }
    return 1;
}

__attribute__((constructor)) static void ac(void) {
    dl_iterate_phdr(baslat, NULL);
}

__attribute__((destructor)) static void kapat(void) {
    if (!sayac || profil(sayac, 0, 0, 0)) abort();
    for (size_t i = 0; i < boy; ++i)
        if (sayac[i]) fprintf(stderr, "%zx %u\n", 4 * i, sayac[i]);
    free(sayac);
}
