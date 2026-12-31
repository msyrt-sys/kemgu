// QEMU 8, tek vCPU. Komut yürütme ve veri erişimlerini aynı pencerede say.
#include <stdint.h>
#include <stddef.h>
#include <fcntl.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>

int qemu_plugin_version = 1;
typedef struct qemu_plugin_tb TB;
typedef struct qemu_plugin_insn Komut;
extern size_t qemu_plugin_tb_n_insns(const TB *);
extern Komut *qemu_plugin_tb_get_insn(const TB *, size_t);
extern uint64_t qemu_plugin_insn_vaddr(const Komut *);
extern const void *qemu_plugin_insn_data(const Komut *);
extern size_t qemu_plugin_insn_size(const Komut *);
extern void qemu_plugin_register_vcpu_insn_exec_cb(Komut *, void (*)(unsigned, void *), int, void *);
extern void qemu_plugin_register_vcpu_mem_cb(Komut *, void (*)(unsigned, uint32_t, uint64_t, void *), int, int, void *);
extern void qemu_plugin_register_vcpu_tb_trans_cb(uint64_t, void (*)(uint64_t, TB *));

typedef struct { uint64_t komut, sayfa, tlb; } Asama;
typedef struct {
    uint64_t arm, giris, topla, sinir, hata;
    Asama tur[8][4];
} Olcum;
static Olcum *o;
static Asama *a;
static uint8_t gorulen[1<<20];
static unsigned evre;

static void bellek(unsigned cpu, uint32_t bilgi, uint64_t va, void *p) {
    if (!a || va >= (1ULL<<32)) return;
    unsigned i = va >> 12;
    unsigned kim = (unsigned)(a-&o->tur[(o->sinir-1)/2][0])+1+4*(o->sinir/2);
    if (gorulen[i]!=kim) { gorulen[i]=kim; a->sayfa++; }
}
enum { NORMAL, SAAT, GIRIS, CIK, TOPLA, TLB };
static void say(unsigned cpu, void *p) {
    uintptr_t tur = (uintptr_t)p;
    if (tur==SAAT) {
        if (o->sinir>=16 || (a && evre!=3)) { o->hata++; return; }
        evre=0;
        a=a ? NULL : o->tur[o->sinir/2];
        o->sinir++;
        return;
    }
    if (!a) return;
    if ((tur==GIRIS && evre==0) || (tur==CIK && evre==1) || (tur==TOPLA && evre==2)) {
        evre++; a++;
    }
    a->komut++;
    if (tur==TLB) a->tlb++;
}
static void cevir(uint64_t id, TB *tb) {
    for (size_t i=0; i<qemu_plugin_tb_n_insns(tb); i++) {
        Komut *k=qemu_plugin_tb_get_insn(tb,i);
        uint64_t pc=qemu_plugin_insn_vaddr(k);
        if (pc>0xffffffff) continue;
        const uint8_t *b=qemu_plugin_insn_data(k);
        size_t n=qemu_plugin_insn_size(k);
        uint32_t w=0;
        if (n==4) memcpy(&w,b,4);
        uintptr_t tur=NORMAL;
        if (pc==o->giris) tur=GIRIS;
        else if (pc==o->topla) tur=TOPLA;
        else if (pc>=0x54200000 && pc<0x54600000) {
            if (o->arm ? (w&~31U)==0xd53be040 : n==2 && b[0]==15 && b[1]==49) tur=SAAT;
            if (o->arm ? w==0xd4000001 : n==2 && b[0]==205 && b[1]==128) tur=CIK;
        } else if (o->arm ? (w&0xfffffb00)==0xd5088300 :
                   n>=3 && b[n-3]==15 && b[n-2]==34 && (b[n-1]&56)==24) tur=TLB;
        qemu_plugin_register_vcpu_insn_exec_cb(k,say,0,(void *)tur);
        qemu_plugin_register_vcpu_mem_cb(k,bellek,0,3,NULL);
    }
}
int qemu_plugin_install(uint64_t id, const void *bilgi, int argc, char **argv) {
    if (argc!=1 || strncmp(argv[0],"yol=",4)) return -1;
    int fd=open(argv[0]+4,O_RDWR);
    if (fd<0 || lseek(fd,0,SEEK_END)!=sizeof(Olcum)) return -1;
    o=mmap(NULL,sizeof(Olcum),PROT_READ|PROT_WRITE,MAP_SHARED,fd,0);
    close(fd);
    if (o==MAP_FAILED) return -1;
    qemu_plugin_register_vcpu_tb_trans_cb(id,cevir);
    return 0;
}
