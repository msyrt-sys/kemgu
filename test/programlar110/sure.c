// Alt sürecin kendi CPU zamanı ve Linux tepe RSS'i. Derleyici ve kabuk hariç.
#define _DEFAULT_SOURCE
#include "ortak.h"
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>
int main(int argc, char **argv) {
    if (argc < 3)
        return 2;
    pid_t pid = fork();
    if (pid < 0)
        return 3;
    if (!pid) {
        execv(argv[2], argv + 2);
        _exit(127);
    }
    struct rusage r;
    int durum;
    if (wait4(pid, &durum, 0, &r) != pid || !WIFEXITED(durum))
        return 4;
    if (WEXITSTATUS(durum))
        return WEXITSTATUS(durum);
    FILE *f = ac(argv[1], "wb");
    fprintf(f, "%ld %ld\n",
            (r.ru_utime.tv_sec + r.ru_stime.tv_sec) * 1000000L + r.ru_utime.tv_usec +
                r.ru_stime.tv_usec,
            r.ru_maxrss);
    return fclose(f) != 0;
}
