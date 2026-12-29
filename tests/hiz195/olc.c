// 185'in dizi ve metinleri, 187'nin dizgi, sınıf ve geniş üs girdileri.
// NEON karşılıkları yalnız ölçümde üretilen dar dili işler.
#include "kdl_bolge.h"
#include <arm_neon.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct { int32_t *v; int n, kapasite, en; KdlBolge *b; } Dizi;
extern const char *cevir187(KdlBolge *, const char *);
extern const char *esle187(KdlBolge *, const char *, const char *);
extern int say187bayt(KdlBolge *, const char *, const char *);
extern int say(KdlBolge *, const char *, const char *);
extern Dizi *kod_noktalari(KdlBolge *, const char *);
extern Dizi *suz_buyuk(KdlBolge *, Dizi *, int);
extern const char *json_kesirli(KdlBolge *, double);
extern const char *kesirli64_kisa(KdlBolge *, double);
extern const char *kdl_kesirli_metin_r(KdlBolge *, double);
extern Dizi *kdl_dizi_olustur(KdlBolge *, int);
extern void kdl_dizi_kapasite_ayarla(KdlBolge *, Dizi *, int);
extern Dizi *kdl_metin_baytlari_r(KdlBolge *, const char *);
extern int bayt_say(KdlBolge *, Dizi *, signed char);
extern void bas185(void *), bit185(void *);
enum { N = 8192, U = 65536, D = 1048576 };
static int32_t a[D], bekle[D];
static char s[U+4], metin[U+4], ondalik[256][48];
static double x[256];
static Dizi girdi = {a, D, D, 4, NULL};

static const char *dizgi(KdlBolge *b, const char *p) {
    size_t n = strlen(p);
    if (n < 2 || p[0] != '"' || p[n-1] != '"' || (n-2)%16) abort();
    char *t = kdl_bolge_ayir(b, n+2);
    t[0] = '+'; t[1] = '"';
    for (size_t i=1; i<n-1; i+=16) {
        int8x16_t v = vld1q_s8((const int8_t *)p+i);
        if (vmaxvq_u8(vorrq_u8(vcltq_s8(v,vdupq_n_s8(32)),
            vorrq_u8(vceqq_s8(v,vdupq_n_s8(34)), vceqq_s8(v,vdupq_n_s8(92)))))) abort();
        vst1q_s8((int8_t *)t+i+1, v);
    }
    t[n] = '"'; t[n+1] = 0;
    return t;
}

static int adet(const char *p, size_t n, char h) {
    size_t i=0;
    int k=0;
    for (; i+64<=n; i+=64) {
        uint8x16_t toplam = vdupq_n_u8(0);
        for (int j=0; j<64; j+=16)
            toplam = vsubq_u8(toplam, vceqq_u8(vld1q_u8((const uint8_t *)p+i+j), vdupq_n_u8(h)));
        k += vaddvq_u8(toplam);
    }
    for (; i<n; i++) k += p[i]==h;
    return k;
}

static const char *sinif(KdlBolge *b, const char *p, const char *desen) {
    if (strcmp(desen+1, "[0-9]{2}")) abort();
    size_t n=strlen(p), i=0;
    while (i+3<=n) {
        if (i+16<=n && !vmaxvq_u8(vceqq_u8(vld1q_u8((const uint8_t *)p+i),
                                               vdupq_n_u8(*desen)))) { i+=16; continue; }
        if (p[i]==*desen && (unsigned)(p[i+1]-'0')<10 && (unsigned)(p[i+2]-'0')<10) {
            char *r=kdl_bolge_ayir(b,32);
            snprintf(r,32,"%zu,3",i);
            return r;
        }
        i++;
    }
    return "-";
}

