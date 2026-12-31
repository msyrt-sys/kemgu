// Aynı girdiyi ayrı bölgelerde, aynı LLVM arka ucuyla derlenen iki sürüme ver.
#include "kdl_bolge.h"
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef const char *S;
typedef struct { int *v; int n, kap, en; KdlBolge *b; } D;
extern D *kdl_dizi_olustur(KdlBolge *,int);
#define CIFT(t,ad,...) extern t ad(KdlBolge *,__VA_ARGS__); extern t eski_##ad(KdlBolge *,__VA_ARGS__)
CIFT(D *,sinif198,S,S);
CIFT(S,kirp_sol,S);
CIFT(S,kirp_sag,S);
CIFT(S,birlestir_liste,D*,S);
CIFT(S,desen198,S,S,S,D*);
CIFT(D *,dizi198,D*,D*,int);
CIFT(D *,aralik_adim,int,int,int);
CIFT(D *,sayi198,D*);
CIFT(int,varyans,D*);
CIFT(D *,sifre_baytlara,D*,int);
CIFT(D *,sifre_sifir32,int);

static void hata(S ad,int i) {
    fprintf(stderr,"EŞLİK FARK %s %d\n",ad,i);
    exit(3);
}
static int ayni(D *x,D *y) {
    return x->n==y->n && x->en==y->en &&
        (!x->n || !memcmp(x->v,y->v,(size_t)x->n*x->en));
}
static unsigned durum=198;
static unsigned sec(void) {
    durum^=durum<<13;
    durum^=durum>>17;
    durum^=durum<<5;
    return durum;
}
#define DIZI(ad,...) if(!ayni(ad(b,__VA_ARGS__),eski_##ad(a,__VA_ARGS__)))hata(#ad,i)
#define METIN(ad,...) if(strcmp(ad(b,__VA_ARGS__),eski_##ad(a,__VA_ARGS__)))hata(#ad,i)

static void desen(KdlBolge *a,KdlBolge *b,S s,S p,S y,int i) {
    D *u=kdl_dizi_olustur(a,4),*v=kdl_dizi_olustur(b,4);
    S ilk=eski_desen198(a,s,p,y,u);
    S son=desen198(b,s,p,y,v);
    if(strcmp(ilk,son)||!ayni(u,v))hata("desen",i);
}

int main(int argc,char **argv) {
    if(argc==3){
        int z[]={INT32_MIN,INT32_MAX};
        D d={z,2,2,4,NULL};
        KdlBolge *b=kdl_bolge_olustur();
        (argv[2][0]=='0'?eski_varyans:varyans)(b,&d);
        return 0;
    }
    int adet=argc>1?atoi(argv[1]):100000;
    S p[]={"Z[0-9]{2}","(Z[0-9]{2})","[","(a|b)+","a*","(a)b?","Z","", "a{63}",
           "[a-z]+","^(a*)$","(Z|a)b","é","a","[Zz]","(x?)*"};
    S uc[]={"", "x", "Z31","ş","\xc0\x80","\xed\xa0\x80","\xf4\x90\x80\x80",
            "\xe2\x82","\x80","\t","\r","\n","a","9","İ","Z"};
    for(int i=0;i<adet;i++){
        int n=i%201,tur=i/201;
        char s[202],q[202],tek[2]={(char)(1+sec()%255),0};
        int x[201],y[201];
        for(int j=0;j<n;j++){
            unsigned z=sec();
            q[j]="AZab123z"[z%8];
            switch(tur%8){
              case 0:s[j]=' ';break;
              case 1:s[j]='0'+z%10;break;
              case 2:s[j]=(char)(1+z%255);break;
              case 3:s[j]=" abZ019\t"[z%8];break;
              case 4:s[j]='a'+z%26;break;
              case 5:s[j]=(j%64==63?'Z':'a');break;
              default:s[j]='a';break;
            }
            x[j]=tur%3?(int)sec():(int)(sec()%100)-50;
            y[j]=(int)sec();
        }
        s[n]=q[n]=0;
        if(n>=2 && tur%9==1){x[0]=INT32_MIN;x[1]=INT32_MAX;}
        if(n&&tur%4){
            S u=uc[(tur/4)%16];
            int k=16*(1+(int)(sec()%12))+tur%3-1;
            if(k<n)memcpy(s+k,u,strlen(u)<(size_t)(n-k)?strlen(u):(size_t)(n-k));
        }
        if(n>65&&tur%8==7)memcpy(s+63,"Z31",3);
        KdlBolge *a=kdl_bolge_olustur(),*b=kdl_bolge_olustur();
        S aranan=(i%3==0?"Z":i%3==1?tek:uc[tur%16]);
        DIZI(sinif198,s,aranan);
        METIN(kirp_sol,s);
        METIN(kirp_sag,s);
        S v[]={s,q,aranan};
        int l=tur%3?2:i%4;
        D d={(int*)v,l,3,sizeof(S),NULL};
        METIN(birlestir_liste,&d,uc[i%16]);
        // Hem bozuk desenleri hem de her turda başarılı bir derlemeyi karşılaştır.
        desen(a,b,s,p[i%16],uc[tur%16],i);
        desen(a,b,s,q,aranan,i);
        // Geri yazma yolunda bitişik eşleşmeler ve metin sonu.
        desen(a,b,q,"a","X",i);
        if(i%7==0)desen(a,b,q,s,"",i);
        D dx={x,n,n,4,NULL},dy={y,n,n,4,NULL};
        int hedef=n?x[sec()%n]:0;
        DIZI(dizi198,&dx,&dy,hedef);
        DIZI(sayi198,&dx);
        DIZI(sifre_baytlara,&dx,n);
        DIZI(sifre_sifir32,n);
        if(!n){DIZI(sifre_sifir32,-1);}
        // Panik vermeyen dar varyans yoluna da her turda gir.
        for(int j=0;j<n;j++)x[j]%=1000;
        DIZI(sayi198,&dx);
        int ilk=(int)(sec()%20001)-10000;
        int adim=(int)(sec()%16)-1;
        DIZI(aralik_adim,ilk,ilk+n,adim);
        if(i%201==0){DIZI(aralik_adim,INT32_MIN,INT32_MAX,INT32_MAX);}
        kdl_bolge_serbest(a);
        kdl_bolge_serbest(b);
    }
    char *uzun=malloc(65539);
    if(!uzun)abort();
    for(int i=65535;i<=65537;i++){
        memset(uzun,'x',i);uzun[i]=0;
        KdlBolge *a=kdl_bolge_olustur(),*b=kdl_bolge_olustur();
        desen(a,b,"",uzun,"",i);
        kdl_bolge_serbest(a);kdl_bolge_serbest(b);
    }
    free(uzun);
    printf("EŞLİK198 OK %d girdi + üç desen sınırı\n",adet);
}
