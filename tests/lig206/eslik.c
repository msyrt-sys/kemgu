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
#ifdef JSON
CIFT(S,agac206,S,int64_t,double,int);
CIFT(S,dizgi206,S);
#endif

int main(int argc,char **argv){
    if(argc!=2)return 2;
    int adet=atoi(argv[1]);
    for(int i=0;i<=adet;i++){
        int n=i==adet?M:i%513;
        KdlBolge *a=kdl_bolge_olustur(),*b=kdl_bolge_olustur();
#ifdef JSON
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
