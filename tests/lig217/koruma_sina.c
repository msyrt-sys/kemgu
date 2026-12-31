// Seçimin kendisini denetle. Yanlış kolun gövdesine girme.
#include "koruma.c"
#define KOL(ad) I hizli_##ad(ARG) { return 1; } I yavas_##ad(ARG) { return 0; }
KOL(seyrek)
KOL(fark)
KOL(fft)

int main(void) {
    I satir[]={0,1,2}, sutun[]={1,0}, alanlar[12]={0};
    Dizi d[]={{satir,3,3,4,0}, {sutun,2,2,4,0}, {alanlar,2,2,4,0},
              {alanlar+2,2,2,4,0}, {alanlar+4,2,2,4,0}};
    Dizi *x=d, *y=d+1, *a=d+2, *b=d+3, *z=d+4;
    void *r=0;
    I n=2;
    if (!seyrek(CAGIR) || !fark(CAGIR)) return 1;
    sutun[1]=2;
    if (seyrek(CAGIR)) return 2;
    sutun[1]=-1;
    if (seyrek(CAGIR)) return 3;
    sutun[1]=0; satir[1]=3;
    if (seyrek(CAGIR)) return 4;
    satir[1]=1; z->v=sutun;
    if (seyrek(CAGIR)) return 5;
    z->v=alanlar+4; n=INT32_MAX;
    if (fark(CAGIR)) return 6;
    n=2;
    if (fft(CAGIR)) return 7;
    double yer[16]={0};
    *x=(Dizi){yer,4,4,8,0};
    *y=(Dizi){yer+4,4,4,8,0};
    *z=(Dizi){yer+8,8,8,8,0};
    if (!fft(CAGIR)) return 8;
    n=3;
    if (fft(CAGIR)) return 9;
    n=4; z->n=7;
    if (fft(CAGIR)) return 10;
    return 0;
}
