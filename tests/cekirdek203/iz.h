// Dalga 200 ile aynı tek vCPU, pencere numarası ve TB sınırları.
// ARM64 virt: 0x40080000'den itibaren ilk 4 MiB, her yönerge adresine bir sayaç.
extern _Bool qemu_plugin_mem_is_store(uint32_t);
extern void qemu_plugin_register_vcpu_tb_exec_cb(TB *, void (*)(unsigned, void *), int, void *);
extern void qemu_plugin_register_vcpu_mem_cb(Komut *, void (*)(unsigned, uint32_t, uint64_t, void *), int, int, void *);
enum { BOY = 1<<20, BAS = 0x40080000 };
static uint32_t *iz;
static void oku203(unsigned cpu, uint32_t bilgi, uint64_t va, void *p) {
    (void)cpu; (void)p;
    if (va >= 0x9000000 && va < 0x9001000 && !qemu_plugin_mem_is_store(bilgi)) iz[say[1]]++;
}
static void blok203(unsigned cpu, void *p) {
    (void)cpu;
    unsigned s = say[1];
    if (s == 1 || s == 7 || s == 23) {
        uintptr_t k = (uintptr_t)p;
        iz[64 + (s==1 ? 0 : s==7 ? BOY : 2*BOY) + (k % BOY)] += k / BOY;
    }
}
static void kaydet203(TB *tb, uint64_t pc, size_t n) {
    if (pc < BAS || pc >= BAS+4*BOY) return;
    qemu_plugin_register_vcpu_tb_exec_cb(tb, blok203, 0, (void *)(n*BOY+(pc-BAS)/4));
    for (size_t i=0; i<n; ++i)
        qemu_plugin_register_vcpu_mem_cb(qemu_plugin_tb_get_insn(tb,i), oku203, 0, 3, NULL);
}