static void dizi(KdlBolge *b, int kem, int suz, int m, int denetle) {
    Dizi *c=NULL;
    int l=0;
    if (!kem) {
        c=kdl_dizi_olustur(b,4);
        l=suz ? D : (int)strlen(s);
        kdl_dizi_kapasite_ayarla(b,c,l);
    }
    int32_t *v;
    int n=0;
    if (kem) {
        Dizi *r = suz ? suz_buyuk(b,&girdi,2) : kod_noktalari(b,s);
        v=r->v; n=r->n;
    } else if (suz) {
        v=c->v;
        for (int i=0; i<D; i+=4) {
            int32x4_t q=vld1q_s32(a+i);
            uint32x4_t f=vcgtq_s32(q,vdupq_n_s32(2));
            if (vminvq_u32(f)) { vst1q_s32(v+n,q); n+=4; }
            else if (vmaxvq_u32(f)) {
                for (int j=0; j<4; ++j) if (f[j]) v[n++]=q[j];
            }
        }
    } else {
        v=c->v;
        for (; n+16<=l; n+=16) {
            uint8x16_t q=vld1q_u8((const uint8_t *)s+n);
            if (vmaxvq_u8(q)>=128) abort();
            uint16x8_t lo=vmovl_u8(vget_low_u8(q)), hi=vmovl_high_u8(q);
            vst1q_u32((uint32_t *)v+n,vmovl_u16(vget_low_u16(lo)));
            vst1q_u32((uint32_t *)v+n+4,vmovl_high_u16(lo));
            vst1q_u32((uint32_t *)v+n+8,vmovl_u16(vget_low_u16(hi)));
            vst1q_u32((uint32_t *)v+n+12,vmovl_high_u16(hi));
        }
        for (; n<l; ++n) v[n]=s[n];
    }
    if (c) c->n=n;
    if (n!=m || (denetle && memcmp(v,bekle,4*m))) abort();
    // Her sonucun tamamı gözlenebilir. Tam karşılaştırma ölçüm öncesinde.
    __asm__ volatile ("" : : "r"(v) : "memory");
}

int main(int argc, char **argv) {
    if (argc!=4) return 2;
    int is=atoi(argv[1]), kem=atoi(argv[2]), tur=atoi(argv[3]), m=0;
    memset(s,'a',N);
    strcpy(s+N,"Z31");
    if (is==0) {
        s[0]=s[N+1]='"'; s[N]='a'; s[N+2]=0;
        metin[0]='+'; strcpy(metin+1,s);
    } else if (is==3) {
        memset(s,'a',U); s[U]=',';
        for (; m<=U; ++m) bekle[m]=s[m];
    } else if (is==4) {
        for (int i=0;i<D;++i) {
            a[i]=i%37-12;
            if (a[i]>2) bekle[m++]=a[i];
        }
    } else if (is==5 || is==7) {
        for (int i=0;i<256;i++) {
            x[i]=ldexp(1.2345678901234567,8*i-1022);
            KdlBolge *b=kdl_bolge_olustur();
            strcpy(ondalik[i],is==5 ? kdl_kesirli_metin_r(b,x[i]) : kesirli64_kisa(b,x[i]));
            if (strtod(ondalik[i],NULL)!=x[i]) abort();
            kdl_bolge_serbest(b);
        }
    }
    KdlBolge *kur=kdl_bolge_olustur();
    Dizi *hazir=kdl_metin_baytlari_r(kur,s);
    for (int i=-1; i<tur; ++i) {
        if (!i) bas185(NULL);
        KdlBolge *b=kdl_bolge_olustur();
        if (is==0) {
            s[1]=metin[2]='a'+(i+1)%23;
            if (strcmp(kem ? cevir187(b,s) : dizgi(b,s),metin)) abort();
        } else if (is==1 || is==6) {
            s[(i+1)%N]='b'+(i+1)%7;
            if ((kem ? (is==1 ? say187bayt(b,s,"Z") : say(b,s,"Z")) : adet(s,strlen(s),'Z'))!=1) abort();
        } else if (is==8) {
            if (kdl_metin_baytlari_r(b,s)->n!=N+3) abort();
        } else if (is==9) {
            if ((kem ? bayt_say(b,hazir,'Z') : adet((const char *)hazir->v,hazir->n,'Z')) != 1) abort();
        } else if (is==2) {
            s[(i+1)%N]='b'+(i+1)%7;
            const char *p="Z[0-9]{2}";
            if (strcmp(kem ? esle187(b,s,p) : sinif(b,s,p),"8192,3")) abort();
        } else if (is==3 || is==4) dizi(b,kem,is==4,m,i<0);
        else {
            int j=i&255;
            const char *r=is==7 ? kesirli64_kisa(b,x[j]) :
                kem ? json_kesirli(b,x[j]) : kdl_kesirli_metin_r(b,x[j]);
            if (strcmp(r,ondalik[j])) abort();
        }
        kdl_bolge_serbest(b);
    }
    bit185(NULL);
    kdl_bolge_serbest(kur);
}
