/* QEMU'nun disk imajını kalıcılaştırmasını geciktirir (LD_PRELOAD, D-1077).
 * Yalnız adında KEMGU_FLUSH_DOSYA geçen imajı etkiler. Her gecikme stderr'e yazılır. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

int fdatasync(int fd)
{
    char bag[64];
    char yol[4096];
    const char *ms = getenv("KEMGU_FLUSH_MS");
    const char *dosya = getenv("KEMGU_FLUSH_DOSYA");
    int (*asil)(int);

    *(void **)&asil = dlsym(RTLD_NEXT, "fdatasync");
    snprintf(bag, sizeof bag, "/proc/self/fd/%d", fd);
    ssize_t n = readlink(bag, yol, sizeof yol - 1);
    yol[n > 0 ? n : 0] = '\0';
    if (ms && dosya && strstr(yol, dosya)) {
        long s = atol(ms);
        struct timespec sure = { s / 1000, (s % 1000) * 1000000L };
        fprintf(stderr, "YAVAS_FLUSH %s\n", dosya);
        nanosleep(&sure, NULL);
    }
    return asil(fd);
}
