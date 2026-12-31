// Dizi başlığının düzeni runtime/kdl_dizi.inc ile aynı.
// Sarma hesabı işaretsiz yapılır. KEMGU çıktısı karşılaştırmadan önce
// beklenen dizilere yazılmaz.
#include "kdl_bolge.h"
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct { uint32_t *v; int n, kap, en; KdlBolge *b; } D;
typedef struct { uint32_t (*is)(KdlBolge *, uint32_t); void *ortam; } Is;
extern D *kdl_dizi_olustur(KdlBolge *, int);
extern void kdl_dizi_kapasite_ayarla(KdlBolge *, D *, int);
extern void kdl_dizi_ekle_tam(KdlBolge *, D *, int32_t);
extern uint32_t sol201(KdlBolge *, D *), sag201(KdlBolge *, D *);
extern int suz201(KdlBolge *, D *, D *), harita201(KdlBolge *, D *, D *);
extern uint32_t buyut201(KdlBolge *, D *, D *), gez201(KdlBolge *, D *, Is);
extern _Bool dur201(KdlBolge *, D *, D *);
extern int sifir201(KdlBolge *, D *), panik201(KdlBolge *, D *);

static unsigned durum=201;
static unsigned sec(void) {
    durum^=durum<<13;
    durum^=durum>>17;
    durum^=durum<<5;
    return durum;
}
static D *dizi(KdlBolge *b, int n) {
    D *a=kdl_dizi_olustur(b,4);
    kdl_dizi_kapasite_ayarla(b,a,n);
    return a;
}
static D *girdi;
static uint32_t yedek[128];
static int sira;
static uint32_t degistir(KdlBolge *b, uint32_t x) {
    (void)b;
    if (!sira++) {
        // Dilin kısaltma yerleşiği yok. ABI'den ikinci okumadan önce
        // başlığı kısalt veya veri adresini başka diziye bağla.
        if (girdi->n==4) girdi->n=1;
        else girdi->v=yedek;
    }
    return x;
}
static int hata(const char *ad,int i) {
    fprintf(stderr,"FARK %s %d\n",ad,i);
    return 3;
}
int main(int argc, char **argv) {
    setbuf(stdout,NULL);
    if (argc!=2) return 2;
    int adet=atoi(argv[1]);
    if (adet<0) {
        KdlBolge *b=kdl_bolge_olustur();
        girdi=dizi(b,4);
        int v[]={8,2,0,9};
        for(int i=0;i<4;i++) kdl_dizi_ekle_tam(b,girdi,v[i]);
        if(adet==-1) return sifir201(b,girdi);
        if(adet==-2) return panik201(b,girdi);
        return gez201(b,girdi,(Is){degistir,NULL});
    }
    // 1 ve 2 baytlık çalışma zamanı gözeleri genişlik kapısını düşürür.
    // Dar çıkışta 255 + 1 yalnız bir bayta yazılırken sıfıra sarar.
    for(int en=1;en<=2;en++) {
        KdlBolge *b=kdl_bolge_olustur();
        D *d=kdl_dizi_olustur(b,en), *c=kdl_dizi_olustur(b,en);
        kdl_dizi_ekle_tam(b,d,255);
        kdl_dizi_ekle_tam(b,d,3);
        kdl_dizi_kapasite_ayarla(b,c,2);
        if(sol201(b,d)!=255*31+3 || harita201(b,d,c)!=2 || c->n!=2)
            return hata("dar",en);
        if(en==1) {
            uint8_t *v=(uint8_t *)c->v;
            if(v[0]!=0 || v[1]!=4) return hata("bayt",en);
        } else {
            uint16_t *v=(uint16_t *)c->v;
            if(v[0]!=256 || v[1]!=4) return hata("dar",en);
        }
        kdl_bolge_serbest(b);
    }
    for (int t=0;t<adet;t++) {
        KdlBolge *b=kdl_bolge_olustur();
        int n=sec()%98, ilk=sec()%5, j=0, dur=n;
        uint32_t a[128], filtre[128], sol=0, sag=0, toplam=0;
        D *d=dizi(b,n), *iz=dizi(b,0);
        D *c=dizi(b,ilk);
        for(int i=0;i<ilk;i++) kdl_dizi_ekle_tam(b,c,i);
        for(int i=0;i<n;i++) {
            uint32_t x=(t%5==0)?sec()%12:sec();
            if(i==0 && t%7==0) x=INT32_MAX;
            a[i]=x;
            kdl_dizi_ekle_tam(b,d,(int32_t)x);
            if ((int32_t)x>5) {
                if (!j) dur=i+1;
                filtre[j++]=x;
            }
            sol=31*sol+x;
        }
        for(int i=n;i>0;i--) sag=31*sag+a[i-1];
        if(sol201(b,d)!=sol || sag201(b,d)!=sag) return hata("katla",t);
        if(dur201(b,d,iz)!=(j>0) || iz->n!=dur || (dur && memcmp(iz->v,a,4*dur))) return hata("dur",t);
        int kap=ilk;
        while(kap<j+ilk) kap=kap?kap*2:4;
        if(suz201(b,d,c)!=j+ilk || c->n!=j+ilk || c->kap!=kap ||
           (j && memcmp(c->v+ilk,filtre,4*j))) return hata("suz",t);
        for(int i=0;i<ilk;i++) if(c->v[i]!=(unsigned)i) return hata("onek",t);
        D *h=dizi(b,t%2?n:0);
        if(harita201(b,d,h)!=n || h->n!=n) return hata("boy",t);
        for(int i=0;i<n;i++) if(h->v[i]!=a[i]+1) return hata("harita",t);
        if(suz201(b,h,h)<n) return hata("ortak",t);
        int k=n;
        for(int i=0;i<n;i++) if((int32_t)(a[i]+1)>5) {
            if(k>=h->n || h->v[k++]!=a[i]+1) return hata("ortak",t);
        }
        if(h->n!=k) return hata("ortak",t);
        iz=dizi(b,0);
        uint32_t r=buyut201(b,d,iz);
        if(iz->n!=n || d->n!=2*n) return hata("sayi",t);
        for(int i=0;i<n;i++) {
            toplam+=a[0]+i;
            if(iz->v[i]!=a[0]+i || d->v[i]!=a[0]+i) return hata("sira",t);
        }
        if(r!=toplam) return hata("toplam",t);
        girdi=d; sira=0;
        if(n && n!=4) {
            uint32_t bek=a[0];
            d->n=n;
            for(int i=1;i<n;i++) bek+=(yedek[i]=sec());
            if(gez201(b,d,(Is){degistir,NULL})!=bek || sira!=n) return hata("adres",t);
        }
        kdl_bolge_serbest(b);
    }
    printf("%d eşlik geçti\n",adet);
    return 0;
}
