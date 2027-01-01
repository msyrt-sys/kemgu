// Sabit süre kanıtı (AArch64 Linux): işlem, yalnız gizli girdisi farklı iki süreçte tek tek komut yürütülür. Bütün komut adresleri,
// bütün yükleme/saklama adres yazmaçları, bölme işlenenleri ve koşullu
// seçim bayrakları özetlenir; özet gizliden bağımsız olmalıdır. Adres rasgeleliği kapalıdır.
//   iz KİTAPLIK.so GİZLİ_SAYISI
#include <dlfcn.h>
#include <elf.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/personality.h>
#include <sys/ptrace.h>
#include <sys/uio.h>
#include <sys/user.h>
#include <sys/wait.h>
#include <unistd.h>
#include <signal.h>

typedef struct { void *v; int32_t n, kap, en; void *b; } D;
static const char *AD[] = { "x25519", "açık anahtar", "imza", "akış 2100 B", "Poly1305 300 B", "AEAD 700 B", "SHA-512 300 B",
    "SHA-256 300 B", "HMAC-SHA-256 300 B", "HKDF 42 B", "AES-GCM kapama", "AES-GCM açma", "AES-GCM ret", "TLS GCM kapama", "TLS GCM açma", "TLS GCM ret",
    "SSH kapama", "SSH açma", "SSH ret",
    "kontrol: gizli indis", "kontrol: gizli dal", "kontrol: gizli seçim", "kontrol: gizli bölen" };
enum { GCM = 10, KONTROL = 19, IS = KONTROL + 4 };
static volatile uint8_t tablo[4096]; static volatile int son;

static void cocuk(const char *yol, int is, int tohum) {
    static uint8_t t[32], m[2100], c[2100]; static uint32_t e[4], iv[3] = { 1, 2, 3 };
    uint64_t r = 0x9e3779b97f4a7c15ULL * (uint64_t)(tohum + 1);
    for (int i = 0; i < 2132; i++) {
        r ^= r << 13; r ^= r >> 7; r ^= r << 17;
        uint8_t v = tohum == 0 ? 0 : tohum == 1 ? 255 : (uint8_t)r;      // iki uç, sonra rastgele
        if (i < 32) t[i] = v; else m[i - 32] = v;
    }
    void *h = dlopen(yol, RTLD_NOW);
    if (!h) { fprintf(stderr, "%s\n", dlerror()); _exit(9); }
    void *b = ((void *(*)(void))dlsym(h, "kdl_bolge_olustur"))();
    static uint8_t u8[32] = { 9 };
    D T = { t, 32, 32, 1, 0 }, U = { u8, 32, 32, 1, 0 }, K = { t, 8, 8, 4, 0 }, N = { iv, 3, 3, 4, 0 }, E = { e, 4, 4, 4, 0 }, M = { m, 300, 300, 1, 0 }, C = { c, 300, 300, 1, 0 };
    const char *simge[] = { "s_x25519", "s_acik", "s_imzala", "s_akis", "s_poly", "s_kapat", "s_ozet", "s_sha", "s_hmac", "s_hkdf",
        "s_gcm", "s_gcm", "s_gcm", "s_tls", "s_tls", "s_tls", "s_ssh", "s_ssh", "s_ssh" };
    void *f = is < KONTROL ? dlsym(h, simge[is]) : NULL;
    if (is < KONTROL && !f) _exit(9);
    if (is == 3) M.n = C.n = 2100;
    if (is == 5) M.n = C.n = 700;
    // Mühürlü paketler: kapama izlenir, açma ile ret aynı gizlinin önceden mühürlenmiş paketini alır.
    typedef D *(*Muhur)(void *, D *, D *, D *, D *, int32_t);
    static uint8_t v12[16] = { 7 }; static uint8_t ek[13] = { 3 };
    D V = { v12, 12, 12, 1, 0 }, A = { ek, 13, 13, 1, 0 }, G = M, *paket = NULL;
    int kip = (is - GCM) % 3, ssh = is >= GCM + 6;
    if (is >= GCM && is < KONTROL) {
        if (ssh) {      // SSH'ta boy alanları ve ileti türü açıktır, yük gizlidir
            static const uint8_t bas[6] = { 0, 0, 1, 28, 6, 94 };
            G.n = 288; memcpy(m, bas, 6); T.n = 16; V.n = 16; A = (D){ t, 32, 32, 1, 0 };
        }
        if (is >= GCM + 3 && !ssh) { T.n = 16; A.n = 5; }
        paket = ((Muhur)f)(b, &T, &V, &A, &G, 0);
        if (paket->n != G.n + (ssh ? 32 : 16)) _exit(9);
        if (kip) {
            if (kip == 2) ((uint8_t *)paket->v)[paket->n - 1] ^= 1;
            D *acik = ((Muhur)f)(b, &T, &V, &A, paket, 1);      // beklenen yol gerçekten koşuyor mu?
            if ((acik->n > 0) != (kip == 1)) _exit(9);
        }
    }
    ptrace(PTRACE_TRACEME, 0, 0, 0);
    raise(SIGUSR1);
    switch (is) {
    case 0: ((D *(*)(void *, D *, D *))f)(b, &T, &U); break;
    case 1: ((D *(*)(void *, D *))f)(b, &T); break;
    case 2: ((D *(*)(void *, D *, D *))f)(b, &T, &M); break;
    case 3: ((int (*)(void *, D *, D *, uint32_t, D *, D *))f)(b, &K, &N, 1, &M, &C); break;
    case 4: ((D *(*)(void *, D *, D *))f)(b, &K, &M); break;
    case 5: ((int (*)(void *, D *, D *, D *, D *, D *, D *))f)(b, &K, &N, &U, &M, &C, &E); break;
    case 6: ((D *(*)(void *, D *))f)(b, &M); break;
    case 7: ((D *(*)(void *, D *))f)(b, &M); break;
    case 8: ((D *(*)(void *, D *, D *))f)(b, &T, &M); break;
    case 9: ((D *(*)(void *, D *, D *))f)(b, &T, &M); break;
    case KONTROL: son = tablo[t[3]]; break;
    case KONTROL + 1: if (t[3] & 1) son = 1; else tablo[5] = 2; break;
    case KONTROL + 2: __asm__ volatile("cmp %w1, #1\n csel %w0, %w1, wzr, eq" : "=r"(e[0]) : "r"(t[3] & 1) : "cc"); break;
    case KONTROL + 3: son = 1000 / (t[3] | 1); break;
    default: ((Muhur)f)(b, &T, &V, &A, kip ? paket : &G, kip != 0); break;
    }
    raise(SIGUSR2);
    _exit(0);
}

