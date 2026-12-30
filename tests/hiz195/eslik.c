// Aynı girdinin iki ayrı bölgedeki sonuçlarını yerinde karşılaştır.
// Dizi düzeni runtime/kdl_dizi.inc ile aynıdır. Yalnız boyut kadar oku.
#include "kdl_bolge.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct { int32_t *v; int n, kapasite, en; KdlBolge *b; } Dizi;
#define ISLEV(t,ad,...) extern t ad(KdlBolge *,__VA_ARGS__); extern t eski_##ad(KdlBolge *,__VA_ARGS__)
ISLEV(const char *, cevir187, const char *);
ISLEV(const char *, esle187, const char *, const char *);
ISLEV(const char *, tum187, const char *, const char *);
ISLEV(const char *, kesirli64_kisa, double);
ISLEV(const char *, json_kesirli, double);
ISLEV(int, say, const char *, const char *);
ISLEV(int, say187bayt, const char *, const char *);
ISLEV(Dizi *, kod_noktalari, const char *);
ISLEV(Dizi *, suz_buyuk, Dizi *, int);

static unsigned durum=195;
static unsigned sec(void) {
    durum ^= durum<<13;
    durum ^= durum>>17;
    durum ^= durum<<5;
    return durum;
}

static int ayni(Dizi *x, Dizi *y) {
    return x->n==y->n && (!x->n || !memcmp(x->v,y->v,x->n*4));
}

static void hata(int i, const char *ad) {
    fprintf(stderr,"%d. girdi farklı (%s)\n",i,ad);
    exit(3);
}
#define METIN(ad,...) if (strcmp(ad(b,__VA_ARGS__), eski_##ad(a,__VA_ARGS__))) hata(i,#ad)

static void eslik(void) {
    const char *ek[]={"\"", "\\", "\\n", "\\\"", "\\uD834\\uDD1E", "\\u0000", "\001",
                      "ş", "€", "🌊", "\xc0\x80", "\xed\xa0\x80", "\xf4\x90\x80\x80", "\xe2\x82"};
    const char *desen[]={"Z[0-9]{2}", "a[ab]Z", "Z[0-9]", "a{62}[0-9]", "[a-z]Z",
                         "a[0-9]{2}a", "Z[a-z]{62}", "(Z|a)b", "[", "z[0-9]{2}"};
    unsigned gecerli=0, bozuk=0;
    for (int i=0;i<502500;i++) {
        KdlBolge *a=kdl_bolge_olustur(), *b=kdl_bolge_olustur();
        char s[202];
        int n=i%201, tur=i/201;
        int32_t v[201];
        for (int j=0;j<n;j++) {
            unsigned r=sec();
            s[j]="abcZ019,{}: "[r%12];
            v[j]=(int32_t)r;
        }
        if (n>=2) {
            s[0]=s[n-1]='"';
            if (tur%4==0) {
                for (int j=0;j<n;j++) s[j]=(char)(1+sec()%255);
            } else if (tur%4==1 || tur%4==2) {
                int k=2*(tur/4)+tur%4-1;
                // Her boyda 16'nın iki yanındaki başlangıçları sırayla dolaş.
                const char *t=ek[k%14];
                int yer=16*(1+k/42%12)+k/14%3-1;
                if (yer<n-1) {
                    size_t alan=n-1-yer;
                    memcpy(s+yer,t,strlen(t)<alan ? strlen(t) : alan);
                }
            } else if (n>65 && tur%8==3) {
                memcpy(s+63,"Z31",3);
            }
        }
        s[n]=0;
        const char *r=cevir187(b,s);
        if (strcmp(r,eski_cevir187(a,s))) hata(i,"JSON");
        if (*r=='+') ++gecerli;
        else if (*r=='-') ++bozuk;
        else hata(i,"JSON etiketi");
        char p[2]={n && i%3 ? s[sec()%n] : 'Z',0};
        int k=0;
        for (int j=0;j<n;j++) k+=s[j]==*p;
        if (say(b,s,p)!=k || eski_say(a,s,p)!=k || say187bayt(b,s,p)!=k ||
            eski_say187bayt(a,s,p)!=k) hata(i,"say");
        if (!ayni(kod_noktalari(b,s),eski_kod_noktalari(a,s))) hata(i,"UTF-8");
        Dizi d={v,n,n,4,NULL};
        int esik=i%3==0 ? INT32_MIN : i%3==1 ? INT32_MAX : (int32_t)sec();
        if (!ayni(suz_buyuk(b,&d,esik),eski_suz_buyuk(a,&d,esik))) hata(i,"süzme");
        const char *rx=desen[i%10];
        METIN(esle187,s,rx);
        if (i%101==0) { METIN(tum187,s,rx); }
        uint64_t ham=(uint64_t)sec()<<32;
        ham |= sec();
        if (((ham>>52)&2047)==2047) ham^=UINT64_C(1)<<52;
        double x;
        memcpy(&x,&ham,8);
        METIN(kesirli64_kisa,x);
        METIN(json_kesirli,x);
        kdl_bolge_serbest(a);
        kdl_bolge_serbest(b);
    }
    if (!gecerli || !bozuk) abort();
    printf("502500 girdi × altı iş birebir, JSON %u geçerli %u bozuk\n",gecerli,bozuk);
}

