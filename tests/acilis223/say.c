// QEMU 8 eklenti ABI 1, tek sanal işlemci. Sayaç birimi çevrilmiş bloktaki komut.
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <time.h>

int qemu_plugin_version = 1;
typedef struct qemu_plugin_tb TB;
extern uint64_t qemu_plugin_tb_vaddr(const TB *);
extern size_t qemu_plugin_tb_n_insns(const TB *);
extern void qemu_plugin_register_vcpu_tb_exec_cb(TB *, void (*)(unsigned, void *), int, void *);
extern void qemu_plugin_register_vcpu_tb_trans_cb(uint64_t, void (*)(uint64_t, TB *));

typedef struct {
    unsigned long long adres, komut;
    int bekle, adim;
} Simge;

static Simge tablo[65536];
static size_t adet;
static FILE *iz;
static unsigned long long toplam, bekleme, sure, bas;
static int bitti, basladi;

static unsigned long long saat(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return 1000000000ULL*t.tv_sec + t.tv_nsec;
}

static void blok(unsigned cpu, void *veri) {
    if (bitti) return;
    if (cpu) { fputs("SMP\n", iz); bitti = 1; return; }
    uintptr_t kod = (uintptr_t)veri;
    Simge *s = tablo + (kod & 65535);
    size_t n = kod >> 17;
    int sinir = (kod & 65536) && s->adim && (basladi || s->adim == 1);
    if (!basladi && !sinir) s = tablo;
    if (sinir || s->bekle != (bas != 0)) {
        unsigned long long t = saat();
        if (bas) sure += t - bas;
        bas = s->bekle ? t : 0;
        if (sinir) {
            fprintf(iz, "%d %llu %llu %llu %llu\n", s->adim, toplam, t, bekleme, sure);
            if (s->adim == -1) {
                bitti = 1;
                for (size_t i=0; i<adet; ++i)
                    if (tablo[i].komut) fprintf(iz, "# %zu %llu\n", i, tablo[i].komut);
            }
            s->adim = 0;
            fflush(iz);
        }
    }
    // Firmware aynı sanal adresleri kullanabilir. İlk çekirdek girişine dek ayrı tut.
    if (sinir && !basladi) basladi = 1;
    toplam += n;
    (basladi ? s : tablo)->komut += n;
    if (s->bekle) bekleme += n;
}

static void cevir(uint64_t id, TB *tb) {
    (void)id;
    uint64_t pc = qemu_plugin_tb_vaddr(tb);
    size_t l=0, r=adet;
    while (r-l>1) {
        size_t m=(l+r)/2;
        if (tablo[m].adres<=pc) l=m;
        else r=m;
    }
    uintptr_t kod = (qemu_plugin_tb_n_insns(tb)<<17) | ((uintptr_t)(tablo[l].adres==pc)<<16) | l;
    qemu_plugin_register_vcpu_tb_exec_cb(tb, blok, 0, (void *)kod);
}

int qemu_plugin_install(uint64_t id, const void *bilgi, int argc, char **argv) {
    (void)bilgi;
    if (argc!=2 || strncmp(argv[0],"sim=",4) || strncmp(argv[1],"iz=",3)) return -1;
    FILE *girdi = fopen(argv[0]+4, "r");
    if (!girdi) return -1;
    Simge s = {0};
    while (fscanf(girdi,"%llx%d%d",&s.adres,&s.bekle,&s.adim)==3) {
        if (adet>=65536 || (adet && tablo[adet-1].adres>=s.adres)) return -1;
        tablo[adet++] = s;
    }
    if (!feof(girdi) || !adet || tablo[0].adres) return -1;
    fclose(girdi);
    iz = fopen(argv[1]+3,"w");
    if (!iz) return -1;
    fprintf(iz, "0 0 %llu 0 0\n", saat());
    qemu_plugin_register_vcpu_tb_trans_cb(id, cevir);
    return 0;
}
