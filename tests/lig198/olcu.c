// Tüm girdiler yerel. Süreye çıktı karşılaştırması ve girdi kurulumu girmez.
#include "kdl_bolge.h"
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <math.h>
#include <limits.h>
typedef struct { int *v; int n, kap, en; KdlBolge *b; } D;
typedef const char *S;
typedef intptr_t R;
#define PARAM KdlBolge *b,D *x,D *y,S s,S t,int n
#define ARG b,x,y,s,t,n
typedef R (*Is)(PARAM);
typedef struct { S ad, bicim, girdi; Is c, kem, eski; } Satir;
extern D *kdl_dizi_olustur(KdlBolge *,int);
extern void kdl_dizi_kapasite_ayarla(KdlBolge *,D *,int);
static D *yer(KdlBolge *b,int n,int en) {
    if(n<0) abort();
    D *d=kdl_dizi_olustur(b,en);
    kdl_dizi_kapasite_ayarla(b,d,n);
    if(!d||d->kap<n)abort();
    d->n=n;
    return d;
}
static D *dizi(KdlBolge *b,int n) {return yer(b,n,4);}
static int sig(__int128 k) {if(k<INT_MIN||k>INT_MAX)abort(); return k;}
static int sirala(const void *a,const void *b) {
    int x=*(int*)a,y=*(int*)b;
    return (x>y)-(x<y);
}
static int obeb(int x,int y) {while(y){int h=x%y;x=y;y=h;}return x;}
static void ele(int *v,int n,int i) {
    while(2*i+1<n) {
        int j=i*2+1;
        if(j+1<n && v[j+1]<v[j]) j++;
        if(v[i]<=v[j])break;
        int a=v[j];v[j]=v[i];v[i]=a;i=j;
    }
}
static char *kes(KdlBolge *b,S p,size_t n) {
    char *z=kdl_bolge_ayir(b,n+1);
    memcpy(z,p,n);z[n]=0;
    return z;
}
static S bir(KdlBolge *b,S s,S t,S u) {
    size_t a=strlen(s),c=strlen(t),d=strlen(u);
    char *z=kdl_bolge_ayir(b,a+c+d+1);
    memcpy(z,s,a);memcpy(z+a,t,c);memcpy(z+a+c,u,d+1);
    return z;
}
static int karakter(S s) {
    int k=0, m=strlen(s);
    for(int i=0;i<m;i++) k+=(s[i]&192)!=128;
    return k;
}
extern S kdl_metin_kucuk_r(KdlBolge *,S),kdl_metin_buyuk_r(KdlBolge *,S);
extern S kdl_metin_yer_degistir_r(KdlBolge *,S,S,S);
extern S kdl_metin_kirp_r(KdlBolge *,S);
extern _Bool kdl_metin_baslar(S,S),kdl_metin_biter(S,S);
#define YOK INT64_MIN
#define DON(a) return (R)(a)
#ifdef DOSYA
#include "girdi.h"
#endif
#ifdef AG
#include "ag.h"
#endif
#include "isler.h"

