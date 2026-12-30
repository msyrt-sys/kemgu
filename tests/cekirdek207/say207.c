// QEMU 8, eklenti ABI 1. Yalnız tek vCPU. Simgeler adres sırasıyla gelir.
#include <stdint.h>
#include <fcntl.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>

int qemu_plugin_version = 1;
typedef struct qemu_plugin_tb TB;
typedef struct qemu_plugin_insn Komut;
extern uint64_t qemu_plugin_tb_vaddr(const TB *);
extern size_t qemu_plugin_tb_n_insns(const TB *);
extern Komut *qemu_plugin_tb_get_insn(const TB *, size_t);
extern const void *qemu_plugin_insn_data(const Komut *);
extern size_t qemu_plugin_insn_size(const Komut *);
extern void qemu_plugin_register_vcpu_insn_exec_cb(Komut *, void (*)(unsigned, void *), int, void *);
extern void qemu_plugin_register_vcpu_tb_exec_cb(TB *, void (*)(unsigned, void *), int, void *);
extern void qemu_plugin_register_vcpu_tb_trans_cb(uint64_t, void (*)(uint64_t, TB *));

static uint64_t *veri, *adres, *say;
static size_t adet, pencere;
static void blok(unsigned cpu, void *kod) {
    (void)cpu;
    if (say) say[(uintptr_t)kod & 65535] += (uintptr_t)kod >> 16;
}
static void sinir(unsigned cpu, void *kod) {
    (void)cpu;
    size_t i = (uintptr_t)kod & 65535, kalan = (uintptr_t)kod >> 16;
    if (say) {
        say[i] -= kalan;
        say = NULL;
    } else if (veri[0] < 2*pencere) {
        say = adres + (1+veri[0]/2)*adet;
        say[i] += kalan;
    }
    veri[0]++;
}
static void cevir(uint64_t id, TB *tb) {
    (void)id;
    uint64_t pc = qemu_plugin_tb_vaddr(tb);
    size_t n = qemu_plugin_tb_n_insns(tb);
    size_t l = 0, r = adet;
    while (r-l > 1) {
        size_t m = (l+r)/2;
        if (adres[m]<=pc) l=m;
        else r=m;
    }
    qemu_plugin_register_vcpu_tb_exec_cb(tb, blok, 0, (void *)((n<<16)|l));
    if (pc < 0x54200000 || pc >= 0x54600000) return;
    for (size_t i=0; i<n; ++i) {
        Komut *k = qemu_plugin_tb_get_insn(tb, i);
        const uint8_t *b = qemu_plugin_insn_data(k);
        size_t boy = qemu_plugin_insn_size(k);
        // RDTSC veya MRS Xt,CNTVCT_EL0. Blok girişinde eklenen son eki düzelt.
        if ((boy==2 && b[0]==0x0f && b[1]==0x31) ||
            (boy==4 && (b[0]&0xe0)==0x40 && b[1]==0xe0 && b[2]==0x3b && b[3]==0xd5))
            qemu_plugin_register_vcpu_insn_exec_cb(k, sinir, 0, (void *)(((n-i-1)<<16)|l));
    }
}
int qemu_plugin_install(uint64_t id, const void *bilgi, int argc, char **argv) {
    (void)bilgi;
    if (argc!=1 || strncmp(argv[0],"yol=",4)) return -1;
    int fd = open(argv[0]+4, O_RDWR);
    if (fd<0) return -1;
    off_t boy = lseek(fd, 0, SEEK_END);
    if (boy<24) { close(fd); return -1; }
    veri = mmap(NULL, boy, PROT_READ|PROT_WRITE, MAP_SHARED, fd, 0);
    close(fd);
    if (veri==MAP_FAILED) return -1;
    adet=veri[1]; pencere=veri[2]; adres=veri+3;
    if (!adet || adet>65535 || pencere>64 || (size_t)boy!=8*(3+(1+pencere)*adet)) return -1;
    qemu_plugin_register_vcpu_tb_trans_cb(id, cevir);
    return 0;
}
