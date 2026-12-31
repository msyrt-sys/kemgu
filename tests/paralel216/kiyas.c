// KEMGU ile aynı tam sayı aritmetiği ve aynı satır havuzu.
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#ifdef _OPENMP
#include <omp.h>
#endif
#include "satir.h"
void bas185(void *);
void bit185(void *);

static int mandel(int i) {
    int a=i%512*24-8192, b=i/512*24-4608, x=0, y=0, k=0;
    while (k<192 && x*x+y*y<=67108864) {
        int t=(x*x-y*y)/4096+a;
        y=2*x*y/4096+b;
        x=t;
        ++k;
    }
    return k;
}

static int kuvvet(int i) {
    int x=i%128, y=i/128, s=0;
    for (int j=0; j<8192; ++j) {
        int u=j%128-x, v=j/128-y;
        s+=u*(j%7+1)*1024/(1+u*u+v*v);
    }
    return s;
}

static int kelime(const char *satir) {
    int s=0, arada=1;
    for (const char *p=satir; *p; ++p) {
        if (*p==' ' || *p=='\t') arada=1;
        else { s+=arada; arada=0; }
    }
    return s;
}

// Girdi şeması boş olmayan tamsayı dizileridir.
static int oku_json(const char *p) {
    if (*p++!='[') abort();
    int s=0;
    for (;;) {
        char *son;
        s+=(int)strtol(p,&son,10);
        if (p==son) abort();
        if (*son==']' && !son[1]) return s;
        if (*son!=',') abort();
        p=son+1;
    }
}

// Kararlı dört bayt geçişi. Her işçinin kendi sayacı ve yazma aralığı var.
static void sirala(int *a, int n) {
    int *b=malloc(sizeof(int)*n);
    int say[16][256];
    #pragma omp parallel
    {
        int id=0, p=1;
#ifdef _OPENMP
        id=omp_get_thread_num();
        p=omp_get_num_threads();
#endif
        int *x=a, *y=b;
        for (int bit=0; bit<32; bit+=8) {
            int maske=bit==24 ? 128 : 0;
            for (int j=0; j<256; ++j) say[id][j]=0;
            for (int i=n*id/p; i<n*(id+1)/p; ++i)
                say[id][((x[i]>>bit)&255)^maske]++;
            #pragma omp barrier
            #pragma omp single
            {
                int k=0;
                for (int j=0; j<256; ++j)
                    for (int t=0; t<p; ++t) {
                        int c=say[t][j];
                        say[t][j]=k;
                        k+=c;
                    }
            }
            for (int i=n*id/p; i<n*(id+1)/p; ++i)
                y[say[id][((x[i]>>bit)&255)^maske]++]=x[i];
            #pragma omp barrier
            int *tmp=x; x=y; y=tmp;
        }
    }
    free(b);
}

int main(int argc, char **argv) {
    if (argc!=4) return 1;
    int is=atoi(argv[1]), n=atoi(argv[2]), p=atoi(argv[3]);
    if (n<=0 || p<1 || p>16 || (is==1 && n!=1024*1024)) return 2;
#ifdef _OPENMP
    omp_set_dynamic(0);
    omp_set_num_threads(p);
#endif
    int *a=malloc(sizeof(int)*n), *b=malloc(sizeof(int)*n);
    const char **satirlar=is>=6 ? malloc(sizeof(*satirlar)*n) : NULL;
    int t=216;
    for (int i=0; i<n; ++i) {
        if (is==1) { a[i]=i%31-15; b[i]=i%53-26; }
        else if (is==2) { t=t*1664525+1013904223; a[i]=t; }
        else if (is>=6) satirlar[i]=(is==6 ? metinler : diziler)[i%SATIR];
        else a[i]=i;
    }
    bas185(NULL);
    int *c;
    if (is==2) { sirala(a,n); c=a; }
    else if (is==1) {
        c=calloc(n,sizeof(int));
        #pragma omp parallel for
        for (int i=0; i<1024; ++i)
            for (int k=0; k<1024; ++k)
                for (int j=0; j<1024; ++j)
                    c[i*1024+j]+=a[i*1024+k]*b[k*1024+j];
    } else {
        c=malloc(sizeof(int)*n);
        #pragma omp parallel for schedule(dynamic, 256)
        for (int i=0; i<n; ++i)
            c[i]=is==0 ? mandel(a[i]) : is==3 ? kuvvet(a[i]) :
                is==4 ? kelime(metinler[a[i]%SATIR]) : is==5 ? oku_json(diziler[a[i]%SATIR]) :
                is==6 ? kelime(satirlar[i]) : oku_json(satirlar[i]);
    }
    bit185(NULL);
    int64_t h=1, s=0;
    for (int i=0; i<n; ++i) { h=h*65599+c[i]; s+=c[i]; }
    printf("%d\n%" PRId64 "\n%" PRId64 "\n",n,h,s);
    if (c!=a) free(c);
    free(satirlar);
    free(a);
    free(b);
}
