// QEMU 8 eklenti ABI 1. Tek vCPU. ELF saat okumaları arasında TB komutlarını say.
// Blok girişinde toplandığı için saatten sonraki komutları sınırdan çıkar.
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
extern void qemu_plugin_register_vcpu_tb_exec_inline(TB *, int, void *, uint64_t);
extern void qemu_plugin_register_vcpu_tb_trans_cb(uint64_t, void (*)(uint64_t, TB *));

static uint64_t *say;
#ifdef IZ203
#include "../cekirdek203/iz.h"
#endif
static void sinir(unsigned cpu, void *kalan) {
    (void)cpu;
    if (say[1] < 62) say[2+say[1]++] = say[0] - (uintptr_t)kalan;
}
static void cevir(uint64_t id, TB *tb) {
    (void)id;
    size_t n = qemu_plugin_tb_n_insns(tb);
    qemu_plugin_register_vcpu_tb_exec_inline(tb, 0, say, n);
    uint64_t pc = qemu_plugin_tb_vaddr(tb);
#ifdef IZ203
    kaydet203(tb, pc, n);
#endif
    if (pc < 0x54200000 || pc >= 0x54600000) return;
    for (size_t i=0; i<n; ++i) {
        Komut *k = qemu_plugin_tb_get_insn(tb, i);
        const uint8_t *b = qemu_plugin_insn_data(k);
        // RDTSC veya MRS Xt,CNTVCT_EL0. Son beş bit hedef yazmaçtır.
        size_t boy = qemu_plugin_insn_size(k);
        if ((boy==2 && b[0]==0x0f && b[1]==0x31) ||
            (boy==4 && (b[0]&0xe0)==0x40 && b[1]==0xe0 && b[2]==0x3b && b[3]==0xd5))
            qemu_plugin_register_vcpu_insn_exec_cb(k, sinir, 0, (void *)(n-i-1));
    }
}
int qemu_plugin_install(uint64_t id, const void *bilgi, int argc, char **argv) {
    (void)bilgi;
    if (argc!=1 || strncmp(argv[0],"yol=",4)) return -1;
    int fd = open(argv[0]+4, O_RDWR);
    if (fd<0) return -1;
    say = mmap(NULL, 512, PROT_READ|PROT_WRITE, MAP_SHARED, fd, 0);
#ifdef IZ203
    iz = mmap(NULL, (64+3*BOY)*sizeof(*iz), PROT_READ|PROT_WRITE, MAP_SHARED, fd, 4096);
    if (iz==MAP_FAILED) return -1;
#endif
    close(fd);
    if (say==MAP_FAILED) return -1;
    qemu_plugin_register_vcpu_tb_trans_cb(id, cevir);
    return 0;
}