static uint64_t komut;
void say195(int n) { komut+=n; }
#define PROVA(ad,ifade) do { komut=0; int fark=(ifade); \
    printf("%s %d %llu\n",ad,fark!=0,(unsigned long long)komut); } while (0)

static void prova(void) {
    KdlBolge *a=kdl_bolge_olustur(), *b=kdl_bolge_olustur();
    char s[8200];
    int32_t v[8192];
    for (int i=0;i<8192;i++) v[i]=i%37-12;
    Dizi d={v,8192,8192,4,NULL};
    memset(s,'a',8194);
    s[0]=s[8193]='"'; s[8194]=0;
    PROVA("json",strcmp(cevir187(b,s),eski_cevir187(a,s)));
    s[63]='\\'; s[64]='n';
    PROVA("kacis",strcmp(cevir187(b,s),eski_cevir187(a,s)));
    s[63]=1;
    PROVA("denetim",strcmp(cevir187(b,s),eski_cevir187(a,s)));
    PROVA("tam",strcmp(cevir187(b,"123456789012345678"),eski_cevir187(a,"123456789012345678"))
        | (strcmp(cevir187(b,"[123456789012345678]"),eski_cevir187(a,"[123456789012345678]")) ? 1 : 0));
    memset(s,'a',8192); strcpy(s+8191,"Z31");
    PROVA("regex",strcmp(esle187(b,s,"Z[0-9]{2}"),eski_esle187(a,s,"Z[0-9]{2}")));
    PROVA("say",say(b,s,"a")!=eski_say(a,s,"a"));
    PROVA("bayt",say187bayt(b,s,"a")!=eski_say187bayt(a,s,"a"));
    s[64]=(char)0xff;
    PROVA("utf8",!ayni(kod_noktalari(b,s),eski_kod_noktalari(a,s)));
    // İlk bozuk bayt tekil çözülür. İkincisi 16 baytlık taramaya düşer.
    s[79]=(char)0xff;
    PROVA("utf8_ic",!ayni(kod_noktalari(b,s),eski_kod_noktalari(a,s)));
    memset(s,'a',128); s[63]='Z'; s[64]='3'; s[65]='1'; s[128]=0;
    PROVA("sinir",strcmp(esle187(b,s,"Z[0-9]{2}"),eski_esle187(a,s,"Z[0-9]{2}")));
    PROVA("suz",!ayni(suz_buyuk(b,&d,2),eski_suz_buyuk(a,&d,2)));
    double x=ldexp(1.2345678901234567,-1022);
    PROVA("us",strcmp(json_kesirli(b,x),eski_json_kesirli(a,x)));
    kdl_bolge_serbest(a);
    kdl_bolge_serbest(b);
}

int main(int argc, char **argv) {
    if (argc==1) eslik();
    else if (argc==2 && !strcmp(argv[1],"prova")) prova();
    else return 2;
    return 0;
}
