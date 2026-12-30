// Ayrı ve örtüşen alanları, panikte bile bütün baytlarıyla karşılaştır.
// Boydan büyük depo, yanlış bir sonraki göze yazımını da gösterir.
#define _POSIX_C_SOURCE 200809L
#include <stdint.h>
#include <setjmp.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>

typedef int32_t I;
typedef struct {void *v; I n, kap, en; void *bolge;} Dizi;
extern I ofset(void *, Dizi *, Dizi *, I, I);
extern I maske(void *, Dizi *, Dizi *, I);
extern I satir(void *, Dizi *, I);
extern I toplu(void *, Dizi *, Dizi *, Dizi *, Dizi *, Dizi *, I);
extern I cift(void *, Dizi *, Dizi *, I, I, I);
extern I indirgeme(void *, Dizi *, I, I, I);
extern I agac(void *, Dizi *, Dizi *, I);
extern I paket(void *, Dizi *, I, I);
extern I gom(void *, Dizi *, I);
extern I kirp(void *, Dizi *, I);
extern I azalan(void *, Dizi *, Dizi *, I, I);

static sigjmp_buf geri;
static void panik(int s) { siglongjmp(geri, s); }
static I veri[5][16];
static double kesir[2][16];
static Dizi d[7];
static const I uc[] = {0,1,-1,INT32_MAX,INT32_MIN,2,5,8,9,16,17,23,INT32_MAX-15,INT32_MAX-16};
#define SAY(a) ((int)(sizeof(a)/sizeof(*(a))))

static void hazirla(int t) {
    for (int k=0;k<7;++k) {
        d[k]=(Dizi){k<5 ? (void *)veri[k] : (void *)kesir[k-5],8,16,k<5?4:8,NULL};
        for (int i=0;i<16;++i) {
            if (k<5) veri[k][i]=(i+3*k)%8;
            else kesir[k-5][i]=(i-5*k)/8.0;
        }
    }
    int no=t%SAY(uc), kip=t/SAY(uc);
    if (kip==1) veri[0][2]=uc[no];
    if (kip==2) veri[1][2]=uc[no];
    if (kip==3) veri[0][3]=uc[no];
    if (kip==4) d[no%7].n=no%4;
    if (kip==5 || kip==6) {
        int k=no%2;
        d[4]=d[k]; d[6]=d[5];
        if (kip==6) { d[4].v=veri[k]+2; d[6].v=kesir[0]+1; }
        veri[2][0]=13;
    }
    if (kip==7) { d[0].v=veri[4]+1; d[0].n=7; d[5].v=kesir[1]+1; }
    if (kip==8) d[no%5].en=2;
    if (kip==9) veri[4][no%8]=uc[no];
    if (kip==10) d[no%7].n=0;
}

static I kos(int f, int t) {
    I u=uc[t%SAY(uc)], kip=t/SAY(uc);
    switch(f) {
    case 0: return satir(NULL,d+4,kip?6:u);
    case 1: return toplu(NULL,d,d+1,d+2,d+3,d+4,kip?5:u);
    case 2: return cift(NULL,d+5,d+6,kip==1?u:3,kip==2?u:2,kip==3?u:0);
    case 3: return indirgeme(NULL,d,kip==4?u:6,kip==5?u:1,kip==6?u:0);
    case 4: return agac(NULL,d,d+4,t%10);
    case 5: return paket(NULL,d+4,kip==1?u:0,kip==2?u:6);
    case 6: return gom(NULL,d+4,t%4);
    case 7: return kirp(NULL,d+4,kip?8:u);
    case 9: return ofset(NULL,d,d+4,kip==2?u:6,kip==1?u:2);
    case 10: return maske(NULL,d,d+4,kip==2?u:6);
    default: return azalan(NULL,d,d+4,kip==2?u:2,kip==3?u:6);
    }
}

int main(void) {
    struct sigaction islem={0};
    islem.sa_handler=panik;
    sigemptyset(&islem.sa_mask);
    if (sigaction(SIGABRT,&islem,NULL)) return 2;
    for (volatile int f=0;f<11;++f) for (volatile int t=0;t<11*SAY(uc);++t) {
        hazirla(t);
        volatile I r=0;
        int hata=sigsetjmp(geri,1);
        if (!hata) r=kos(f,t);
        printf("%d %d %d %d\n",f,t,hata,r);
        if (fwrite(veri,sizeof veri,1,stdout)!=1 || fwrite(kesir,sizeof kesir,1,stdout)!=1) return 3;
    }
    return 0;
}
