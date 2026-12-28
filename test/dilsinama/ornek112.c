// Yalnız Linux elle ölçümünde. Sinyal işleyicisinde dosya G/Ç veya tahsis yok.
#define _GNU_SOURCE
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <sys/time.h>
#include <ucontext.h>
#include <unistd.h>

static volatile sig_atomic_t adet;
static volatile uintptr_t konum[65536];

static void ornek(int sinyal, siginfo_t *bilgi, void *baglam) {
    (void)sinyal;
    (void)bilgi;
    ucontext_t *u = baglam;
#ifdef __aarch64__
    uintptr_t pc = u->uc_mcontext.pc;
#elif defined(__x86_64__)
    uintptr_t pc = u->uc_mcontext.gregs[REG_RIP];
#else
#error Ornekleyici bu mimariyi desteklemiyor
#endif
    if (adet < 65536) konum[adet++] = pc;
}

__attribute__((constructor)) static void basla(void) {
    struct sigaction a = {.sa_sigaction = ornek, .sa_flags = SA_SIGINFO | SA_RESTART};
    struct itimerval t = {{0, 1000}, {0, 1000}};
    if (sigaction(SIGPROF, &a, NULL) || setitimer(ITIMER_PROF, &t, NULL)) _exit(70);
}

__attribute__((destructor)) static void bitir(void) {
    struct itimerval t = {0};
    if (setitimer(ITIMER_PROF, &t, NULL) || !adet || adet == 65536) _exit(71);
    for (int i = 0; i < adet; ++i)
        fprintf(stderr, "%lx\n", (unsigned long)konum[i]);
}
