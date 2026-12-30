// Eski ve yeni gövdeler aynı girdiyi ayrı bölgelerde işler.
#include "kdl_bolge.h"
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

typedef struct {void *v; int n,kap,en; KdlBolge *b;} D;
typedef const char *S;
#define CIFT(t,ad,...) extern t ad(KdlBolge *,__VA_ARGS__); extern t eski_##ad(KdlBolge *,__VA_ARGS__)
#define BAK(ad,k) do{if(!(k)){fprintf(stderr,"FARK %s tur=%d n=%d\n",#ad,i,n);return 3;}}while(0)
#define AYNI(ad,...) BAK(ad,ad(b,__VA_ARGS__)==eski_##ad(a,__VA_ARGS__))
#define MET(ad,...) BAK(ad,!strcmp(ad(b,__VA_ARGS__),eski_##ad(a,__VA_ARGS__)))
#define DIZIES(ad,...) BAK(ad,ayni(ad(b,__VA_ARGS__),eski_##ad(a,__VA_ARGS__)))
static uint32_t durum=215;
static uint32_t sec(void){
    durum^=durum<<13;durum^=durum>>17;durum^=durum<<5;
    return durum;
}
static int ayni(D *x,D *y){
    return x->n==y->n&&x->en==y->en&&(!x->n||!memcmp(x->v,y->v,(size_t)x->n*x->en));
}
static int parcalar(D *x,D *y){
    if(x->n!=y->n||x->en!=sizeof(S)||y->en!=sizeof(S))return 0;
    for(int j=0;j<x->n;j++)if(strcmp(((S*)x->v)[j],((S*)y->v)[j]))return 0;
    return 1;
}
#ifdef DIZI
CIFT(int,bul215,D*,int);
CIFT(D*,tek215,D*);
CIFT(_Bool,uye215,D*,int);
CIFT(_Bool,uyem215,D*,S);
CIFT(_Bool,uyef215,D*,double);
CIFT(D*,tablo_olustur,int);
CIFT(int,tablo_koy,D*,int,int);
CIFT(_Bool,tablo_var_mi,D*,int);
CIFT(_Bool,tablo_sil,D*,int);
#endif

int main(int argc,char **argv){
    if(argc!=2||atoi(argv[1])<=0)return 2;
    int adet=atoi(argv[1]);
    for(int i=0;i<adet;i++){
        int n=i<70?i:sec()%97;
        KdlBolge *a=kdl_bolge_olustur(),*b=kdl_bolge_olustur();
#ifdef DIZI
        int v[97];double f[97];S l[97];
        S ornek[]={"","ç","abc","x","y","z","ı","İ","q"};
        for(int j=0;j<n;j++){
            v[j]=i%5==0?7:i%2?(int)sec():(int)(sec()%19);
            l[j]=ornek[sec()%9];
            f[j]=j%7==0?NAN:j%5==0?-0.0:v[j];
        }
        D x={v,n,n,4,NULL},y={f,n,n,8,NULL},z={l,n,n,sizeof(S),NULL};
        int h=n&&i%2?v[sec()%n]:(int)sec();
        S m=ornek[sec()%9];
        if(n>=8){
            AYNI(uye215,&x,v[7]);
            AYNI(bul215,&x,v[2]);
        }
        AYNI(bul215,&x,h);
        AYNI(uye215,&x,h);AYNI(uyem215,&z,m);AYNI(uyef215,&y,i%2?NAN:0.0);
        DIZIES(tek215,&x);
        int k=i%3?n:1<<(sec()%7);
        D *u=eski_tablo_olustur(a,k),*w=tablo_olustur(b,k);
        BAK(tablo_olustur,ayni(u,w));
        if(k<1)k=1;
        for(int j=0;j<k+4;j++){
            int t=i%3==1?(j-1)*k-1:(int)sec();
            if(j==0)t=INT32_MIN;
            if(j==1)t=INT32_MAX;
            BAK(tablo_koy,tablo_koy(b,w,t,j)==eski_tablo_koy(a,u,t,j));
            BAK(tablo_var_mi,tablo_var_mi(b,w,t)==eski_tablo_var_mi(a,u,t));
            if(j%7==5)BAK(tablo_sil,tablo_sil(b,w,t)==eski_tablo_sil(a,u,t));
            if(j%2)t=(int)sec();
            BAK(tablo_var_mi,tablo_var_mi(b,w,t)==eski_tablo_var_mi(a,u,t));
        }
        BAK(tablo_son,ayni(w,u));
#endif
        kdl_bolge_serbest(a);kdl_bolge_serbest(b);
    }
    printf("EŞLİK OK %s %d\n",argv[0],adet);
    return 0;
}
