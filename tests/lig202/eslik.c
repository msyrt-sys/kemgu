// Ayrı bölgeler ve yerinde işlemler için bağımsız kopyalar.
#include "kdl_bolge.h"
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
typedef const char *S;
typedef struct {int *v;int n,kap,en;KdlBolge *b;} D;
extern D *kdl_dizi_olustur(KdlBolge *,int);
#define CIFT(t,ad,...) extern t ad(KdlBolge *,__VA_ARGS__); extern t eski_##ad(KdlBolge *,__VA_ARGS__)
#define BAK(ad,k) do{if(!(k)){fprintf(stderr,"FARK %s tur=%d n=%d\n",#ad,i,n);exit(3);}}while(0)
#define DENETLE(ad,...) BAK(ad,ayni(ad(b,__VA_ARGS__),eski_##ad(a,__VA_ARGS__)))
#define MET(ad,...) BAK(ad,!strcmp(ad(b,__VA_ARGS__),eski_##ad(a,__VA_ARGS__)))
#define SAY(ad,...) BAK(ad,ad(b,__VA_ARGS__)==eski_##ad(a,__VA_ARGS__))
static int ayni(D *x,D *y){
    if(x->n!=y->n||x->en!=y->en)return 0;
    if(x->en==sizeof(S)){
        for(int j=0;j<x->n;j++)if(strcmp(((S*)x->v)[j],((S*)y->v)[j]))return 0;
        return 1;
    }
    return !x->n||!memcmp(x->v,y->v,(size_t)x->en*x->n);
}
static unsigned durum=202;
static unsigned sec(void){
    durum^=durum<<13;durum^=durum>>17;durum^=durum<<5;
    return durum;
}
#ifdef METIN
CIFT(D*,bul202,S,S);
CIFT(D*,kod_noktalari,S);
CIFT(S,degistir_ilk,S,S,S);
CIFT(S,tekrarla,S,int);
CIFT(S,birlestir_uc,S,S,S);
CIFT(S,birlestir_liste,D*,S);
CIFT(S,desen198,S,S,S,D*);
CIFT(S,json202,S);
#elif DOSYA
CIFT(S,tek202,S,D*);
CIFT(S,hepsi202,S,D*);
CIFT(S,uzanti,S);
#elif DIZI
CIFT(D*,mat_topla,D*,D*);
CIFT(D*,mat_skaler_carp,D*,int);
CIFT(D*,mat_transpoze,D*,int,int);
CIFT(D*,bir202,D*,D*);
CIFT(D*,obek202,D*);
CIFT(int,esit202,D*,D*);
static void panik(S kip,int yeni){
    KdlBolge *a=kdl_bolge_olustur();
    int v[32]={0};v[15]=INT32_MAX;
    D x={v,32,32,4,NULL},y=x;
    if(!strcmp(kip,"boy"))y.n--;
    if(!strcmp(kip,"transpoze"))(yeni?mat_transpoze:eski_mat_transpoze)(a,&x,3,11);
    else if(!strcmp(kip,"skaler_carp"))(yeni?mat_skaler_carp:eski_mat_skaler_carp)(a,&x,2);
    else (yeni?mat_topla:eski_mat_topla)(a,&x,&y);
}
#else
CIFT(int,kars202,D*,D*);
CIFT(int64_t,sik202,D*);
#endif
#define M (1<<20)
int main(int argc,char **argv){
#ifdef DIZI
    if(argc==3){panik(argv[1],atoi(argv[2]));return 1;}
#endif
    int adet=atoi(argv[1]);
    static char s[M+1];
    static int v[M/4],w[M/4];
#ifdef DOSYA
    FILE *f=fopen("kaynak","w+b");
    if(!f)abort();
#endif
    for(int i=0;i<=adet;i++){
        int n=i==adet?M:i%321;
#ifdef METIN
        // Hem 16'lık taramayı hem geniş taramaya geçişin iki yanını dolaş.
        if(i<adet)n=i%1025;
#endif
#if DOSYA || METIN
        if(i>=321&&i<=323)n=65536+i-322;
#endif
        KdlBolge *a=kdl_bolge_olustur(),*b=kdl_bolge_olustur();
#if METIN || DOSYA
        for(int j=0;j<n;j++){
            unsigned z=sec();
            s[j]=i%3==0?(char)(1+z%255):"aZ31b./x\r\n92a\taz"[z%16];
        }
        if(n>=66&&i%5==1)memcpy(s+63,"Z31",3);
        if(n>=17&&i%7==2)memcpy(s+14,"\xed\xa0\x80",3);
        s[n]=0;
#ifdef METIN
        S desenler[]={"Z[0-9]{2}","(Z[0-9]{2})","[0-9]{2}","(a|aa)b","(a*)*","a{63}",
          "((a))","(a)(b)","x{0}","(ab){2}","[z-a]","[","ş","(Z31)","(a|a(b))",""};
        S aranan[]={"Z","aa","aZa","Z31","","\x80","ş","aaaab","a","\xed\xa0\x80"};
        S p=aranan[i%10],y=aranan[sec()%10];
        if(i==adet){p="Z31";y="X";}
        DENETLE(bul202,s,p);
        DENETLE(kod_noktalari,s);
        MET(degistir_ilk,s,p,y);
        MET(tekrarla,s,i==adet?3:i%11-1);
        MET(degistir_ilk,s,"Z","X");
        MET(birlestir_uc,s,p,y);
        S liste[]={p,s,y,s};
        D d={(int*)liste,i%5,4,sizeof(S),NULL};
        MET(birlestir_liste,&d,p);
        MET(json202,s);
        char k[64];
        snprintf(k,sizeof k,"(%c[%c-%c]{%d})",'A'+sec()%26,'0'+sec()%5,'5'+sec()%5,1+i%62);
        S rx[]={desenler[i%16],k,i==adet?s:"(a[0-9]{2}b)"};
        for(int j=0;j<3;j++){
            D *u=kdl_dizi_olustur(a,4),*t=kdl_dizi_olustur(b,4);
            BAK(desen,!strcmp(eski_desen198(a,s,rx[j],y,u),desen198(b,s,rx[j],y,t))&&ayni(u,t));
        }
#else
        MET(uzanti,s);
        if(n&&i%7==0)s[sec()%n]=0;
        if(i==adet||n>=65535){memset(s,'x',n);s[n-1]=13;}
        rewind(f);
        if(fwrite(s,1,n,f)!=(size_t)n||fflush(f)||ftruncate(fileno(f),n))abort();
        for(int j=0;j<2;j++){
            D *u=kdl_dizi_olustur(a,sizeof(S)),*t=kdl_dizi_olustur(b,sizeof(S));
            S yol=i%997==1?"yok":"kaynak";
            S eski=(j?eski_tek202:eski_hepsi202)(a,yol,u);
            S yeni=(j?tek202:hepsi202)(b,yol,t);
            BAK(dosya,!strcmp(eski,yeni)&&ayni(u,t));
        }
#endif
#else
        if(i==adet)n=M/4;
        for(int j=0;j<n;j++)v[j]=w[j]=(int)(sec()%(i%2?17:20001))-8;
        D x={v,n,n,4,NULL},y={w,n,n,4,NULL};
        if(n&&i%3==1)w[sec()%n]++;
        if(n>=16&&i%11==1){w[3]++;w[14]--;}
        if(n&&i%3==2)y.n--;
#ifdef DIZI
        SAY(esit202,&x,&y);
        y.n=n;
        DENETLE(mat_topla,&x,&y);
        int skaler=(int)(sec()%2001)-1000;
        if(n>=16&&i%23==7){
            v[0]=INT32_MIN;v[15]=INT32_MAX;w[0]=INT32_MAX;w[15]=INT32_MIN;
            DENETLE(mat_topla,&x,&y);
            skaler=1;
        }
        DENETLE(mat_skaler_carp,&x,skaler);
        int m=1+i%19;
        if(n%m)m=1;
        if(i==adet)m=512;
        DENETLE(mat_transpoze,&x,n/m,m);
        DENETLE(bir202,&x,&y);
        memcpy(w,v,4*n);
        BAK(obek,ayni(eski_obek202(a,&x),obek202(b,&y)));
#else
        SAY(kars202,&x,&y);
        if(i%5==1&&n>2){v[1]=INT32_MIN;v[2]=INT32_MAX;}
        SAY(sik202,&x);
#endif
#endif
        kdl_bolge_serbest(a);kdl_bolge_serbest(b);
    }
#ifdef DOSYA
    if(fclose(f))abort();
#endif
    printf("EŞLİK OK %s %d + 1 MiB\n",argv[0],adet);
}
