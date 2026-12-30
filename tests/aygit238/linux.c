// Yalnız x86_64 QEMU initramfs içinde PID 1. Konakta çalıştırılmaz.
static long cagri(long n, long a, long b, long c, long d, long e) {
    register long r10 asm("r10")=d, r8 asm("r8")=e;
    asm volatile("syscall" : "+a"(n) : "D"(a),"S"(b),"d"(c),"r"(r10),"r"(r8)
                 : "rcx","r11","memory","cc");
    return n;
}
#define C(n,a,b,c) cagri(n,(long)(a),(long)(b),(long)(c),0,0)
#define DENE(x) do { if (!(x)) { C(1,1,"HATA " #x "\n",sizeof("HATA " #x "\n")-1); for (;;) {} } } while (0)
static unsigned char veri[1048576] __attribute__((aligned(4096)));
static void ayrac(void) { asm volatile("lfence; rdtsc" ::: "rax","rdx","memory"); }

__attribute__((force_align_arg_pointer))
void _start(void) {
    DENE(C(39,0,0,0)==1);
    DENE(!cagri(165,(long)"devtmpfs",(long)"/dev",(long)"devtmpfs",0,0));
    for (int i=0; i<MODUL; ++i) {
        char ad[]="/m0";
        ad[2]+=i;
        long m=C(2,ad,0,0);
        DENE(m>=0 && !C(313,m,"",0));
        C(3,m,0,0);
    }
    long fd=-1;
    for (int i=0; i<3000 && fd<0; ++i) {
        fd=C(2,DISK,040002,0); // O_DIRECT | O_RDWR
        if (fd<0) C(35,((long[2]){0,10000000}),0,0);
    }
    DENE(fd>=0);
    long boy[]={4096,65536,1048576};
    for (int j=0; j<3; ++j) {
        long n=boy[j];
        for (long i=0;i<n;++i) veri[i]=0;
        ayrac();
        long r=cagri(17,fd,(long)veri,n,0,0);
        ayrac();
        DENE(r==n);
        for (long i=0;i<n;++i) {
            DENE(veri[i]==((i*13+i/512+5)&255));
            veri[i]=i*7+i/512+11+n/4096;
        }
        ayrac();
        r=cagri(18,fd,(long)veri,n,1048576+n,0);
        ayrac();
        DENE(r==n && !C(74,fd,0,0));
    }
    C(1,1,"OK238\n",6);
    for (;;) C(34,0,0,0);
}
