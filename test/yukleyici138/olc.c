/* Linux wait4: Python'un tepe belleğini ve ölçüm aracının CPU süresini katma. */
#define _GNU_SOURCE
#include <stdio.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>

int main(int argc, char **argv) {
    if (argc < 3) return 2;
    pid_t pid = fork();
    if (pid < 0) return 3;
    if (!pid) {
        execv(argv[1], argv + 1);
        perror("execv");
        _exit(127);
    }
    int durum;
    struct rusage r;
    if (wait4(pid, &durum, 0, &r) != pid || !WIFEXITED(durum)) return 4;
    long us = (r.ru_utime.tv_sec + r.ru_stime.tv_sec) * 1000000L
              + r.ru_utime.tv_usec + r.ru_stime.tv_usec;
    fprintf(stderr, "\nM138 %ld %ld\n", us, r.ru_maxrss);
    return WEXITSTATUS(durum);
}
