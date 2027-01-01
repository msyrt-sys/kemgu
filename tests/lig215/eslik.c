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
#ifdef REGEX
CIFT(int64_t,ara215,S,S);
#endif
#ifdef DOSYA
#include <unistd.h>
CIFT(D*,satir215,S);
#endif
#ifdef JSON
CIFT(S,yaz215,int64_t);
CIFT(S,oku215,S);
CIFT(double,ondalik215,S);
CIFT(S,kesirli64_kisa,double);
CIFT(S,json_kesirli,double);
static int bit_esit(double x,double y){return !memcmp(&x,&y,sizeof x);}
#endif
#ifdef METIN
CIFT(int,ilk215,S,S);
CIFT(int,sozluk_karsilastir,S,S);
CIFT(S,kucukharf,S);
CIFT(S,buyukharf,S);
CIFT(D*,bol_metin,S,S);
CIFT(S,birlestir_liste,D*,S);
CIFT(S,tekrarla,S,int);
CIFT(D*,kod_noktalari,S);
#endif
#ifdef SAYI
CIFT(D*,sirala215,D*);
CIFT(D*,kesir215,D*);
CIFT(D*,ist_sirala_kopya,D*);
#endif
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

#ifdef SAYI
static int bitler(const void *a,const void *b){return memcmp(a,b,8);}
#endif

