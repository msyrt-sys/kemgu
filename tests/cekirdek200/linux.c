// Dalga 186 ile aynı saat, boru ve çocuk çıkış denetimi.
#define main onceki_deney
#include "../hizos186/linux.c"
#undef main
#include <stdint.h>

static uint32_t ekran[64][128], kaynak[64][128], iz[64][128];
static unsigned char font[128][16];
static void ozet(int no) {
    uint32_t v = 1;
    for (int y=0; y<64; ++y)
        for (int x=0; x<128; ++x)
            v = (v*257+ekran[y][x]) & 0x7fffffff;
    printf("resim%d %u\n", no, v);
}

// Her turun sonucu dışarıdan gözlenebilir. Derleyici aynı kareyi döngüden atmasın.
static void gorunur(void) { __asm__ volatile("" ::: "memory"); }

static int kare(void) {
    int n = 0;
    for (int y=0; y<64; y+=8) {
        for (int x=0; x<128; x+=8) {
            int fark = 0;
            for (int j=y; j<y+8; ++j)
                fark |= memcmp(&iz[j][x], &ekran[j][x], 32);
            if (fark) {
                for (int j=y; j<y+8; ++j)
                    memcpy(&iz[j][x], &ekran[j][x], 32);
                ++n;
            }
        }
    }
    return n;
}

static void ciz(void) {
    assert(fread(font, 1, sizeof font, stdin) == sizeof font);
    for (int y=0; y<64; ++y)
        for (int x=0; x<128; ++x)
            kaynak[y][x]=(128*y+x)*13;
    long bas = simdi();
    for (int i=0; i<64; ++i) {
        for (int y=0; y<64; ++y)
            for (int x=0; x<128; ++x) ekran[y][x]=100+i;
        for (int y=0; y<56; ++y)
            memcpy(&ekran[y+4][8], kaynak[y], 112*4);
        gorunur();
    }
    bildir("bilesik", bas);
    ozet(1);
    bas = simdi();
    for (int i=0; i<128; ++i) {
        for (int j=0; j<16; ++j) {
            int kod = "KEMGUKEMGUKEMGUK"[j];
            for (int y=0; y<16; ++y)
                for (int x=0; x<8; ++x)
                    ekran[y][8*j+x]=(font[kod][y] & (128>>x)) ? 123456 : 654321;
        }
        gorunur();
    }
    bildir("yazi", bas);
    ozet(2);
    bas = simdi();
    for (int i=0; i<64; ++i) {
        memmove(ekran, &ekran[4], 60*sizeof ekran[0]);
        memmove(&ekran[4], ekran, 60*sizeof ekran[0]);
        gorunur();
    }
    bildir("kaydir", bas);
    ozet(3);
    assert(kare()==128);
    bas = simdi();
    for (int i=0; i<64; ++i) {
        assert(kare()==0);
        gorunur();
    }
    bildir("sabit", bas);
    ekran[63][127]=321;
    assert(kare()==1 && kare()==0);
    ozet(4);
}

static void cift(void) {
    int fd[2];
    struct sockaddr_in u[2];
    for (int i=0; i<2; ++i) {
        fd[i]=socket(AF_INET, SOCK_DGRAM, 0);
        u[i]=(struct sockaddr_in){.sin_family=AF_INET, .sin_addr.s_addr=htonl(INADDR_LOOPBACK)};
        assert(fd[i]>=0 && bind(fd[i], (struct sockaddr *)&u[i], sizeof u[i])==0);
        socklen_t n=sizeof u[i];
        assert(getsockname(fd[i], (struct sockaddr *)&u[i], &n)==0);
    }
    long bas=0;
    for (int i=0; i<=64; ++i) {
        if (i==1) bas=simdi();
        veri[0]=i;
        assert(sendto(fd[0], veri, 1, 0, (struct sockaddr *)&u[1], sizeof u[1])==1);
        struct sockaddr_in a;
        socklen_t n=sizeof a;
        assert(recvfrom(fd[1], veri+1, 1, 0, (struct sockaddr *)&a, &n)==1 && veri[1]==i);
        assert(a.sin_port==u[0].sin_port && a.sin_addr.s_addr==u[0].sin_addr.s_addr);
    }
    bildir("cift", bas);
    assert(close(fd[0])==0 && close(fd[1])==0);
}

int main(int argc, char **argv) {
    if (argc==1) return 0;
    assert(argc==2 && sysconf(_SC_PAGESIZE)==4096);
    cpu_set_t tek;
    CPU_ZERO(&tek);
    CPU_SET(atoi(argv[1]), &tek);
    assert(sched_setaffinity(0, sizeof tek, &tek)==0);
    pid_t kim=getpid();
    long bas=simdi();
    for (int i=0; i<8192; ++i) assert(syscall(SYS_getpid)==kim);
    bildir("pid",bas);
    volatile unsigned char *p=mmap(NULL,128*4096,PROT_READ|PROT_WRITE,MAP_ANONYMOUS|MAP_PRIVATE,-1,0);
    assert(p!=MAP_FAILED);
    bas=simdi();
    for (int i=0; i<128; ++i) {
        assert(p[i*4096]==0);
        p[i*4096]=186;
    }
    bildir("sayfa",bas);
    assert(munmap((void *)p,128*4096)==0);
    for (int i=0; i<=8; ++i) {
        if (i==1) bas=simdi();
        pid_t pid;
        char *args[]={argv[0], NULL};
        assert(posix_spawn(&pid,argv[0],NULL,NULL,args,environ)==0);
        bekle(pid);
    }
    bildir("surec",bas);
    boru();
    unsigned char *d[128];
    for (int i=0; i<2; ++i) {
        if (i) bas=simdi();
        for (int j=0; j<128; ++j) {
            d[j]=malloc(256);
            assert(d[j]);
            d[j][0]=j;
        }
        if (i) bildir("ayir",bas);
        for (int j=0; j<128; ++j) assert(d[j][0]==j);
        if (i) bas=simdi();
        for (int j=127; j>=0; --j) free(d[j]);
        if (i) bildir("iade",bas);
    }
    ciz();
    cift();
    return 0;
}
