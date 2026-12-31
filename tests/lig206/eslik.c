// Gerçek kitaplıkların sonuçlarını karşılaştır. Çökme fark sayılmaz.
#include "kdl_bolge.h"
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include <math.h>

#define CIFT(t,ad,...) extern t ad(KdlBolge *,__VA_ARGS__); extern t eski_##ad(KdlBolge *,__VA_ARGS__)
#define BAK(ad,k) do{if(!(k)){fprintf(stderr,"FARK %s tur=%d n=%d\n",#ad,i,n);return 3;}}while(0)
#define MET(ad,...) BAK(ad,!strcmp(ad(b,__VA_ARGS__),eski_##ad(a,__VA_ARGS__)))
typedef const char *S;
static uint32_t durum=206;
static uint32_t sec(void){
    durum^=durum<<13; durum^=durum>>17; durum^=durum<<5;
    return durum;
}
#define M (1<<20)
#if defined(SINIR) || defined(ARAMA)
typedef struct {void *v; int n,kap,en; KdlBolge *b;} D;
static int ayni(D *a,D *b){
    return a->n==b->n && a->en==b->en && (!a->n || !memcmp(a->v,b->v,(size_t)a->en*a->n));
}
#endif
#ifdef SINIR
CIFT(D*,bir206,D*,D*);
CIFT(D*,obek206,D*);
CIFT(int,kars206,D*,D*);
#elif defined(ARAMA)
CIFT(D*,ara206,S,S);
CIFT(S,degistir_ilk,S,S,S);
CIFT(D*,bol_metin,S,S);
static int parcalar(D *a,D *b){
    if(a->n!=b->n || a->en!=sizeof(S) || b->en!=sizeof(S))return 0;
    for(int j=0;j<a->n;j++)if(strcmp(((S*)a->v)[j],((S*)b->v)[j]))return 0;
    return 1;
}
#else
CIFT(S,agac206,S,int64_t,double,int);
CIFT(S,dizgi206,S);
#endif

int main(int argc,char **argv){
    if(argc!=2)return 2;
    int adet=atoi(argv[1]);
    for(int i=0;i<=adet;i++){
        int n=i==adet?M:i%513;
        KdlBolge *a=kdl_bolge_olustur(),*b=kdl_bolge_olustur();
#ifdef SINIR
        static double v[M/8],w[M/8],u[M/8];
        if(i==adet)n=M/8;
        int m=i%3 ? n : sec()%(n+1);
        for(int j=0;j<n;j++){
            // Sayısal eşitlikte +0 ve -0 sırasını bayt karşılaştırması ayırır.
            double x=i%2 ? j/5 : (int)(sec()%17)-8;
            v[j]=x==0 ? -0.0 : x;
            w[j]=x==0 ? 0.0 : x;
        }
        if(n && i%5==0)v[sec()%n]=NAN;
        if(m && i%7==1)w[m-1]+=1;
        D x={v,n,n,8,NULL},y={w,m,n,8,NULL},z={u,n,n,8,NULL};
        BAK(bir206,ayni(bir206(b,&x,&y),eski_bir206(a,&x,&y)));
        BAK(kars206,kars206(b,&x,&y)==eski_kars206(a,&x,&y));
        memcpy(u,v,n*sizeof(double));
        BAK(obek206,ayni(obek206(b,&x),eski_obek206(a,&z)));
#elif defined(ARAMA)
        static char s[M+1],p[4097];
        int m=i==adet?4096:(int)(sec()%81);
        for(int j=0;j<n;j++)s[j]=i%2 ? 'a' : (char)(1+sec()%255);
        for(int j=0;j<m;j++)p[j]=i%2 ? 'a' : (char)(1+sec()%255);
        if(m && i%3==0)p[m-1]='b';
        if(m<=n && i%7==0)memcpy(s+sec()%(n-m+1),p,m);
        s[n]=0; p[m]=0;
        BAK(ara206,ayni(ara206(b,s,p),eski_ara206(a,s,p)));
        BAK(bol_metin,parcalar(bol_metin(b,s,p),eski_bol_metin(a,s,p)));
        MET(degistir_ilk,s,p,"!");
#else
        static char s[M+1];
        for(int j=0;j<n;j++){
            unsigned v=sec();
            s[j]=i%3==0?(char)(1+v%255):i%3==1?(char)('a'+v%26):"XYZ\t\r\n\x01\x08\x1f\"\\a"[v%12];
        }
        if(n>=17 && i%7==2)memcpy(s+14,"\xed\xa0\x80",3);
        s[n]=0;
        int64_t x=(uint64_t)sec()<<32;
        x|=sec();
        if(i%13==0)x=INT64_MIN;
        if(i%13==1)x=INT64_MAX;
        if(i%13==2)x=0;
        double y;
        memcpy(&y,&x,sizeof y);
        if(i%2)y=(int32_t)sec()/1000000.0;
        if(i%31==5)y=INFINITY;
        if(i%31==6)y=-0.0;
        MET(dizgi206,s);
        MET(agac206,s,x,y,i%3-1);
#endif
        kdl_bolge_serbest(a); kdl_bolge_serbest(b);
    }
    printf("EŞLİK OK %s %d + 1 MiB\n",argv[0],adet);
}
