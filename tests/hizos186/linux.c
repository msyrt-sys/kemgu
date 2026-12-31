// Yalnız geçici ölçüm dizininde çalışır. Süreler ham iş kümesi başına ns.
#define _GNU_SOURCE
#include <arpa/inet.h>
#include <assert.h>
#include <dirent.h>
#include <fcntl.h>
#include <netinet/tcp.h>
#include <sched.h>
#include <spawn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/syscall.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static unsigned char veri[1048576];
static long simdi(void) {
    struct timespec t;
    assert(clock_gettime(CLOCK_MONOTONIC_RAW, &t) == 0);
    return t.tv_sec * 1000000000L + t.tv_nsec;
}

static void bildir(const char *ad, long bas) {
    printf("%s %ld\n", ad, simdi() - bas);
}

static void dosya(const char *yol, int boy, const char *ilk, const char *tekrar) {
    for (int i = 0; i < 2; i++) {
        int f = open(yol, O_RDONLY);
        assert(f >= 0);
        if (!i) {
            assert(fsync(f) == 0);
            assert(posix_fadvise(f, 0, 0, POSIX_FADV_DONTNEED) == 0);
        }
        memset(veri, 0, boy);
        int adim = boy < 16384 ? boy : 16384;
        long bas = simdi();
        for (int j = 0; j < boy; j += adim)
            assert(read(f, veri + j, adim) == adim);
        bildir(i ? tekrar : ilk, bas);
        assert(read(f, veri, 1) == 0 && close(f) == 0);
        for (int j = 0; j < boy; j++)
            assert(veri[j] == (unsigned char)(j + j / 4096));
    }
}

static void bekle(pid_t pid) {
    int kod;
    assert(pid > 0 && waitpid(pid, &kod, 0) == pid && kod == 0);
}

static void aktar(int yaz, int oku, int tcp) {
    long bas = 0;
    for (int i = 0; i <= (tcp ? 16 : 64); i++) {
        if (i == 1) bas = simdi();
        veri[0] = i;
        assert(write(yaz, veri, 1) == 1 && read(oku, veri+1, 1) == 1 && veri[1] == i);
    }
    bildir(tcp ? "tcp" : "boru", bas);
    for (int i = 0; i < 4096; i++) veri[i] = i;
    bas = simdi();
    for (int i = 0; i < (tcp ? 8 : 64); i++) {
        if (!tcp) veri[0] = i;
        assert(write(yaz, veri, 4096) == 4096);
    }
    assert(read(oku, veri, 1) == 1 && veri[0] == (tcp ? 255 : 63));
    bildir(tcp ? "tcp_akis" : "boru_akis", bas);
}

static void boru(void) {
    int a[2], b[2];
    assert(pipe(a) == 0 && pipe(b) == 0);
    pid_t pid = fork();
    assert(pid >= 0);
    if (!pid) {
        close(a[1]);
        close(b[0]);
        for (int i = 0; i <= 64; i++) {
            assert(read(a[0], veri, 1) == 1 && veri[0] == i);
            assert(write(b[1], veri, 1) == 1);
        }
        for (int i = 0; i < 64; i++) {
            assert(read(a[0], veri, 4096) == 4096);
            assert(veri[0] == i && veri[4095] == 255);
        }
        assert(write(b[1], veri, 1) == 1);
        _exit(0);
    }
    close(a[0]);
    close(b[1]);
    aktar(a[1], b[0], 0);
    close(a[1]);
    close(b[0]);
    bekle(pid);
}

int main(int argc, char **argv) {
    if (argc == 1) return 0;
    assert(argc == 3 && sysconf(_SC_PAGESIZE) == 4096);
    cpu_set_t tek;
    CPU_ZERO(&tek);
    CPU_SET(atoi(argv[2]), &tek);
    assert(sched_setaffinity(0, sizeof tek, &tek) == 0);
    pid_t kim = getpid();
    long bas = simdi();
    for (int i = 0; i < 8192; i++) assert(syscall(SYS_getpid) == kim);
    bildir("pid", bas);
    volatile unsigned char *p = mmap(NULL, 128*4096, PROT_READ|PROT_WRITE,
                                    MAP_ANONYMOUS|MAP_PRIVATE, -1, 0);
    assert(p != MAP_FAILED);
    bas = simdi();
    for (int i = 0; i < 128; i++) {
        assert(p[i*4096] == 0);
        p[i*4096] = 186;
    }
    bildir("sayfa", bas);
    assert(munmap((void *)p, 128*4096) == 0);
    bas = simdi();
    for (int i = 0; i < 8; i++) {
        pid_t pid;
        char *args[] = {argv[0], NULL};
        assert(posix_spawn(&pid, argv[0], NULL, NULL, args, environ) == 0);
        bekle(pid);
    }
    bildir("surec", bas);
    boru();
    dosya("veri/k", 4096, "k_ilk", "k_tekrar");
    dosya("veri/b", 1048576, "b_ilk", "b_tekrar");
    bas = simdi();
    for (int i = 0; i < 8; i++) {
        DIR *d = opendir("liste");
        assert(d);
        int n = 0;
        struct dirent *e;
        while ((e = readdir(d)))
            if (e->d_name[0] != '.') n++;
        assert(n == 16 && closedir(d) == 0);
    }
    bildir("dizin", bas);
    bas = simdi();
    for (int i = 0; i < 4; i++) {
        int f = open("yeni", O_CREAT|O_EXCL|O_WRONLY, 0600);
        assert(f >= 0 && close(f) == 0 && unlink("yeni") == 0);
    }
    bildir("olustur_sil", bas);
    int dizin = open(".", O_DIRECTORY|O_RDONLY);
    assert(dizin >= 0);
    bas = simdi();
    for (int i = 0; i < 4; i++) {
        int f = open("yeni", O_CREAT|O_EXCL|O_WRONLY, 0600);
        assert(f >= 0 && close(f) == 0 && fsync(dizin) == 0);
        assert(unlink("yeni") == 0 && fsync(dizin) == 0);
    }
    bildir("kalici", bas);
    assert(close(dizin) == 0);
    int fd = socket(AF_INET, SOCK_STREAM, 0);
    struct sockaddr_in a = {.sin_family = AF_INET, .sin_port = htons(atoi(argv[1])),
                            .sin_addr.s_addr = htonl(INADDR_LOOPBACK)};
    assert(fd >= 0 && connect(fd, (struct sockaddr *)&a, sizeof a) == 0);
    int ac = 1;
    assert(setsockopt(fd, IPPROTO_TCP, TCP_NODELAY, &ac, sizeof ac) == 0);
    aktar(fd, fd, 1);
    assert(close(fd) == 0);
    return 0;
}
