// QEMU 8, eklenti ABI 1, tek vCPU. Dalga 115'in paylaşılan sayaçlarını
// seçilmiş konuk bloklarının girişinde örnekle. Sayımın tek sahibi say115.c.
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>

int qemu_plugin_version = 1;
typedef struct qemu_plugin_tb TB;
extern uint64_t qemu_plugin_tb_vaddr(const TB *);
extern void qemu_plugin_register_vcpu_tb_trans_cb(uint64_t, void (*)(uint64_t, TB *));
extern void qemu_plugin_register_vcpu_tb_exec_cb(TB *, void (*)(unsigned, void *), int, void *);

static struct sayac { uint64_t bas, son, adet; } *tablo;
static size_t uzunluk;
static uint64_t adres[64];
static int adet;
static FILE *iz;

static void kaydet(unsigned cpu, void *etiket) {
    (void)cpu;
    uint64_t kayit[2] = {*(uint64_t *)etiket, 0};
    for (size_t i = 0; i < uzunluk; ++i) kayit[1] += tablo[i].adet;
    fwrite(kayit, sizeof kayit, 1, iz);
}

static void cevir(uint64_t kimlik, TB *tb) {
    (void)kimlik;
    uint64_t pc = qemu_plugin_tb_vaddr(tb);
    for (int i = 0; i < adet; ++i)
        if (pc == adres[i]) qemu_plugin_register_vcpu_tb_exec_cb(tb, kaydet, 0, adres+i);
}

int qemu_plugin_install(uint64_t kimlik, const void *bilgi, int argc, char **argv) {
    (void)bilgi;
    if (argc < 3 || argc > 66 || strncmp(argv[0], "yol=", 4) || strncmp(argv[1], "iz=", 3)) return -1;
    FILE *f = fopen(argv[0]+4, "rb");
    struct stat s;
    if (!f || fstat(fileno(f), &s) || !s.st_size || s.st_size % sizeof *tablo) return -1;
    tablo = mmap(NULL, s.st_size, PROT_READ, MAP_SHARED, fileno(f), 0);
    fclose(f);
    if (tablo == MAP_FAILED) return -1;
    uzunluk = s.st_size / sizeof *tablo;
    iz = fopen(argv[1]+3, "wb");
    if (!iz) return -1;
    setbuf(iz, NULL);
    for (int i = 2; i < argc; ++i) {
        unsigned long long a;
        if (sscanf(argv[i], "pc=%llx", &a) != 1) return -1;
        adres[adet++] = a;
    }
    qemu_plugin_register_vcpu_tb_trans_cb(kimlik, cevir);
    return 0;
}
