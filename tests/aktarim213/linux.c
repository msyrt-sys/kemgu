// x86-64 Linux sistem çağrıları. Initramfs içinde tek statik program.
static long sistem(long n, long a, long b, long c, long d, long e) {
    register long r10 asm("r10")=d;
    register long r8 asm("r8")=e;
    asm volatile("syscall" : "+a"(n) : "D"(a),"S"(b),"d"(c),"r"(r10),"r"(r8)
                 : "rcx","r11","memory","cc");
    return n;
}
#define C(n,a,b,c) sistem(n,a,(long)(b),c,0,0)
#define SINAMA(x) do { if (!(x)) { C(1,1,"HATA " #x "\n",sizeof("HATA " #x "\n")-1); for (;;) {} } } while (0)
static long veri[2048];
static unsigned char es[16]={2,0,9213/256,9213%256,10,0,2,100};
static long baglan(void) {
    long fd=C(41,2,1,0);
    SINAMA(fd>=0 && !C(42,fd,es,16));
    return fd;
}
static void aktar(long fd, int yaz, long n) {
    long i=0;
    while (i<n) {
        long boy=n-i;
        if (yaz && boy>4096) boy=4096;
        long k=C(yaz,fd,(char *)veri+i,boy);
        SINAMA(k>0);
        i+=k;
    }
}
static unsigned long saat(void) {
    unsigned a,b;
    asm volatile("rdtsc":"=a"(a),"=d"(b)::"memory");
    return a|((unsigned long)b<<32);
}
static void kesme(void) {
    static char b[8192];
    long f=C(2,(long)"/proc/interrupts",0,0), n;
    SINAMA(f>=0);
    while ((n=C(0,f,b,sizeof b))>0) C(1,1,b,n);
    C(3,f,0,0);
}
__attribute__((force_align_arg_pointer))
void _start(void) {
    static unsigned char ar[40]="eth0";
    long f=C(41,2,2,0);
    // SIOCSIFADDR, SIOCSIFNETMASK ve SIOCSIFFLAGS.
    ar[16]=2; ar[20]=10; ar[22]=2; ar[23]=15;
    SINAMA(!C(16,f,0x8916,(long)ar));
    ar[20]=ar[21]=ar[22]=255; ar[23]=0;
    SINAMA(!C(16,f,0x891c,(long)ar));
    ar[16]=1;
    SINAMA(!C(16,f,0x8914,(long)ar));
    SINAMA(!sistem(165,(long)"proc",(long)"/proc",(long)"proc",0,0));
    kesme();
    long fd=baglan();
    unsigned long t[8];
    t[0]=saat();
    for (int i=0;i<16;i++) {
        veri[0]=i; aktar(fd,1,1); aktar(fd,0,1); SINAMA(veri[0]==i);
    }
    t[1]=saat();
    veri[0]=42;
    t[2]=saat();
    aktar(fd,1,1);
    for (long i=0;i<ADET;i++) {
        aktar(fd,0,sizeof veri);
        for (int j=0;j<2048;j++) SINAMA(veri[j]==(2048*i+j)*1000000007);
    }
    t[3]=saat();
    t[4]=saat();
    for (long i=0;i<ADET;i++) {
        for (int j=0;j<2048;j++) veri[j]=(2048*i+j)*1000000007;
        aktar(fd,1,sizeof veri);
    }
    aktar(fd,0,1); SINAMA((veri[0]&255)==255);
    t[5]=saat();
    C(3,fd,0,0);
    t[6]=saat();
    for (int i=0;i<KISA;i++) {
        fd=baglan(); veri[0]=i&255;
        aktar(fd,1,1); aktar(fd,0,1); SINAMA(veri[0]==(i&255));
        C(3,fd,0,0);
    }
    t[7]=saat();
    kesme();
    for (int i=0;i<8;i+=2) {
        unsigned long n=t[i+1]-t[i];
        char b[24]; int j=24;
        do { b[--j]='0'+n%10; n/=10; } while (n);
        C(1,1,b+j,24-j); C(1,1," ",1);
    }
    C(1,1,"OK213\n",6);
    for (;;) {}
}