typedef struct { uint64_t ozet, adim; int hata; } Iz;
static Iz izle(char *ben, const char *yol, int is, int tohum) {
    Iz z = { 1469598103934665603ULL, 0, 0 };
    char a[8], b[8]; snprintf(a, 8, "%d", is); snprintf(b, 8, "%d", tohum);
    pid_t p = fork();
    if (!p) { personality(ADDR_NO_RANDOMIZE); execl(ben, "iz", yol, a, b, (char *)0); _exit(9); }
    int s; static uint32_t onb[1 << 16]; static uint64_t onba[1 << 16]; memset(onba, 0, sizeof onba);
    waitpid(p, &s, 0);
    if (!WIFSTOPPED(s) || WSTOPSIG(s) != SIGUSR1) { z.hata = 1; return z; }
    for (;;) {
        if (ptrace(PTRACE_SINGLESTEP, p, 0, 0)) { z.hata = 2; return z; }
        waitpid(p, &s, 0);
        if (!WIFSTOPPED(s)) { z.hata = 3; return z; }
        if (WSTOPSIG(s) == SIGUSR2) break;
        if (WSTOPSIG(s) != SIGTRAP) { z.hata = 4; kill(p, SIGKILL); waitpid(p, &s, 0); return z; }
        struct user_regs_struct r; struct iovec v = { &r, sizeof r };
        ptrace(PTRACE_GETREGSET, p, (void *)NT_PRSTATUS, &v);
        unsigned g = (unsigned)(r.pc >> 2) & 65535;
        if (onba[g] != r.pc) { onba[g] = r.pc; onb[g] = (uint32_t)ptrace(PTRACE_PEEKTEXT, p, (void *)r.pc, 0); }
        uint32_t k = onb[g];
#define KAT(x) (z.ozet = (z.ozet ^ (uint64_t)(x)) * 1099511628211ULL, z.ozet ^= z.ozet >> 29)
#define YAZMAC(n) ((n) == 31 ? r.sp : r.regs[n])
        KAT(r.pc);
        if ((k & 0x0a000000) == 0x08000000 && (k & 0x3b000000) != 0x18000000) {     // yükleme/saklama: taban ve varsa indis yazmacı
            KAT(YAZMAC(k >> 5 & 31));
            if ((k & 0x3b200c00) == 0x38200800) KAT((k >> 16 & 31) == 31 ? 0 : r.regs[k >> 16 & 31]);
        }
        if ((k & 0x7fe0f800) == 0x1ac00800) { KAT(r.regs[(k >> 5 & 31) % 31]); KAT(r.regs[(k >> 16 & 31) % 31]); }   // udiv, sdiv
        if ((k & 0x1fe00000) == 0x1a800000) KAT(r.pstate >> 28);                 // csel ailesi: seçimin koşulu da gizliden bağımsız
        z.adim++;
    }
    kill(p, SIGKILL); waitpid(p, &s, 0);
    return z;
}

int main(int n, char **v) {
    if (n == 4) cocuk(v[1], atoi(v[2]), atoi(v[3]));
    if (n != 3) return 2;
    int kirmizi = 0, kac = atoi(v[2]);
    for (int is = 0; is < IS; is++) {
        Iz ilk = izle("/proc/self/exe", v[1], is, 0); int fark = ilk.hata;
        for (int t = 1; t < kac; t++) { Iz z = izle("/proc/self/exe", v[1], is, kac - t + (kac == 2)); fark |= z.hata || z.ozet != ilk.ozet || z.adim != ilk.adim; }
        int iyi = is < KONTROL ? !fark : fark && !ilk.hata;
        printf("%s %s: %llu komut, %d gizlide iz %s\n", iyi ? "yeşil" : "KIRMIZI", AD[is], (unsigned long long)ilk.adim, kac, fark ? "ayrı" : "aynı");
        fflush(stdout); kirmizi |= !iyi;
    }
    return kirmizi;
}
