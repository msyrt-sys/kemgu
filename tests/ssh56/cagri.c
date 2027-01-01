/* KEMGU kullanıcı sistem çağrılarının konak karşılığı. Yalnız SSH istemcisinin kullandıkları.
   Saat ve süreler KAT kat hızlıdır: 12 sn'lik süre sınırı sınamada 12/KAT sn sürer. */
#define _GNU_SOURCE
#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/random.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/time.h>
#include <time.h>
#include <unistd.h>

static int64_t arg_sayi;
static char **arg_yer;

__attribute__((constructor)) static void arg_al(int n, char **v) {
    arg_sayi = n;
    arg_yer = v;   /* Linux: sıfır işaretçisinden sonra ortam gelir, konuktaki düzenin aynısı. */
}

static int64_t sonuc(int64_t r) {
    if (r >= 0) return r;
    return errno == EAGAIN || errno == EWOULDBLOCK ? -110 : -(int64_t)errno;
}

static int64_t bekle(int64_t *p, int64_t adet, int64_t ms) {
    struct pollfd f[16];
    if (adet < 0 || adet > 16 || ms < 0 || ms > 60000) return -22;
    for (int i = 0; i < adet; i++) {
        int64_t m = p[i * 3 + 1];
        f[i].fd = (int)p[i * 3];
        f[i].events = (short)(((m & 1) ? POLLIN : 0) | ((m & 2) ? POLLOUT : 0));
        f[i].revents = 0;
    }
    int r = poll(f, (nfds_t)adet, (int)((ms + KAT - 1) / KAT));
    if (r < 0) return -(int64_t)errno;
    r = 0;
    for (int i = 0; i < adet; i++) {
        int64_t m = ((f[i].revents & (POLLIN | POLLHUP)) ? 1 : 0) | ((f[i].revents & POLLOUT) ? 2 : 0)
                  | ((f[i].revents & (POLLERR | POLLNVAL)) ? 5 : 0);
        m &= p[i * 3 + 1] | 4;
        p[i * 3 + 2] = m;
        r += m != 0;
    }
    return r;
}

int64_t sis_cagir(int64_t no, int64_t a, int64_t b, int64_t c) {
    struct sockaddr_in u = {.sin_family = AF_INET};
    int bir = 1;
    switch (no) {
    case 10: {
        struct timespec t;
        clock_gettime(CLOCK_MONOTONIC, &t);
        return ((int64_t)t.tv_sec * 1000 + t.tv_nsec / 1000000) * KAT / 10;
    }
    case 13: exit((int)a);
    case 41: return sonuc(open((char *)a, b == 7 ? O_WRONLY | O_CREAT | O_APPEND : O_RDONLY, 0600));
    case 42: return sonuc(close((int)a));
    case 43: return sonuc(read((int)a, (void *)b, (size_t)c));
    case 44: return sonuc(write((int)a, (void *)b, (size_t)c));
    case 45: return sonuc(lseek((int)a, b, (int)c));
    case 46: {
        struct stat s;
        if (stat((char *)a, &s) < 0) return -(int64_t)errno;
        ((int64_t *)b)[0] = s.st_size;
        ((int64_t *)b)[1] = S_ISDIR(s.st_mode);
        return 0;
    }
    case 48: return sonuc(mkdir((char *)a, 0700));
    case 74: return sonuc(socket(AF_INET, SOCK_STREAM, 0));
    case 75:
        u.sin_addr.s_addr = htonl((uint32_t)b);
        u.sin_port = htons((uint16_t)c);
        return connect((int)a, (struct sockaddr *)&u, sizeof u) < 0 ? -(int64_t)errno : 0;
    case 76:
        setsockopt((int)a, SOL_SOCKET, SO_REUSEADDR, &bir, sizeof bir);
        u.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
        u.sin_port = htons((uint16_t)b);
        if (bind((int)a, (struct sockaddr *)&u, sizeof u) < 0) return -(int64_t)errno;
        return sonuc(listen((int)a, (int)c));
    case 77: return sonuc(accept((int)a, NULL, NULL));
    case 79: return sonuc(recv((int)a, (void *)b, (size_t)c, 0));
    case 84:
        if (b == 4) {
            int64_t us = c * 1000 / KAT + 1;
            struct timeval t = {.tv_sec = us / 1000000, .tv_usec = us % 1000000};
            return sonuc(setsockopt((int)a, SOL_SOCKET, SO_RCVTIMEO, &t, sizeof t));
        }
        if (b == 5) {
            socklen_t n = sizeof u;
            return getpeername((int)a, (struct sockaddr *)&u, &n) < 0 ? -(int64_t)errno : ntohs(u.sin_port);
        }
        return 0;   /* 1: bağlantı burada engelleyerek kurulur. */
    case 85: return bekle((int64_t *)a, b, c);
    case 87: return sonuc(shutdown((int)a, SHUT_WR));
    case 1000: return sonuc(getrandom((void *)a, (size_t)b, 0));
    case 1001: return arg_sayi;
    case 1002: return (int64_t)arg_yer;
    default: return -38;
    }
}
