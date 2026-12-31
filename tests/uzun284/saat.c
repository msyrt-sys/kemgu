// Tek vCPU. Dalga 207 ile aynı ELF aralığı ve saat işaretleri.
// Uzun koşuda her pencere için simge tablosu yerine iki toplam tut.
#define qemu_plugin_install say207_kur
#include "../cekirdek207/say207.c"
#undef qemu_plugin_install
#include <stdlib.h>
#include <time.h>

static int dosya;
static uint64_t toplam;

static void say284(unsigned cpu, void *n) {
    (void)cpu;
    toplam += (uintptr_t)n;
}

static void damga(unsigned cpu, void *kalan) {
    (void)cpu;
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC, &t)) abort();
    uint64_t cift[] = {t.tv_sec*1000000000ULL + t.tv_nsec, toplam-(uintptr_t)kalan};
    if (write(dosya, cift, sizeof cift) != sizeof cift) abort();
}

static void cevir284(uint64_t id, TB *tb) {
    (void)id;
    uint64_t pc = qemu_plugin_tb_vaddr(tb);
    if (pc < 0x54200000 || pc >= 0x54600000) return;
    size_t n = qemu_plugin_tb_n_insns(tb);
    qemu_plugin_register_vcpu_tb_exec_cb(tb, say284, 0, (void *)n);
    for (size_t i=0; i<n; ++i) {
        Komut *k = qemu_plugin_tb_get_insn(tb, i);
        const uint8_t *b = qemu_plugin_insn_data(k);
        size_t boy = qemu_plugin_insn_size(k);
        // RDTSC veya MRS Xt,CNTVCT_EL0. Henüz yürütülmemiş son eki çıkar.
        if ((boy==2 && b[0]==0x0f && b[1]==0x31) ||
            (boy==4 && (b[0]&0xe0)==0x40 && b[1]==0xe0 && b[2]==0x3b && b[3]==0xd5))
            qemu_plugin_register_vcpu_insn_exec_cb(k, damga, 0, (void *)(n-i-1));
    }
}

int qemu_plugin_install(uint64_t id, const void *bilgi, int argc, char **argv) {
    (void)bilgi;
    if (argc!=1 || strncmp(argv[0], "an=", 3)) return -1;
    dosya = open(argv[0]+3, O_WRONLY|O_CREAT|O_EXCL, 0600);
    if (dosya<0) return -1;
    qemu_plugin_register_vcpu_tb_trans_cb(id, cevir284);
    return 0;
}
