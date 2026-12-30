// Yalnız kıyas. KEMGU ile aynı satır düzeni, örnekler ve çıktı biçimi.
#include <cblas.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

void bas185(void *);
void bit185(void *);
extern void dgetrf_(int *, int *, double *, int *, int *, int *);
extern void dpotrf_(char *, int *, double *, int *, int *);
extern void dgesv_(int *, int *, double *, int *, int *, double *, int *, int *);

static void carp(int n, const double *restrict a, const double *restrict b, double *restrict c) {
    for (int k0 = 0; k0 < n; k0 += 32)
        for (int i = 0; i < n; ++i)
            for (int k = k0; k < n && k < k0+32; ++k) {
                double x = a[i*n+k];
                for (int j = 0; j < n; ++j)
                    c[i*n+j] += x*b[k*n+j];
            }
}

static void lu(int n, double *a, int *p) {
    for (int k = 0; k < n; ++k) {
        int r = k;
        for (int i = k+1; i < n; ++i)
            if (fabs(a[i*n+k]) > fabs(a[r*n+k])) r = i;
        if (a[r*n+k] == 0) abort();
        p[k] = r+1;
        if (r != k)
            for (int j = 0; j < n; ++j) {
                double x = a[r*n+j];
                a[r*n+j] = a[k*n+j];
                a[k*n+j] = x;
            }
        for (int i = k+1; i < n; ++i) {
            double x = (a[i*n+k] /= a[k*n+k]);
            for (int j = k+1; j < n; ++j)
                a[i*n+j] -= x*a[k*n+j];
        }
    }
}

static void coz(int n, const double *a, const int *p, double *y) {
    for (int i = 0; i < n; ++i) {
        double t = y[i];
        y[i] = y[p[i]-1];
        y[p[i]-1] = t;
    }
    for (int i = 0; i < n; ++i)
        for (int j = 0; j < i; ++j) y[i] -= a[i*n+j]*y[j];
    for (int i = n-1; i >= 0; --i) {
        for (int j = i+1; j < n; ++j) y[i] -= a[i*n+j]*y[j];
        y[i] /= a[i*n+i];
    }
}

static void kok(int n, double *a) {
    for (int k = 0; k < n; ++k) {
        double d = a[k*n+k] = sqrt(a[k*n+k]);
        for (int i = k+1; i < n; ++i) a[i*n+k] /= d;
        for (int i = k+1; i < n; ++i)
            for (int j = k+1; j <= i; ++j)
                a[i*n+j] -= a[i*n+k]*a[j*n+k];
    }
}

int main(int argc, char **argv) {
    if (argc != 4) return 1;
    int kip = atoi(argv[1]), blas = atoi(argv[2]), n = atoi(argv[3]);
    if (kip < 0 || kip > 3 || n < 1 || n > 1024) return 2;
    int adet = kip ? 2 : 1, boy = n*n;
    double *a = malloc(adet*boy*sizeof(double)), *b = malloc(boy*sizeof(double));
    double *c = calloc(boy,sizeof(double)), *y = malloc(adet*n*sizeof(double));
    int *p = calloc(adet*n,sizeof(int));
    if (!a || !b || !c || !y || !p) abort();
    // Katı köşegen baskınlığı ve simetri. İkinci sistem farklı.
    for (int t = 0; t < adet; ++t)
        for (int i = 0; i < n; ++i) {
            y[t*n+i] = (i+3*t)%17-8;
            for (int j = 0; j < n; ++j) {
                a[t*boy+i*n+j] = i == j ? 8*n+t : (i*j+i+j+t)%11-5;
                b[i*n+j] = (i*7+j*3)%13-6;
            }
        }
    bas185(NULL);
    for (int t = 0; t < adet; ++t) {
        double *d = a+t*boy, *z = y+t*n;
        int *q = p+t*n, bilgi = 0, bir = 1;
        if (!kip) {
            if (blas) cblas_dgemm(CblasRowMajor,CblasNoTrans,CblasNoTrans,n,n,n,1,a,n,b,n,0,c,n);
            else carp(n,a,b,c);
        } else if (blas) {
            if (kip == 1) dgetrf_(&n,&n,d,&n,q,&bilgi);
            if (kip == 2) dpotrf_("L",&n,d,&n,&bilgi);
            if (kip == 3) dgesv_(&n,&bir,d,&n,q,z,&n,&bilgi);
            if (bilgi) abort();
        } else if (kip == 2) kok(n,d);
        else {
            lu(n,d,q);
            if (kip == 3) coz(n,d,q,z);
        }
    }
    bit185(NULL);
    // LAPACK sütun öncelikli. Girdi simetrik, çıktıyı satıra çevir.
    printf("%d\n",adet*(kip == 3 ? n : boy+(kip == 1 ? n : 0)));
    for (int t = 0; t < adet; ++t) {
        if (kip == 3) {
            for (int i = 0; i < n; ++i) printf("%.17g\n",y[t*n+i]);
            continue;
        }
        for (int i = 0; i < n; ++i)
            for (int j = 0; j < n; ++j) {
                double x = !kip ? c[i*n+j] : a[t*boy+(blas ? j*n+i : i*n+j)];
                printf("%.17g\n",kip == 2 && i < j ? 0.0 : x);
            }
        if (kip == 1)
            for (int i = 0; i < n; ++i) printf("%d\n",p[t*n+i]-1);
    }
    free(a); free(b); free(c); free(y); free(p);
    return 0;
}
