// Her iki yol aynı bölge ayırıcısını kullanır. Derleyici ve C kaynağı değişmez.
#define _GNU_SOURCE
#include "kdl_runtime.c"
#include <assert.h>
#include <math.h>
#include <time.h>

extern const char *deney_kdl_kesirli_metin(double);
extern const char *deney_kdl_kesirli_metin_r(KdlBolge *, double);
extern const char *deney_kdl_ondalik_bicimle(const char *);
extern double deney_kdl_metin_kesirli(const char *);
extern _Bool deney_kdl_metin_kesirli_gecerli(const char *);
extern void deney_kdl_yazdir_kesirli(double);

static char seri[40];
static int boy;
void kem_uart_bayt(int c) {
    assert(boy < 39);
    seri[boy++] = c;
    seri[boy] = 0;
}

typedef union { uint64_t u; double d; } Bit;
typedef union { uint32_t u; float f; } Dar;
static uint64_t durum = 132;
static uint64_t sayi(void) {
    durum ^= durum << 13;
    durum ^= durum >> 7;
    durum ^= durum << 17;
    return durum;
}

static void temizle(void) {
#ifdef KDL_SAYAC_IP
    kdl_bolge_serbest(kdl_global_bolge_al());
    kdl_sayac_ip->genel = NULL;
#else
    kdl_bolge_serbest(kdl_global_bolge);
    kdl_global_bolge = NULL;
#endif
}

static void dene(double d) {
    Bit x = {.d=d};
    const char *c = kdl_kesirli_metin(d);
    const char *k = deney_kdl_kesirli_metin(d);
    if (strcmp(c, k)) {
        fprintf(stderr, "FARK yaz %016llx %s / %s\n", (unsigned long long)x.u, c, k);
        exit(3);
    }
    if (isfinite(d) && ((Bit){.d=deney_kdl_metin_kesirli(k)}).u != x.u) {
        fprintf(stderr, "FARK geri %s %a / %a\n", k, d, deney_kdl_metin_kesirli(k));
        exit(3);
    }
    char beklenen[40];
    snprintf(beklenen, sizeof beklenen, "%g\n", d);
    boy = 0;
    deney_kdl_yazdir_kesirli(d);
    if (strcmp(beklenen, seri)) {
        fprintf(stderr, "FARK seri %a %s / %s\n", d, beklenen, seri);
        exit(3);
    }
}

static void oku(const char *s) {
    Bit c = {.d=kdl_metin_kesirli(s)}, k = {.d=deney_kdl_metin_kesirli(s)};
    int g = kdl_metin_kesirli_gecerli(s), h = deney_kdl_metin_kesirli_gecerli(s);
    const char *a = kdl_ondalik_bicimle(s), *b = deney_kdl_ondalik_bicimle(s);
    if (c.u != k.u || g != h || strcmp(a,b)) {
        fprintf(stderr, "FARK oku [%s] %a/%a %d/%d %s/%s\n", s ? s : "(NULL)", c.d, k.d, g, h, a,b);
        exit(3);
    }
}

