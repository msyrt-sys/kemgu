// Dalga 207'nin sayacına tek vCPU'da çekirdek girişi ve pencere zamanlarını ekle.
#define qemu_plugin_install sayac_kur
#include "../cekirdek207/say207.c"
#undef qemu_plugin_install
#include <stdlib.h>
#include <time.h>

extern void qemu_plugin_reset(uint64_t, void (*)(uint64_t));
static uint64_t giris, sira, eklenti;
static int cikti;

static void an(unsigned cpu, void *ilk) {
    (void)cpu;
    if (!ilk && sira == veri[0]) return;
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC, &t)) abort();
    uint64_t satir[2] = {ilk ? 0 : veri[0], t.tv_sec*1000000000ULL + t.tv_nsec};
    if (write(cikti, satir, sizeof satir) != sizeof satir) abort();
    sira = veri[0];
    // Son açılıştan sonra yalnız yığın örneklenir. Bin turda blok sayma.
    if (sira == 2*pencere) qemu_plugin_reset(eklenti, NULL);
}

static void zamanla(uint64_t id, TB *tb) {
    cevir(id, tb);
    uint64_t pc = qemu_plugin_tb_vaddr(tb);
    // Saat okumasını izleyen ilk kullanıcı bloğu. ELF dışındaki beklemeler dahil.
    if (pc == giris || (pc >= 0x54200000 && pc < 0x54600000))
        qemu_plugin_register_vcpu_tb_exec_cb(tb, an, 0, pc == giris ? &giris : NULL);
}

int qemu_plugin_install(uint64_t id, const void *bilgi, int argc, char **argv) {
    if (argc != 3 || strncmp(argv[1], "giris=", 6) || strncmp(argv[2], "an=", 3)) return -1;
    giris = strtoull(argv[1]+6, NULL, 0);
    cikti = open(argv[2]+3, O_WRONLY|O_CREAT|O_EXCL, 0600);
    if (!giris || cikti < 0 || sayac_kur(id, bilgi, 1, argv)) return -1;
    eklenti = id;
    qemu_plugin_register_vcpu_tb_trans_cb(id, zamanla);
    return 0;
}
