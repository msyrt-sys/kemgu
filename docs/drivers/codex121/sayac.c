// Linux deney ikilisinde her örneği yürütülen komut adresine say.
// Asıl süre ölçümleri bu sayacı içermeyen ikilide yapılır.
#define _GNU_SOURCE
#include <signal.h>
#include <link.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/time.h>
#include <ucontext.h>

static uintptr_t taban, son;
static int adres(struct dl_phdr_info *bilgi, size_t boy, void *veri) {
    (void)boy;
    (void)veri;
    taban = bilgi->dlpi_addr;
    for (size_t i = 0; i < bilgi->dlpi_phnum; ++i) {
        const ElfW(Phdr) *p = &bilgi->dlpi_phdr[i];
        if (p->p_type == PT_LOAD && (p->p_flags & PF_X)) son = p->p_vaddr + p->p_memsz;
    }
    return 1;
}
static volatile sig_atomic_t sayac[1 << 20];
static volatile sig_atomic_t dis;

static void tik(int sinyal, siginfo_t *bilgi, void *baglam) {
    (void)sinyal;
    (void)bilgi;
    ucontext_t *u = baglam;
#ifdef __aarch64__
    uintptr_t pc = u->uc_mcontext.pc;
#else
    uintptr_t pc = u->uc_mcontext.gregs[REG_RIP];
#endif
    uintptr_t i = (pc - taban) / 4;
    if (i < sizeof sayac / sizeof *sayac) sayac[i]++;
    else dis++;
}

__attribute__((constructor)) static void basla(void) {
    struct sigaction a = {.sa_sigaction = tik, .sa_flags = SA_SIGINFO | SA_RESTART};
    struct itimerval t = {{0, 1000}, {0, 1000}};
    dl_iterate_phdr(adres, NULL);
    if (!son || son >= sizeof sayac ||
        sigaction(SIGPROF, &a, NULL) || setitimer(ITIMER_PROF, &t, NULL)) abort();
}

__attribute__((destructor)) static void bitir(void) {
    struct itimerval t = {0};
    if (setitimer(ITIMER_PROF, &t, NULL)) abort();
    fprintf(stderr, "dis %d\n", dis);
    for (size_t i = 0; i < sizeof sayac / sizeof *sayac; ++i)
        if (sayac[i]) fprintf(stderr, "%zx %d\n", i * 4, sayac[i]);
}
