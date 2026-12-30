// Kimlik eşlemli PVH konuğunda timer kapısı, CS=8. 16 baytlık IDT girdisi.
extern void kdl_lapic_timer_stub(void), kdl_syscall_stub(void), abi253(void);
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
static void kapi(unsigned v, boy p) {
    idt[2*v]=(p&65535) | (8ULL<<16) | (0x8eULL<<40) | (p<<32 & (65535ULL<<48));
    idt[2*v+1]=p>>32;
}
static void kesme(void) {
    kapi(48,(boy)kdl_lapic_timer_stub);
    kapi(128,(boy)kdl_syscall_stub);
    struct __attribute__((packed)) { uint16_t sinir; boy adres; } tablo={sizeof(idt)-1,(boy)idt};
    __asm__ volatile("lidt %0" :: "m"(tablo) : "memory");
    abi253();
    if (kesildi!=1 || fark || (bayrak&1024)) sonuc("kesme");
    for (unsigned i=0; i<512; ++i) if (once[i]!=sonra[i]) sonuc("fp");
}

// GS:48 TSS, GS:136 etkin kayıt. IRETQ sonrasında ilk komut PUSHFQ.
extern int ap253(boy *);
extern void dilim253(void), bekle253(void);
extern boy kxs_dilim(boy *);
static volatile boy cpu[32], yigin[512];
static volatile unsigned tss[32];
static void dilim(void) {
    boy r[34];
    for (unsigned i=0; i<15; ++i) r[i]=(i+1)*0x100000001ULL;
    r[15]=(boy)bekle253;
    r[16]=8;
    r[17]=2;
    r[18]=(boy)(yigin+512);
    r[19]=16;
    // Sistem çağrısı dönüşünde bekleyen dilim, 248/8=31. Gerçek
    // SYS koçanı 20 sözcüğü r üzerine kaydeder ve BSP'ye döner.
    r[31]=~0ULL;
    isaret();
    if (kxs_dilim(r) || r[31] || r[15]!=(boy)bekle253+2) sonuc("bsp donus");
    for (unsigned i=0; i<15; ++i)
        if (r[i]!=(i+1)*0x100000001ULL) sonuc("bsp giris");
    r[15]=(boy)dilim253;
    cpu[6]=(boy)tss;
    tss[1]=1234;
    __asm__ volatile("wrmsr" :: "c"(0xc0000101), "a"((unsigned)(boy)cpu), "d"(0) : "memory");
    isaret();
    if (!ap253(r) || cpu[17] || tss[1]!=1234) sonuc("ap donus");
    for (unsigned i=0; i<15; ++i)
        if (yigin[512-16+i]!=r[i]) sonuc("ap giris");
}

// Kirli iki yuva. Boyutlar 1040/8 ve 272/8, çevredeki sözcükler bekçi.
extern boy kdl_dilim_fp[], kdl_dilim_tablo[];
extern void kxs_fp_kur(boy), kxs_sonuc_al(boy, void *);
static void surec(void) {
    boy *p=kdl_dilim_fp+130, *q=kdl_dilim_tablo+34, sonuc_alani[8];
    for (int i=-1; i<=65; ++i) p[i]=~0ULL;
    for (int i=-1; i<=34; ++i) q[i]=~0ULL;
    isaret(); kxs_fp_kur(1);
    for (int i=0; i<65; ++i) {
        boy beklenen=i==0 ? 895 : (i==3 || i==64) ? 8064 : 0;
        if (p[i]!=beklenen) sonuc("fp ilk");
    }
    if (p[-1]!=~0ULL || p[65]!=~0ULL) sonuc("fp sonu");
    isaret(); kxs_sonuc_al(1,sonuc_alani);
    for (int i=0; i<34; ++i) if (q[i]) sonuc("kayit");
    if (q[-1]!=~0ULL || q[34]!=~0ULL || sonuc_alani[0]!=~0ULL) sonuc("kayit sonu");
}