static void sinirlar(void) {
    const char *ornek[] = {NULL,"","0","-0","-00.0","1.","1e","1e+","e","1e-9999",
        "-1e9999","1e999","  +.01","0xa.1p-4","0_x_1.fp+999","1_2.5e_4","-nan","-inf",
        "+Infinity","-x","0.0001","9007199254740993","9007199254740995","123456.5",
        "1.7976931348623157e308","1.7976931348623159e308","2.4703282292062327e-324",
        "1.00000000000000011102230246251565404236316680908203125"};
    for (size_t i=0; i<sizeof ornek/sizeof *ornek; i++) oku(ornek[i]);
    char uzun[2000];
    snprintf(uzun,sizeof uzun,"%s%01000d1",ornek[sizeof ornek/sizeof *ornek-1],0);
    oku(uzun);
    // Python her ikili üs için tam orta noktayı ve iki komşusunu üretir.
    int yarim = 0;
    while (fgets(uzun,sizeof uzun,stdin)) {
        uzun[strcspn(uzun,"\n")] = 0;
        oku(uzun);
        ++yarim;
    }
    assert(yarim == (2046*2+2)*2*3);
    for (int i=-1075; i<=970; ++i) {
        if (i < -1022) {
            snprintf(uzun,sizeof uzun,"0x1p%d",i);
            oku(uzun);
        }
        double v = ldexp(1., i+53);
        snprintf(uzun,sizeof uzun,"%.1075f",v);
        oku(uzun);
    }
    for (unsigned i=0; i<2048; i++) {
        uint64_t u = (uint64_t)i<<52;
        for (int j=-1; j<=1; ++j) {
            dene(((Bit){.u=u+j}).d);
            dene(((Bit){.u=(u+j)|(UINT64_C(1)<<63)}).d);
            if (i<256) {
                float f = ((Dar){.u=(i<<23)+j}).f;
                dene(f);
                dene(-f);
            }
        }
    }
    KdlBolge *r = kdl_bolge_olustur();
    assert(!strcmp(deney_kdl_kesirli_metin_r(r, 1.25), "1.25"));
    assert(!strcmp(deney_kdl_kesirli_metin_r(NULL, -0.), "-0"));
    kdl_bolge_serbest(r);
    temizle();
}

static void metinler(int n) {
    char s[1300];
    for (int i=0; i<n; i++) {
        int j = 0;
        if (sayi()&1) s[j++]='-';
        int h = i%100 ? 1+sayi()%38 : 900;
        int nokta = sayi()%(h+1);
        for (int k=0; k<h; ++k) {
            if (k==nokta) s[j++]='.';
            s[j++]='0'+sayi()%10;
        }
        j += snprintf(s+j,sizeof s-j,"e%+d",(int)(sayi()%740)-370);
        if (i%3==0) s[sayi()%j] = "_+ xyz.E"[sayi()%8];
        oku(s);
        if (i%1024==0) temizle();
    }
    temizle();
}

static void hiz(int n) {
    volatile int toplam = 0;
    for (int k=0; k<2; k++) {
        durum=132;
        clock_t bas = clock();
        for (int i=0; i<n; i++) {
            double d = ((Bit){.u=sayi()}).d;
            toplam += (k ? deney_kdl_kesirli_metin(d) : kdl_kesirli_metin(d))[0];
            if (i%1024==0) temizle();
        }
        temizle();
        printf("%s yazma %.1f ns\n",k?"KEM":"C",1e9*(clock()-bas)/CLOCKS_PER_SEC/n);
    }
    const char *metin[] = {"5e-324", "0.001", "-1.25", "1.7976931348623157e308",
                           "0", "123", "4.5e+23", "-1234567890123456.7"};
    for (int k=0; k<2; k++) {
        clock_t bas = clock();
        for (int i=0; i<n; ++i) {
            const char *s = metin[i%8];
            Bit x = {.d=k ? deney_kdl_metin_kesirli(s) : kdl_metin_kesirli(s)};
            toplam += (int)(x.u&255);
        }
        printf("%s okuma %.1f ns\n",k?"KEM":"C",1e9*(clock()-bas)/CLOCKS_PER_SEC/n);
    }
    assert(toplam>0);
}

int main(int argc, char **argv) {
    assert(argc==2);
    int n=atoi(argv[1]);
    sinirlar();
    metinler(n/4);
    for (int i=0; i<n; i++) {
        dene(((Bit){.u=sayi()}).d);
        dene(((Dar){.u=sayi()}).f);
        if (i%1024==0) temizle();
    }
    temizle();
    hiz(100000);
    printf("KESIR132 OK binary64=%d binary32=%d metin=%d üs=2048+256\n",n,n,n/4);
}
