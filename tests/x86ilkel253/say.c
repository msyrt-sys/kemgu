// QEMU 8 eklenti ABI 1, tek vCPU. Aynı adreste başlayan her blok girişini say.
// İşaret işlevi ayrı bir bloktur. Yalnız ilkel nesnesinin kod aralığı sayılır.
#include <stdint.h>
#include <stdlib.h>
#include <stdio.h>
#include <sys/mman.h>
#include <unistd.h>

int qemu_plugin_version = 1;
typedef struct qemu_plugin_tb TB;
extern uint64_t qemu_plugin_tb_vaddr(const TB *);
extern size_t qemu_plugin_tb_n_insns(const TB *);
extern void qemu_plugin_register_vcpu_tb_trans_cb(uint64_t, void (*)(uint64_t, TB *));
extern void qemu_plugin_register_vcpu_tb_exec_cb(TB *, void (*)(unsigned, void *), int, void *);

static uint64_t *say, alt, ust, isaret, adet;

static void ekle(unsigned cpu, void *n) {
    (void)cpu;
    if (!n) ++say[0];
    else if (say[0] && say[0] <= adet) say[say[0]] += (uintptr_t)n;
}

static void cevir(uint64_t id, TB *tb) {
    (void)id;
    uint64_t pc = qemu_plugin_tb_vaddr(tb);
    if (pc == isaret || (alt <= pc && pc < ust))
        qemu_plugin_register_vcpu_tb_exec_cb(tb, ekle, 0,
            pc == isaret ? NULL : (void *)qemu_plugin_tb_n_insns(tb));
}

int qemu_plugin_install(uint64_t id, const void *bilgi, int argc, char **argv) {
    (void)bilgi;
    if (argc != 5) return -1;
    for (int i=0; i<5; ++i)
        if (argv[i][0] != "pauin"[i] || argv[i][1] != '=') return -1;
    FILE *f = fopen(argv[0]+2, "r+b");
    if (!f) return -1;
    alt = strtoull(argv[1]+2, NULL, 10);
    ust = strtoull(argv[2]+2, NULL, 10);
    isaret = strtoull(argv[3]+2, NULL, 10);
    adet = strtoull(argv[4]+2, NULL, 10);
    if (alt >= ust || !adet || adet > 4096 || fseek(f, 0, SEEK_END) ||
        ftell(f) != (long)((adet+1)*8)) {
        fclose(f);
        return -1;
    }
    say = mmap(NULL, (adet+1)*8, PROT_READ|PROT_WRITE, MAP_SHARED, fileno(f), 0);
    fclose(f);
    if (say == MAP_FAILED) return -1;
    qemu_plugin_register_vcpu_tb_trans_cb(id, cevir);
    return 0;
}
