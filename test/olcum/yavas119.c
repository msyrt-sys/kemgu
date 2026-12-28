// Yalnız ölçüm deneyi. Gerçek derleyicinin tükettiği kullanıcı süresine
// yüzde 15 CPU işi ekle. Bekleme süresi ve sistem süresi hesaba katılmaz.
#define _DEFAULT_SOURCE
#include <stdint.h>
#include <stdio.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>

static int64_t mikrosaniye(struct rusage r) {
    return (int64_t)r.ru_utime.tv_sec * 1000000 + r.ru_utime.tv_usec;
}

int main(int argc, char **argv) {
    if (argc < 2) return 2;
    pid_t pid = fork();
    if (pid < 0) return 3;
    if (pid == 0) {
        argv[0] = "build/codegen";
        execv(argv[0], argv);
        _exit(127);
    }
    int durum;
    struct rusage r;
    if (wait4(pid, &durum, 0, &r) != pid || !WIFEXITED(durum)) return 4;
    if (WEXITSTATUS(durum)) return WEXITSTATUS(durum);
    int64_t hedef = mikrosaniye(r) * 15 / 100;
    volatile uint32_t x = 1;
    do {
        for (int i = 0; i < 10000; i++) x = x * 33u + 1u;
        if (getrusage(RUSAGE_SELF, &r)) return 5;
    } while (mikrosaniye(r) < hedef);
    return 0;
}
