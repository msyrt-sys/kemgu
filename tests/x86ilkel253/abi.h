// Kimlik eşlemli PVH konuğunda timer kapısı, CS=8. 16 baytlık IDT girdisi.
extern void kdl_lapic_timer_stub(void), abi253(void);
static boy idt[512] __attribute__((aligned(16)));
bayt once[512] __attribute__((aligned(16))), sonra[512] __attribute__((aligned(16)));
volatile boy bayrak;
volatile bayt fark;
static volatile unsigned kesildi;
void kesme253(void) {
    memset(a,85,64);
    memmove(a+1,a,63);
    a[63]=0;
    memcpy(b,a,64);
    if (kdl_metin_esit(a,b) && b[62]==85) ++kesildi;
}
static void kesme(void) {
    boy p=(boy)kdl_lapic_timer_stub;
    idt[2*48]=(p&65535) | (8ULL<<16) | (0x8eULL<<40) | (p<<32 & (65535ULL<<48));
    idt[2*48+1]=p>>32;
    struct __attribute__((packed)) { uint16_t sinir; boy adres; } tablo={sizeof(idt)-1,(boy)idt};
    __asm__ volatile("lidt %0" :: "m"(tablo) : "memory");
    abi253();
    if (kesildi!=1 || fark || (bayrak&1024)) sonuc("kesme");
    for (unsigned i=0; i<512; ++i) if (once[i]!=sonra[i]) sonuc("fp");
}

// GS:48 TSS, GS:136 etkin kayıt. IRETQ sonrasında ilk komut PUSHFQ.
extern int ap253(boy *);
extern void dilim253(void);
static volatile boy cpu[32], yigin[64];
static volatile unsigned tss[32];
static void dilim(void) {
    boy r[20];
    for (unsigned i=0; i<15; ++i) r[i]=(i+1)*0x100000001ULL;
    r[15]=(boy)dilim253;
    r[16]=8;
    r[17]=2;
    r[18]=(boy)(yigin+64);
    r[19]=16;
    cpu[6]=(boy)tss;
    tss[1]=1234;
    __asm__ volatile("wrmsr" :: "c"(0xc0000101), "a"((unsigned)(boy)cpu), "d"(0) : "memory");
    isaret();
    if (!ap253(r) || cpu[17] || tss[1]!=1234) sonuc("ap donus");
    for (unsigned i=0; i<15; ++i)
        if (yigin[48+i]!=r[i]) sonuc("ap giris");
}