int main(int argc,char **argv){
    if(argc!=2||atoi(argv[1])<=0)return 2;
    int adet=atoi(argv[1]);
#ifdef DOSYA
    FILE *dosya=fopen("satirlar","wb");
    if(!dosya)abort();
#endif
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
        int kisa[16];
        for(int j=0;j<16;j++)kisa[j]=sec()%13;
        D az={kisa,1+sec()%16,16,4,NULL};
        DIZIES(tek215,&az);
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
        if(k>1){
            tablo_koy(b,w,1,77);
            eski_tablo_koy(a,u,1,77);
        }
        BAK(tablo_son,ayni(w,u));
#endif
#ifdef SAYI
        // Büyük birleştirme yolunda eşi olmayan son dilimi de sına.
        if(i<3){
            int a1[1025],a2[1025],boy=1023+i;
            for(int j=0;j<boy;j++)a1[j]=a2[j]=(int)sec()%257;
            D p1={a1,boy,boy,4,NULL},p2={a2,boy,boy,4,NULL};
            BAK(sirala215,sirala215(b,&p1)==&p1&&eski_sirala215(a,&p2)==&p2&&ayni(&p1,&p2));
        }
        int v[512],w[512],q[512],r[512];double f[97],g[97];
        int m=256+sec()%257;
        for(int j=0;j<m;j++)q[j]=(int)sec();
        q[0]=INT32_MAX;q[1]=INT32_MIN;
        memcpy(r,q,m*sizeof(int));
        D d={q,m,m,4,NULL},o={r,m,m,4,NULL};
        BAK(ist_sirala_kopya,ayni(ist_sirala_kopya(b,&d),eski_ist_sirala_kopya(a,&o))&&ayni(&d,&o));
        for(int j=0;j<n;j++){
            int r=i%6;
            w[j]=v[j]=r==0?j:r==1?-j:r==2?1:r==3?j/4:(int)sec();
            f[j]=i%4==0?(j%2?-0.0:0.0):v[j];
            if(i%4==1)f[j]=j%2?NAN:-(double)j;
            if(i%4==2&&j==n/2)f[j]=NAN;
            // NaN komşu düşüşü örter ama birleşimde -1 öne geçer.
            if(i%16==6)f[j]=j==3?NAN:j<3?j:j-5;
            g[j]=f[j];
        }
        D x={v,n,n,4,NULL},y={w,n,n,4,NULL},u={f,n,n,8,NULL},z={g,n,n,8,NULL};
        BAK(sirala215,sirala215(b,&x)==&x&&eski_sirala215(a,&y)==&y&&ayni(&x,&y));
        // [D-1737] NaN'ın sıradaki yeri tanımsızdır; düz kopya ve iki uçlu birleştirme onu başka yere koyabilir.
        // O durumda hiçbir öğe yitmemeli ve yinelenmemeli. Öteki her girdide ve
        // gizli düşüş örneğinde (i%16==6) çıktı bayt bayt aynıdır.
        int nanli=0;
        for(int j=0;j<n;j++)nanli|=f[j]!=f[j];
        BAK(kesir215,kesir215(b,&u)==&u&&eski_kesir215(a,&z)==&z);
        if(nanli&&i%16!=6){qsort(f,n,8,bitler);qsort(g,n,8,bitler);}
        BAK(kesir215,ayni(&u,&z));
#endif
#ifdef METIN
        char s[1025],p[64];S l[16];
        n=i%37==0?512+sec()%513:sec()%257;
        if(i<5)n=i;
        int m=i%3==0?1:sec()%40;
        for(int j=0;j<n;j++){
            unsigned r=sec();
            s[j]=i%3==0?(char)(1+r%255):i%3==1?"aAbBcD"[r%6]:'a'+r%26;
        }
        if(n>32){
            if(i%7==0)s[0]='I';
            if(i%7==1)s[0]='i';
            if(i%7==2)memcpy(s+4,"İıçĞ",8);
            if(i%7==3)memcpy(s+14,"\xed\xa0\x80",3);
            if(i%7==4)memcpy(s+n-3,"\xf0\x80\x81",3);
        }
        s[n]=0;
        for(int j=0;j<m;j++)p[j]='a'+sec()%5;
        if(m<=n&&i%4==1)memcpy(p,s+sec()%(n-m+1),m);
        p[m]=0;
        AYNI(ilk215,s,p);
        AYNI(sozluk_karsilastir,s,p);
        MET(kucukharf,s);MET(buyukharf,s);
        BAK(bol_metin,parcalar(bol_metin(b,s,p),eski_bol_metin(a,s,p)));
        int k=sec()%17;
        for(int j=0;j<k;j++)l[j]=s+sec()%(n+1);
        D d={l,k,k,sizeof(S),NULL};
        MET(birlestir_liste,&d,p);
        int adet215=(int)(sec()%38)-2;
        MET(tekrarla,s,adet215);
        DIZIES(kod_noktalari,s);
#endif
#ifdef JSON
        S sinir[]={"","0","-0","-0.0","-17","-1.25","1e-9","1E+","00","1.","-.1","-",
          "9223372036854775807","9223372036854775808","9999999999999999999",
          "0123456789012345678","-0123456789012345678","123456789012345678x","-1234567890123456789","12345678901234567890","-9223372036854775808",
          "-9223372036854775809","[9223372036854775807,0]","1e999","   -12.00 ","42x",
          "1.2345678901234567890","-1234567890123456789012345"};
        char s[120],q[160];
        int64_t t=((uint64_t)sec()<<32)|sec();
        double x;memcpy(&x,&t,8);
        if(i%2)x=(int32_t)sec()/10000.0;
        if(i==0){t=INT64_MIN;x=-0.0;}
        if(i==1){t=INT64_MAX;x=NAN;}
        if(i==2)x=INFINITY;
        if(i==3)x=-INFINITY;
        MET(yaz215,t);
        MET(kesirli64_kisa,x);
        MET(json_kesirli,x);
        if(isfinite(x)){
            char *son;
            double y=strtod(kesirli64_kisa(b,x),&son);
            BAK(gidis_donus,! *son&&bit_esit(x,y));
        }
        if(i<sizeof sinir/sizeof *sinir){
            MET(oku215,sinir[i]);
            BAK(ondalik215,bit_esit(ondalik215(b,sinir[i]),eski_ondalik215(a,sinir[i])));
        }
        snprintf(s,sizeof s,"%d",(int32_t)sec());
        MET(oku215,s);
        snprintf(s,sizeof s,"%lld",(long long)t);
        MET(oku215,s);
        snprintf(s,sizeof s,"%d.%06u",(int32_t)sec()%100000000,sec()%1000000);
        MET(oku215,s);
        BAK(ondalik215,bit_esit(ondalik215(b,s),eski_ondalik215(a,s)));
        for(int j=0;j<n;j++)s[j]="0123456789eE+-. "[sec()%16];
        s[n]=0;
        MET(oku215,s);
        q[0]='"';
        for(int j=0;j<n;j++)q[1+j]=i%2?'a'+sec()%26:1+sec()%255;
        q[n+1]='"';q[n+2]=0;
        MET(oku215,q);
#endif
#ifdef REGEX
        S desenler[]={"a[2-7]","X[0-9]{2}","x[A-Z]a","a[bc]","[abc]b","x+","(",
                      "(a[2-7])","a[2-7]{3}","^a","ç","z","","Z[0-9]{2}","a[ab]{62}"};
        char s[1025];
        n=sec()%513;
        S p=desenler[sec()%(sizeof desenler/sizeof *desenler)];
        for(int j=0;j<n;j++)s[j]=i%3==0?1+sec()%255:i%3==1?'b':"abXx12z"[sec()%7];
        if(n>=64&&i%4==1){
            int yer=sec()%(n-2);
            p="Z[0-9]{2}";
            memcpy(s+yer,"Z71",3);
        }
        s[n]=0;
        AYNI(ara215,p,s);
#endif
#ifdef DOSYA
        static char buf[65538];
        n=i<2?i:i<5?65531+i:sec()%513;
        for(int j=0;j<n;j++){
            unsigned r=sec();
            buf[j]=r%9==0?10:r%11==0?13:1+(r%255);
        }
        if(n&&i%5==0)buf[sec()%n]=0;
        if(i==7){n=65;memset(buf,'a',n);buf[11]=0;}
        if(i==8){n=65;memset(buf,'a',n);buf[9]=10;}
        if(fseek(dosya,0,SEEK_SET)||fwrite(buf,1,n,dosya)!=(size_t)n||
            fflush(dosya)||ftruncate(fileno(dosya),n))abort();
        BAK(satir215,parcalar(satir215(b,"satirlar"),eski_satir215(a,"satirlar")));
#endif
        kdl_bolge_serbest(a);kdl_bolge_serbest(b);
    }
#ifdef DOSYA
    if(fclose(dosya))abort();
#endif
    printf("EŞLİK OK %s %d\n",argv[0],adet);
    return 0;
}
