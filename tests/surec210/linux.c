// initramfs içinde bağımsız statik init ve boş çocuk. Dinamik yükleyici yok.
#ifdef __aarch64__
enum { YAZ=64, CIK=93, CALISTIR=221, BEKLE=260 };
static long cagri(long no, long a, long b, long c) {
    register long x0 asm("x0")=a, x1 asm("x1")=b, x2 asm("x2")=c;
    register long x3 asm("x3")=0, x8 asm("x8")=no;
    asm volatile("svc #0" : "+r"(x0) : "r"(x1),"r"(x2),"r"(x3),"r"(x8) : "memory","cc");
    return x0;
}
#else
enum { YAZ=1, CIK=60, CALISTIR=59, BEKLE=61 };
static long cagri(long no, long a, long b, long c) {
    register long d asm("r10")=0;
    asm volatile("syscall" : "+a"(no) : "D"(a),"S"(b),"d"(c),"r"(d) : "rcx","r11","memory","cc");
    return no;
}
#endif

#ifdef BOS
void _start(void) {
    cagri(CIK,0,0,0);
    __builtin_unreachable();
}
#else
// CLONE_VM | CLONE_VFORK | SIGCHLD. Çocuk kendi yığınında execve yapar.
// Python: hex(256 | 16384 | 17). Adres alanı execve'ye kadar ortaktır.
extern long baslat(void *ust);
static char yigin[16384] __attribute__((aligned(16)));
#ifdef __aarch64__
asm(".text\n.global baslat\nbaslat:\nmov x1,x0\nmov x0,#0x4111\nmov x8,#220\n"
    "svc #0\ncbz x0,cocuk\nret\n");
#else
asm(".text\n.global baslat\nbaslat:\nmov %rdi,%rsi\nmov $0x4111,%edi\nmov $56,%eax\n"
    "syscall\ntest %rax,%rax\njnz 1f\ncall cocuk\n1: ret\n");
#endif
void cocuk(void) {
    static const char *argv[]={"/bos",0};
    cagri(CALISTIR,(long)argv[0],(long)argv,(long)(argv+1));
    cagri(CIK,127,0,0);
    __builtin_unreachable();
}
static unsigned long saat(void) {
#ifdef __aarch64__
    unsigned long t;
    asm volatile("mrs %0,cntvct_el0":"=r"(t)::"memory");
    return t;
#elif defined(KVM)
    long zaman[2];
    if (cagri(228,4,(long)zaman,0)) return 0;
    return zaman[0]*1000000000UL+zaman[1];
#else
    unsigned lo,hi;
    asm volatile("rdtsc":"=a"(lo),"=d"(hi)::"memory");
    return lo|((unsigned long)hi<<32);
#endif
}
static int tur(void) {
    int durum=-1;
    long pid=baslat(yigin+sizeof yigin);
    return pid>0 && cagri(BEKLE,pid,(long)&durum,0)==pid && durum==0;
}
static void sayi(unsigned long n) {
    char b[32];
    int i=32;
    do { b[--i]='0'+n%10; n/=10; } while (n);
    cagri(YAZ,1,(long)(b+i),32-i);
}
#ifndef __aarch64__
__attribute__((force_align_arg_pointer))
#endif
void _start(void) {
    unsigned long hz=1000000000, toplam=0;
#ifdef __aarch64__
    asm volatile("mrs %0,cntfrq_el0":"=r"(hz));
#endif
    if (!tur()) goto hata;
    for (int i=0;i<8;i++) {
        unsigned long bas=saat();
        if (!tur()) goto hata;
        toplam+=saat()-bas;
    }
    cagri(YAZ,1,(long)"LINUX210 ",9);
    sayi(toplam);
    cagri(YAZ,1,(long)" ",1);
    sayi(hz);
    cagri(YAZ,1,(long)" OK\n",4);
    for (;;) {}
hata:
    cagri(YAZ,1,(long)"HATA210\n",8);
    for (;;) {}
}
#endif