static int esit(S tur,R a,R b) {
    if (strchr("ibo",*tur)) return a==b;
    if (*tur=='s') return !strcmp((S)a,(S)b);
    D *x=(D*)a,*y=(D*)b;
    if(x->n!=y->n || x->en!=y->en) return 0;
    if(*tur=='l') {
        for(int i=0;i<x->n;i++) if(strcmp(((S*)x->v)[i],((S*)y->v)[i])) return 0;
        return 1;
    }
    return !x->n || !memcmp(x->v,y->v,(size_t)x->n*x->en);
}
static uint64_t saat(void) {
    struct timespec t;
    if(clock_gettime(CLOCK_THREAD_CPUTIME_ID,&t)) abort();
    return t.tv_sec*1000000000ULL+t.tv_nsec;
}
static uint64_t komut;
void say195(int n) {komut+=n;}
static double olc(Satir a, Is f, int boy,int tur,R *r,KdlBolge *b) {
    S tip=a.girdi;
    int n=boy/4;
    if(!strcmp(tip,"kare")){int k=sqrt(n);n=k*k;}
    int *v=kdl_bolge_ayir(b,boy+8),*w=kdl_bolge_ayir(b,boy+8);
    char *s=kdl_bolge_ayir(b,boy+8),*t=kdl_bolge_ayir(b,boy+8);
    for(int i=0;i<n;i++) {
        v[i]=1+(i*37%11); w[i]=1+(i*29%7);
        // 45 sütunda döngüsel girdi komşu satır ve sütunu eşit gösterir.
        if(!strcmp(a.ad,"matris.kare_transpoze"))v[i]=i;
        if(!strcmp(tip,"artan")) v[i]=w[i]=i;
        if(!strcmp(tip,"azalan")) v[i]=n-i;
        if(!strcmp(tip,"bir")) v[i]=1;
        if(!strcmp(tip,"esit")) w[i]=v[i];
        if(!strcmp(tip,"sontekrar")) v[i]=i==n-1?0:i;
        if(!strcmp(tip,"son")) v[i]=i==n-1?99:i+100;
    }
    D dx={v,n,n+2,4,b},dy={w,n,n+2,4,b};
    if(!strcmp(tip,"kume"))dy.n=7;
    if(!strcmp(tip,"tablo")){
        int k=(n-1)/3;
        v[0]=k;
        for(int i=0;i<k;i++){v[i+1]=i;v[1+2*k+i]=2;}
        dx.n=1+3*k;
    }
    for(int i=0;i<boy;i++)s[i]='a'+(i*7%19);
    if(!strcmp(tip,"rakam"))memset(s,'8',boy);
    if(!strcmp(tip,"bosluk"))memset(s,' ',boy);
    if(!strcmp(tip,"ara"))memcpy(s+boy-3,"Z31",3);
    if(!strcmp(tip,"son_aday"))s[0]='Z';
    if(!strcmp(tip,"cift202"))memcpy(s+boy-33,"Z31",3);
    if(!strcmp(tip,"json"))s[0]=s[boy-1]='"';
    if(!strcmp(tip,"ayrac"))for(int i=31;i<boy;i+=64)s[i]=',';
    s[boy]=0;memcpy(t,s,boy+1);
    if(!strcmp(tip,"liste")){
        S *liste=kdl_bolge_ayir(b,2*sizeof(S)); liste[0]=s; liste[1]=t;
        dx=(D){(int*)liste,2,2,8,b};
    }
    if(!strcmp(tip,"bayt"))dx=(D){(int*)s,boy,boy,1,b};
    if(!strcmp(tip,"grup")) {v[0]=0;v[1]=boy;dx.n=2;}
    if(!strcmp(tip,"kare"))n=sqrt(n);
    D *x=&dx,*y=&dy;
#ifdef UYUM
    n=boy;
    hazirla(x,y,s,n,tip);
#endif
#ifdef DOSYA
    if(!strcmp(tip,"dizin"))dosyalar(boy,1);
    int cikti=!strcmp(tip,"yaz")||!strcmp(tip,"satir");
    int satir202=!strcmp(tip,"satir202");
    if(satir202)for(int i=31;i<boy;i+=64){s[i-1]=13;s[i]=10;}
    if(cikti||!strcmp(tip,"oku")||satir202){
        yaz("kaynak",s,boy,0,0);
        t="hedef";
        dx=(D){(int*)s,boy,boy,1,b};
    }
#endif
#ifdef AG
    basla(s,boy,!strcmp(tip,"al"));
#endif
    R z=0;
    komut=0;
#ifdef SAY206
    memset(bolum,0,sizeof bolum);
#endif
    uint64_t bas=saat();
    for(int i=0;i<tur;i++)z=f(ARG);
    uint64_t bit=saat();
    // Dönüşe ek olarak yerinde yazılan alanların tamamını doğrula.
    if(!strcmp(a.ad,"eslem.eslem_koy")){
        if(x->n!=n||y->n!=n)abort();
        for(int i=0;i<n;i++)
            if(v[i]!=(i==n-1?99:i+100)||w[i]!=(i==n-1?77:1+i*29%7))abort();
    }
    if(!strcmp(tip,"tablo")){
        int k=(n-1)/3;
        if(dx.n!=1+3*k||v[0]!=k)abort();
        for(int i=0;i<k;i++){
            int ekle=i==0&&!strcmp(a.ad,"tablo.tablo_koy");
            if(v[1+i]!=i||v[1+k+i]!=(ekle?7:1+(1+k+i)*37%11)||v[1+2*k+i]!=(ekle?1:2))abort();
        }
    }
#ifdef DOSYA
    if(!strcmp(tip,"dizin"))dosyalar(boy,0);
    if(cikti){
        int sat=!strcmp(tip,"satir");
        S p=oku(b,t,boy+sat,0);
        if(memcmp(p,s,boy)||(sat&&p[boy]!=10)||unlink(t))abort();
    }
#endif
#ifdef AG
    bitir(z);
#endif
    // Yerinde değişen dizinin başlığı yerel dx veya dy olabilir.
    // Çağrıdan sonra üç kolu kıyaslayana kadar kendi bölgesinde yaşat.
    if(!strchr("ibos",*a.bicim) && (z==(R)x||z==(R)y)){
        D *kalici=kdl_bolge_ayir(b,sizeof(D));
        *kalici=*(D*)z;
        z=(R)kalici;
    }
    *r=z;
    return (double)(bit-bas)/tur;
}
static int karsilastir(const void *a,const void *b){
    double x=*(double*)a,y=*(double*)b;return (x>y)-(x<y);
}
static void kos(Satir a,int boy,int prova){
    Is f[]={a.c,a.kem,a.eski};
    int adet=a.eski?3:2;
    double ns[3][5]={0};
    int tur[3]={1,1,1};
    int tekrar=prova?1:5;
    uint64_t sayi=0;
    for(int j=0;j<tekrar;j++){
        R r[3];
        KdlBolge *b[3];
        for(int k=0;k<adet;k++){
            int h=(k+j)%adet;
            b[h]=kdl_bolge_olustur();
            ns[h][j]=olc(a,f[h],boy,tur[h],&r[h],b[h]);
            if(h==1)sayi=komut;
#ifdef SAY206
            if(h)bildir206(a.ad,h);
#endif
        }
        for(int k=1;k<adet;k++) if(!esit(a.bicim,r[0],r[k])){
            fprintf(stderr,"FARK %s %d kol=%d %ld %ld\n",a.ad,boy,k,r[0],r[k]);
            if(*a.bicim=='d')for(int l=0;l<adet;l++)
                fprintf(stderr,"boy=%d en=%d\n",((D*)r[l])->n,((D*)r[l])->en);
            exit(3);
        }
        for(int k=0;k<adet;k++){
            kdl_bolge_serbest(b[k]);
            if(!j && !prova){
#if defined(UYUM) || defined(DOSYA) || defined(AG)
                continue;
#endif
#ifdef LIG206
                // İlk çağrının sayfa maliyeti kolların tur sayısını değiştirmesin.
                // Aynı girdiyle yalnız salt okunur çağrıları yinele.
                if(strcmp(a.girdi,"yerinde"))tur[k]=boy>=262144?1:262144/boy;
#else
                if(ns[k][0]>500000000)tekrar=1;
                if(!strstr(a.girdi,"yerinde") && !strstr(a.girdi,"son") && !strstr(a.girdi,"artan")
                   && !strstr(a.girdi,"tablo") && !strstr(a.girdi,"karistir"))
                    tur[k]=fmax(1,fmin(16000000/boy,100000/fmax(ns[k][0],1)));
#endif
            }
        }
    }
    if(prova==2)return; // Ek eşlik girdisi ölçüm tablosuna girmez.
    printf("%s\t%d",a.ad,boy);
    for(int i=0;i<adet;i++){
        qsort(ns[i],tekrar,sizeof(double),karsilastir);
        printf("\t%.2f",ns[i][tekrar/2]);
    }
    printf("\t%llu\n",(unsigned long long)sayi);fflush(stdout);
}
int main(int argc,char **argv){
    for(unsigned i=0;i<sizeof(isler)/sizeof(*isler);i++){
#ifdef SAY206
        if(argc!=2 || (strcmp(argv[1],"64") && strcmp(argv[1],"8192")))return 2;
        kos(isler[i],atoi(argv[1]),1);
        continue;
#endif
        // Yokluk girdisinde 64 baytlık tarama bütün diziyi atlayabilir.
        // Ayrıca ilk baytta tek adayla son 16'lık taramayı da denetle.
        if(argc>1 && !strcmp(isler[i].ad,"metin.son_indeks")){
            Satir ek=isler[i];
            ek.girdi="son_aday";
            kos(ek,8192,2);
        }
        if(argc>1)kos(isler[i],strstr(isler[i].ad,"rastgele_aygit_")?4096:8192,1);
        else if(strstr(isler[i].ad,"rastgele_aygit_")){kos(isler[i],64,0);kos(isler[i],4096,0);}
        else {kos(isler[i],64,0);kos(isler[i],8192,0);kos(isler[i],1048576,0);}
    }
}
