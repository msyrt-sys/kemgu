// wait4'ü küçük bir süreçten çağırarak Python'un tepe RSS'ini dışarıda tut.
#define _GNU_SOURCE
#include <stdio.h>
#include <sys/wait.h>
#include <sys/resource.h>
#include <unistd.h>

int main(int argc, char **argv) {
    if (argc < 2) return 2;
    pid_t p = fork();
    if (p < 0) return 3;
    if (!p) {
        alarm(30);
        execv(argv[1], argv + 1);
        _exit(127);
    }
    int durum;
    struct rusage r;
    if (wait4(p, &durum, 0, &r) != p) return 4;
    if (!WIFEXITED(durum)) return 128 + WTERMSIG(durum);
    fprintf(stderr, "%ld %ld %ld\n",
            r.ru_utime.tv_sec * 1000000L + r.ru_utime.tv_usec,
            r.ru_stime.tv_sec * 1000000L + r.ru_stime.tv_usec, r.ru_maxrss);
    return WEXITSTATUS(durum);
}
