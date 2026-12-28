// QEMU 8 TCG eklenti ABI 1. Tek vCPU, her çevrilen blok için bir satır içi toplama.
// Konuk ELF'lerinin simge aralıklarını ve sayaç alanını aynı dosyada paylaş.
#include <stdint.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/mman.h>
#include <sys/stat.h>

int qemu_plugin_version = 1;
struct qemu_plugin_tb;
typedef struct qemu_plugin_tb TB;
extern uint64_t qemu_plugin_tb_vaddr(const TB *);
extern size_t qemu_plugin_tb_n_insns(const TB *);
extern void qemu_plugin_register_vcpu_tb_exec_inline(TB *, int, void *, uint64_t);
extern void qemu_plugin_register_vcpu_tb_trans_cb(uint64_t, void (*)(uint64_t, TB *));

struct sayac { uint64_t bas, son, adet; };
static struct sayac *tablo;
static size_t uzunluk;

static void cevir(uint64_t kimlik, TB *tb) {
    (void)kimlik;
    uint64_t pc = qemu_plugin_tb_vaddr(tb);
    size_t alt = 0, ust = uzunluk;
    while (alt + 1 < ust) {
        size_t i = (alt + ust) / 2;
        if (pc < tablo[i].bas) ust = i;
        else alt = i;
    }
    if (pc >= tablo[alt].son) alt = 0;
    qemu_plugin_register_vcpu_tb_exec_inline(tb, 0, &tablo[alt].adet,
                                            qemu_plugin_tb_n_insns(tb));
}

int qemu_plugin_install(uint64_t kimlik, const void *bilgi, int argc, char **argv) {
    (void)bilgi;
    if (argc != 1 || strncmp(argv[0], "yol=", 4)) return -1;
    int fd = open(argv[0]+4, O_RDWR);
    struct stat s;
    if (fd < 0 || fstat(fd, &s) || s.st_size < 24 || s.st_size % 24) return -1;
    tablo = mmap(NULL, s.st_size, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    close(fd);
    if (tablo == MAP_FAILED) return -1;
    uzunluk = s.st_size / sizeof(*tablo);
    qemu_plugin_register_vcpu_tb_trans_cb(kimlik, cevir);
    return 0;
}
