// C ve KEMGU ayrı tamponlara, aynı girişle çalışır.
#include <stdlib.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
typedef struct { void *v; int n, kap, en; void *bolge; } D;
typedef struct { int x,y,z,w; } Oge;
typedef struct { D *d; int n; } Kutu;
#define PARAM void *rho, void *g, D *h, D *l, int n
#define ARG rho,g,h,l,n
typedef double (*Islev)(PARAM);
enum Kip { duz, alan, ref, ic, matris };
enum Tur { T_tam32,T_tam64,T_tam8,T_dtam8,T_tam16,T_kesirli32,T_kesirli64,T_Oge };
typedef struct { const char *ad; enum Kip kip; enum Tur tur; int en; Islev c,k; } Is;
#include "isler.h"
static int64_t komut;
void say195(int n) { komut+=n; }

static double zaman(void) {
    struct timespec t;
    if(clock_gettime(CLOCK_THREAD_CPUTIME_ID,&t))abort();
    return 1e9*t.tv_sec+t.tv_nsec;
}
static D ayir(int n,int en) {
    D d={calloc(n,en),n,n,en,NULL};
    if(!d.v)abort();
    return d;
}
static void doldur(D a,enum Tur tur) {
    for(int i=0;i<a.n;i++) {
        int x=(i*37+13)%31-15;
        switch(tur) {
        case T_tam32: ((int*)a.v)[i]=x;break;
        case T_tam64: ((int64_t*)a.v)[i]=x;break;
        case T_tam8: ((int8_t*)a.v)[i]=x;break;
        case T_dtam8: ((uint8_t*)a.v)[i]=x;break;
        case T_tam16: ((int16_t*)a.v)[i]=x*101;break;
        case T_kesirli32: ((float*)a.v)[i]=x/7.0f;break;
        case T_kesirli64: ((double*)a.v)[i]=x/7.0;break;
        case T_Oge: ((Oge*)a.v)[i]=(Oge){x,-x,x+7,2*x};break;
        }
    }
}
static void olc(Is is,int boy,int prova) {
    int sutun=boy>=1048576?1024:boy>=8192?128:boy<8?boy:8;
    int iki=is.kip==ic||is.kip==matris;
    int n=iki?sutun:boy, satir=boy/sutun;
    D a[2],b[2],c[2],m[2],*p[2],*sira[2];
    Kutu kutu[2];
    void *g[2];
    Islev f[]={is.c,is.k};
    for(int j=0;j<2;j++) {
        a[j]=ayir(boy,is.en);
        doldur(a[j],is.tur);
        b[j]=ayir(iki?satir:boy,4);
        c[j]=ayir(boy,4);
        for(int i=0;i<b[j].n;i++) ((int*)b[j].v)[i]=i%17-8;
        p[j]=a+j;
        kutu[j]=(Kutu){p[j],n};
        g[j]=a+j;
        if(is.kip==ref)g[j]=p+j;
        if(is.kip==alan)g[j]=kutu+j;
        if(is.kip==ic) {
            m[j]=ayir(satir,sizeof(D*));
            sira[j]=calloc(satir,sizeof(D));
            for(int i=0;i<satir;i++){
                sira[j][i]=(D){(int*)a[j].v+i*n,n,n,4,NULL};
                ((D**)m[j].v)[i]=sira[j]+i;
            }
            g[j]=m+j;
        }
    }
    int tekrar=prova?1:1+524288/boy;
    for(int r=0;r<(prova?1:10);r++) {
        double t[2],deger[2];
        komut=0;
        for(int k=0;k<2;k++) {
            int j=k^(r&1);
            double bas=zaman(),top=0;
            for(int i=0;i<tekrar;i++)top+=f[j](NULL,g[j],b+j,c+j,n);
            t[j]=(zaman()-bas)/tekrar;
            deger[j]=top;
        }
        if(deger[0]!=deger[1]||memcmp(a[0].v,a[1].v,boy*is.en)||
           memcmp(b[0].v,b[1].v,b[0].n*4)||memcmp(c[0].v,c[1].v,boy*4)) {
            fprintf(stderr,"FARK %s %d %.17g %.17g\n",is.ad,boy,deger[0],deger[1]);
            exit(3);
        }
        if(prova||r)printf("%s %d %.5f %.5f %lld\n",is.ad,boy,t[0],t[1],(long long)komut);
    }
    for(int j=0;j<2;j++){
        free(a[j].v);free(b[j].v);free(c[j].v);
        if(is.kip==ic){ free(m[j].v);free(sira[j]); }
    }
}
int main(int argc,char **argv) {
    for(int i=0;i<sizeof(isler)/sizeof(*isler);i++) {
        if(argc==2)olc(isler[i],8192,1);
        else {
            int boy[]={1,8,16,64,8192,1048576};
            for(int j=0;j<6;j++)olc(isler[i],boy[j],0);
        }
    }
}
