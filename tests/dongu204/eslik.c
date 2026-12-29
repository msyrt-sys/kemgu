// KEMGU çağrılarından bağımsız, işaretsiz aritmetikle 32 bit sarma kâhini.
#include "kdl_bolge.h"
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <signal.h>
#include <string.h>
#include <unistd.h>
typedef struct { uint32_t *v; int n, kap, en; KdlBolge *bolge; } D;
typedef struct { uint32_t (*f)(KdlBolge *, uint32_t); void *ortam; } Is;
extern uint32_t atla204(KdlBolge *,D *,int);
extern int aktar204(KdlBolge *,D *,D *,int), izle204(KdlBolge *,D *,D *);
extern uint32_t buyut204(KdlBolge *,D *,D *,int), bagla204(KdlBolge *,D *,D *);
extern uint32_t degis204(KdlBolge *,D *,Is);
extern D *kdl_dizi_olustur(KdlBolge *,int);
static uint32_t durum=204;
static uint32_t sec(void) {
    durum^=durum<<13;
    durum^=durum>>17;
    durum^=durum<<5;
    return durum;
}
static D *baslik;
static uint32_t iz[64];
static uint32_t kisalt(KdlBolge *b,uint32_t x) {
    (void)b;
    baslik->n=1;
    return x;
}
// Panik anındaki yazmaları bildir, SIGABRT olağan biçimde sonlansın.
static void bildir(int sig) {
    (void)sig;
    if(write(STDOUT_FILENO,iz,sizeof iz)!=sizeof iz)_exit(4);
}
#define DENE(kural,kosul) do {if(!(kosul)){fprintf(stderr,"FARK %s %d\n",kural,r);return 3;}} while(0)
int main(int argc,char **argv) {
    if(argc==2) {
        int n=atoi(argv[1]);
        if(n<0||n>61)return 2;
        uint32_t v[64];
        for(int i=0;i<64;i++)v[i]=i+1;
        D a={v,n+2,64,4,NULL},b={iz,n,64,4,NULL};
        signal(SIGABRT,bildir);
        return izle204(NULL,&a,&b);
    }
    for(int r=0;r<100000;r++) {
        uint32_t x[64],y[64],bek[64];
        int n=sec()%65,m=sec()%65,ilk=sec()%67;
        for(int i=0;i<64;i++){x[i]=sec();y[i]=sec();}
        D a={x,n,64,4,NULL},b={y,m,64,4,NULL};
        uint32_t t=0;
        for(int i=ilk;i<n;i+=2)t+=x[i];
        DENE("adim",atla204(NULL,&a,ilk)==t);
        t=n?x[0]:0;
        if(n)for(int i=2;i<m;i+=2)t+=y[i];
        DENE("bagla",bagla204(NULL,&a,&b)==t);
        baslik=&a;
        DENE("kisalt",degis204(NULL,&a,(Is){kisalt,NULL})==(n?x[0]:0));
        a.n=n;
        int ayni=sec()&1;
        int son=ayni||n<m?n:m;
        D *hedef=ayni?&a:&b;
        memcpy(bek,hedef->v,sizeof bek);
        for(int i=1;i<son;i++)bek[i]=(ayni?bek:x)[i-1]+1;
        DENE("aktar",aktar204(NULL,&a,hedef,son)==(son?son:1));
        DENE("takma",!memcmp(bek,hedef->v,sizeof bek));
        KdlBolge *rho=kdl_bolge_olustur();
        D *d=kdl_dizi_olustur(rho,4);
        t=0;
        for(int i=0;i<n;i++)t+=ayni?(uint32_t)i:x[i];
        DENE("buyut",buyut204(rho,ayni?d:&a,d,n)==t && d->n==n);
        for(int i=0;i<n;i++)DENE("ekle",d->v[i]==(uint32_t)i);
        kdl_bolge_serbest(rho);
    }
    int r=100000;
    DENE("bos",atla204(NULL,NULL,0)==0);
    _Alignas(uint32_t) uint8_t dar[]={7,8,9,10,11};
    D d={(uint32_t*)(void*)dar,5,5,1,NULL};
    DENE("dar",atla204(NULL,&d,0)==(uint32_t)(dar[0]+dar[2]+dar[4]));
    puts("100000 eşlik geçti");
}
