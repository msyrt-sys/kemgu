// QEMU 8, tek vCPU. Dalga 115 sayacından bağımsız olarak yalnız
// fsy_sektor_ekle girişlerini say. Her çağrı tam bir sektör kopyalar.
#include <stdint.h>
#include <fcntl.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>

int qemu_plugin_version = 1;
typedef struct qemu_plugin_tb TB;
extern uint64_t qemu_plugin_tb_vaddr(const TB *);
extern void qemu_plugin_register_vcpu_tb_exec_inline(TB *, int, void *, uint64_t);
extern void qemu_plugin_register_vcpu_tb_trans_cb(uint64_t, void (*)(uint64_t, TB *));
static uint64_t *alan;

static void cevir(uint64_t id, TB *tb) {
    (void)id;
    if (qemu_plugin_tb_vaddr(tb) == alan[0])
        qemu_plugin_register_vcpu_tb_exec_inline(tb, 0, alan+1, 512);
}

int qemu_plugin_install(uint64_t id, const void *bilgi, int argc, char **argv) {
    (void)bilgi;
    if (argc != 1 || strncmp(argv[0], "yol=", 4)) return -1;
    int fd = open(argv[0]+4, O_RDWR);
    if (fd < 0 || lseek(fd, 0, SEEK_END) != 16) return -1;
    alan = mmap(NULL, 16, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    close(fd);
    if (alan == MAP_FAILED) return -1;
    qemu_plugin_register_vcpu_tb_trans_cb(id, cevir);
    return 0;
}
