// Aynı işlemler iki dilde. C11 ayrık işaretçiler, C++20 ödünç görünümler.
#include <stdint.h>
#include <stdlib.h>
#include <stdbool.h>
#include <string.h>
typedef int32_t I;
typedef struct { void *v; I n, kap, en; void *bolge; } Dizi;
#ifdef __cplusplus
#include <algorithm>
#include <functional>
#include <span>
#include <string_view>
#define DIS extern "C"
#define D(T) std::span<T>
#define AL(T, p) std::span<T>(static_cast<T *>((p)->v), static_cast<size_t>((p)->n))
#else
#define DIS
#define D(T) T *restrict
#define AL(T, p) ((T *)(p)->v)
#endif

// Başlık açma dahil. C'de iki uzunluğu da yalnız gereken işlere geçir.
#define IS(ad, T) \
static inline I ad##_is(D(const T), D(const T), D(T), D(T), D(T), I, I, I); \
DIS I ad(void *r, Dizi *x, Dizi *y, Dizi *a, Dizi *b, Dizi *z, I n) { \
    (void)r; \
    return ad##_is(AL(const T,x), AL(const T,y), AL(T,a), AL(T,b), AL(T,z), n, y->n, z->n); \
} \
static inline I ad##_is(D(const T) x, D(const T) y, D(T) a, D(T) b, D(T) z, I n, I m, I kapasite)

IS(bagac, I) {
    for (I i=0; i<n; ++i) {
        for (I p=0; 3*p<n;) {
            I j=0;
            while (j<3 && y[3*p+j]<x[i]) ++j;
            if (j<3 && y[3*p+j]==x[i]) { z[i]=1; break; }
            p=4*p+j+1;
        }
    }
    return n;
}

// Kök dönüşlerinin her iki yönünde aynı renk aktarımı.
static I ekle_kara(D(const I) x, D(I) a, I p, I i) {
    if (!p) { a[3*i+2]=1; return i; }
    I yer=3*p+(x[i]>x[p]);
    a[yer]=ekle_kara(x,a,a[yer],i);
    I sol=a[3*p], sag=a[3*p+1];
    if (a[3*sag+2] && !a[3*sol+2]) {
        a[3*p+1]=a[3*sag]; a[3*sag]=p;
        a[3*sag+2]=a[3*p+2]; a[3*p+2]=1;
        p=sag;
    }
    sol=a[3*p];
    if (a[3*sol+2] && a[3*a[3*sol]+2]) {
        a[3*p]=a[3*sol+1]; a[3*sol+1]=p;
        a[3*sol+2]=a[3*p+2]; a[3*p+2]=1;
        p=sol;
    }
    sol=a[3*p]; sag=a[3*p+1];
    if (a[3*sol+2] && a[3*sag+2]) {
        a[3*p+2]=1; a[3*sol+2]=a[3*sag+2]=0;
    }
    return p;
}

IS(kara, I) {
    I kok=0;
    for (I i=1; i<=n; ++i) {
        kok=ekle_kara(x,a,kok,i);
        a[3*kok+2]=0;
    }
    for (I i=1; i<=n; ++i) {
        I p=kok, d=0;
        while (p!=i) { p=a[3*p+(x[i]>x[p])]; d+=2; }
        z[i-1]=d+a[3*p+2];
    }
    return n;
}

static inline void indir(D(I) a, I boy, I son) {
    I p=0;
    while (2*p+1<boy) {
        I j=2*p+1;
        if (j+1<boy && a[j+1]<a[j]) ++j;
        if (a[j]>=son) break;
        a[p]=a[j]; p=j;
    }
    a[p]=son;
}

IS(oncelik, I) {
#ifdef __cplusplus
    for (I i=0; i<n; ++i) {
        a[i]=x[i];
        std::push_heap(a.begin(), a.begin()+i+1, std::greater<>{});
    }
    for (I i=n; i>0; --i) {
        std::pop_heap(a.begin(), a.begin()+i, std::greater<>{});
        z[n-i]=a[i-1];
    }
#else
    for (I i=0; i<n; ++i) {
        I p=i;
        while (p && a[(p-1)/2]>x[i]) { a[p]=a[(p-1)/2]; p=(p-1)/2; }
        a[p]=x[i];
    }
    for (I i=n; i>0; --i) {
        z[n-i]=a[0];
        indir(a,i-1,a[i-1]);
    }
#endif
    return n;
}

IS(olay, I) {
    for (I i=0; i<n; ++i) {
        z[i]=a[0];
        indir(a,256,a[0]+256*x[i]);
    }
    return n;
}

IS(lru, I) {
    I adet=0;
    for (I i=0; i<n; ++i) {
        I k=x[i];
        if (b[k] || a[0]==k) {
            z[i]=1; a[b[k]]=a[k]; b[a[k]]=b[k];
        } else if (adet==128) {
            I son=b[0];
            b[0]=b[son]; a[b[0]]=0; b[son]=0;
        } else ++adet;
        a[k]=a[0]; b[a[0]]=k; b[k]=0; a[0]=k;
    }
    return n;
}

IS(bfs, I) {
    z[0]=1;
    for (I i=0, son=1; i<son; ++i) {
        I u=a[i];
        for (I j=4*u; j<4*u+4; ++j) {
            I v=x[j];
            if (!z[v]) { z[v]=z[u]+1; a[son++]=v; }
        }
    }
    return n;
}

IS(yol, I) {
    for (I i=0; i<n; ++i) {
        I u=0, en=1000000;
        for (I j=0; j<n; ++j)
            if (!a[j] && z[j]<en) { en=z[j]; u=j; }
        a[u]=1;
        for (I j=0; j<n; ++j) {
            I yeni=en+x[u*n+j];
            if (yeni<z[j]) z[j]=yeni;
        }
    }
    return n;
}

IS(topo, I) {
    I son=0;
    for (I i=0; i<n; ++i) if (!a[i]) z[son++]=i;
    for (I i=0; i<son; ++i) {
        I u=z[i];
        for (I j=x[u]; j<x[u+1]; ++j) {
            I v=y[j];
            if (!--a[v]) z[son++]=v;
        }
    }
    return son;
}

IS(lcs, I) {
    for (I i=0; i<n; ++i) {
        I capraz=0;
        for (I j=1; j<=n; ++j) {
            I ust=z[j];
            if (x[i]==y[j-1]) z[j]=capraz+1;
            else if (z[j-1]>ust) z[j]=z[j-1];
            capraz=ust;
        }
    }
    return n+1;
}

IS(canta, I) {
    for (I i=0; i<n; ++i)
        for (I j=n; j>=x[i]; --j) {
            I aday=z[j-x[i]]+y[i];
            if (aday>z[j]) z[j]=aday;
        }
    return n+1;
}

IS(huffman, I) {
    I i=0, j=0;
    for (I k=0; k<n-1; ++k) {
        I t=0;
        for (I s=0; s<2; ++s)
            t+=(i<n && (j==k || x[i]<=z[j])) ? x[i++] : z[j++];
        z[k]=t;
    }
    return n-1;
}

IS(lz4, I) {
    I k=0;
    for (I i=0; i<n;) {
        I kod=x[i++], adet=kod>>4;
        if (adet==15) {
            I ek;
            do { if (i==n) return -1; ek=x[i++]; adet+=ek; } while (ek==255);
        }
        if (adet>n-i || adet>kapasite-k) return -1;
#ifdef __cplusplus
        std::copy_n(x.begin()+i, adet, z.begin()+k);
#else
        memcpy(z+k, x+i, adet*sizeof *z);
#endif
        i+=adet; k+=adet;
        if (i==n) return k;
        if (i+2>n) return -1;
        I uzak=x[i]+256*x[i+1]; i+=2;
        if (!uzak || uzak>k) return -1;
        adet=4+(kod&15);
        if (adet==19) {
            I ek;
            do { if (i==n) return -1; ek=x[i++]; adet+=ek; } while (ek==255);
        }
        if (adet>kapasite-k) return -1;
        for (I j=0; j<adet; ++j) z[k+j]=z[k+j-uzak];
        k+=adet;
    }
    return -1;
}

IS(crc, I) {
    uint32_t c=UINT32_MAX;
    for (I i=0; i<n; ++i) c=(c>>8)^(uint32_t)y[(c^x[i])&255];
    z[0]=(I)~c;
    return 1;
}

IS(adler, I) {
    uint32_t u=1, v=0;
    for (I i=0; i<n; ++i) {
        u=(u+x[i])%65521;
        v=(v+u)%65521;
    }
    z[0]=(I)((v<<16)|u);
    return 1;
}

IS(sanal, I) {
    for (I pc=0; pc<n;) {
        I kod=x[pc++], d=(kod>>3)&3, r=(kod>>5)&3, v=z[d];
        switch (kod&7) {
        case 0: v=kod>>7; break;
        case 1: v+=z[r]; break;
        case 2: v^=z[r]; break;
        case 3: v=v*3+z[r]; break;
        case 4: v|=z[r]; break;
        case 5: v>>=2; break;
        case 6: pc+=v<z[r]; break;
        default: v+=kod>>7;
        }
        z[d]=v&65535;
    }
    return 4;
}

static inline bool rakam(I c) { return c>='0' && c<='9'; }
static inline bool harf(I c) { return c>='a' && c<='z'; }

IS(ifade, I) {
    I k=0;
    for (I i=0; i<n;) {
        I toplam=0, carpim=1;
        for (;;) {
            I ilk=i, v=0;
            while (i<n && rakam(x[i])) v=10*v+x[i++]-'0';
            if (i==ilk || i==n) return -1;
            carpim*=v;
            I c=x[i++];
            if (c=='*') continue;
            toplam+=carpim; carpim=1;
            if (c=='\n') break;
            if (c!='+') return -1;
        }
        z[k++]=toplam;
    }
    return k;
}

IS(sozcuk, I) {
    I k=0;
    for (I i=0; i<n;) {
        I ilk=i, c=x[i++], tur=c;
        if (c<=32) continue;
        if (harf(c)) {
            tur=1;
            while (i<n && (harf(x[i]) || rakam(x[i]))) ++i;
        } else if (rakam(c)) {
            tur=2;
            while (i<n && rakam(x[i])) ++i;
        }
        z[k++]=tur*256+i-ilk;
    }
    return k;
}

IS(csv, I) {
    I k=0;
    bool alinti=false;
    for (I i=0; i<n;) {
        I c=x[i++];
        if (c=='"') {
            if (alinti && i<n && x[i]=='"') { z[k++]=c; ++i; }
            else alinti=!alinti;
        } else {
            if (!alinti && c==',') c=-1;
            if (!alinti && c=='\n') c=-2;
            z[k++]=c;
        }
    }
    return alinti ? -1 : k;
}

#ifdef __cplusplus
static inline I ekle(D(I) z, I k, std::string_view s) {
    std::copy(s.begin(), s.end(), z.begin()+k);
    return k+s.size();
}
#else
static inline I ekle(D(I) z, I k, const char *s) {
    while (*s) z[k++]=*s++;
    return k;
}
#endif

IS(markdown, I) {
    I k=0;
    for (I i=0; i<n; ++i) {
        bool baslik=x[i]=='#' && i+1<n && x[i+1]==' ', vurgu=false;
        k=ekle(z,k,baslik ? "<h1>" : "<p>");
        if (baslik) i+=2;
        while (i<n && x[i]!='\n') {
            I c=x[i++];
            if (c=='*') {
                k=ekle(z,k,vurgu ? "</em>" : "<em>");
                vurgu=!vurgu;
            } else if (c=='<') k=ekle(z,k,"&lt;");
            else if (c=='&') k=ekle(z,k,"&amp;");
            else z[k++]=c;
        }
        if (vurgu) return -1;
        k=ekle(z,k,baslik ? "</h1>\n" : "</p>\n");
    }
    return k;
}

IS(fark, I) {
    for (I i=1; i<=n; ++i) {
        I capraz=z[0]; z[0]=i;
        for (I j=1; j<=n; ++j) {
            I ust=z[j], en=capraz+(x[i-1]!=y[j-1]);
            if (ust+1<en) en=ust+1;
            if (z[j-1]+1<en) en=z[j-1]+1;
            z[j]=en; capraz=ust;
        }
    }
    return n+1;
}

IS(arama, I) {
    if (!m) return -1;
    for (I i=1, j=0; i<m; ++i) {
        while (j && y[j]!=y[i]) j=a[j-1];
        a[i]=j+=(y[j]==y[i]);
    }
    I k=0;
    for (I i=0, j=0; i<n; ++i) {
        while (j && y[j]!=x[i]) j=a[j-1];
        j+=y[j]==x[i];
        if (j==m) { z[k++]=i+1-m; j=a[j-1]; }
    }
    return k;
}

IS(bulanik, I) {
    for (I i=1; i<n-1; ++i)
        for (I p=i*n+1; p<(i+1)*n-1; ++p)
            z[p]=(x[p-n-1]+x[p-n]+x[p-n+1]+x[p-1]+x[p]+x[p+1]+x[p+n-1]+x[p+n]+x[p+n+1])/9;
    return n*n;
}

IS(sobel, I) {
    for (I i=1; i<n-1; ++i)
        for (I p=i*n+1; p<(i+1)*n-1; ++p) {
            I u=x[p-n+1]+2*x[p+1]+x[p+n+1]-x[p-n-1]-2*x[p-1]-x[p+n-1];
            I v=x[p+n-1]+2*x[p+n]+x[p+n+1]-x[p-n-1]-2*x[p-n]-x[p-n+1];
            z[p]=abs(u)+abs(v);
        }
    return n*n;
}

IS(ses, I) {
    for (I i=0; i<n; ++i) {
        I v=(3*x[i]+2*y[i])/4;
#ifdef __cplusplus
        z[i]=std::clamp(v,-32768,32767);
#else
        z[i]=v>32767 ? 32767 : v< -32768 ? -32768 : v;
#endif
    }
    return n;
}

IS(fft, double) {
    for (I i=0, j=0; i<n; ++i) {
        z[2*j]=x[i];
        I bit=n/2;
        while (j&bit) { j^=bit; bit/=2; }
        j^=bit;
    }
    for (I boy=2; boy<=n; boy*=2) {
        I adim=2*n/boy;
        for (I i=0; i<2*n; i+=2*boy)
            for (I j=0; j<boy/2; ++j) {
                I p=i+2*j, q=p+boy;
                double u=y[j*adim], v=y[j*adim+1];
                double r=u*z[q]-v*z[q+1], s=v*z[q]+u*z[q+1];
                z[q]=z[p]-r; z[q+1]=z[p+1]-s;
                z[p]+=r; z[p+1]+=s;
            }
    }
    return 2*n;
}

IS(seyrek, I) {
    for (I i=0; i<n; ++i) {
        I t=0;
        for (I j=x[i]; j<x[i+1]; ++j) t+=a[j]*b[y[j]];
        z[i]=t;
    }
    return n;
}

IS(lu, double) {
    for (I k=0; k<n; ++k) {
        if (z[k*n+k]==0) return -1;
        for (I i=k+1; i<n; ++i) {
            double carpan=z[i*n+k]/z[k*n+k];
            z[i*n+k]=carpan;
            for (I j=k+1; j<n; ++j) z[i*n+j]-=carpan*z[k*n+j];
        }
    }
    return n*n;
}

IS(kume, I) {
    for (I tur=0; tur<6; ++tur) {
#ifdef __cplusplus
        std::fill(a.begin(), a.end(), 0);
#else
        memset(a, 0, 24*sizeof *a);
#endif
        for (I i=0; i<n; ++i) {
            I en=3000000, kim=0;
            for (I j=0; j<8; ++j) {
                I u=x[i]-z[2*j], v=y[i]-z[2*j+1], d=u*u+v*v;
                if (d<en) { en=d; kim=j; }
            }
            a[3*kim]+=x[i]; a[3*kim+1]+=y[i]; ++a[3*kim+2];
        }
        for (I j=0; j<8; ++j) {
            I adet=a[3*j+2];
            if (adet) { z[2*j]=a[3*j]/adet; z[2*j+1]=a[3*j+1]/adet; }
        }
    }
    return 16;
}

IS(karar, I) {
    for (I i=0; i<n; ++i) {
        I p=1;
        while (p<256) p=2*p+(x[8*i+y[p]]>a[p]);
        z[i]=b[p-256];
    }
    return n;
}

IS(parcacik, I) {
    for (I tur=0; tur<32; ++tur)
        for (I i=0; i<n; ++i) {
            I u=z[i]+a[i], v=z[n+i]+(--b[i]);
            if (u<0) { u=-u; a[i]=-a[i]; }
            if (u>4096) { u=8192-u; a[i]=-a[i]; }
            if (v<0) { v=-v; b[i]=-b[i]; }
            if (v>4096) { v=8192-v; b[i]=-b[i]; }
            z[i]=u; z[n+i]=v;
        }
    return 2*n;
}

IS(yasam, I) {
    for (I i=1; i<n-1; ++i)
        for (I p=i*n+1; p<(i+1)*n-1; ++p) {
            I t=x[p-n-1]+x[p-n]+x[p-n+1]+x[p-1]+x[p+1]+x[p+n-1]+x[p+n]+x[p+n+1];
            if (t==3 || (t==2 && x[p])) z[p]=1;
        }
    return n*n;
}

static bool doldur(D(I) z, D(I) a, I p, I son) {
    while (p<son && z[p]) ++p;
    if (p==son) return true;
    I r=p%81/9, c=9+p%9, h=18+(r/3)*3+p%9/3;
    I kalan=1022 & ~(a[r]|a[c]|a[h]);
    while (kalan) {
        I bit=kalan & -kalan;
        kalan-=bit;
        a[r]|=bit; a[c]|=bit; a[h]|=bit;
        z[p]=bit;
        if (doldur(z,a,p+1,son)) return true;
        a[r]^=bit; a[c]^=bit; a[h]^=bit;
        z[p]=0;
    }
    return false;
}

IS(sudoku, I) {
    for (I i=0; i<n; ++i) {
        for (I j=0; j<27; ++j) a[j]=0;
        for (I j=0; j<81; ++j) {
            I bit=z[81*i+j], r=j/9, c=9+j%9, h=18+(r/3)*3+j%9/3;
            if ((a[r]|a[c]|a[h])&bit) return -1;
            a[r]|=bit; a[c]|=bit; a[h]|=bit;
        }
        if (!doldur(z,a,81*i,81*i+81)) return -1;
    }
    return 81*n;
}

IS(satranc, I) {
    I k=0;
    for (I i=0; i<n; ++i) {
        for (I p=0; p<128; ++p) {
            I tas=x[128*i+p];
            if (tas<=0) continue;
            I ilk=tas==1 ? 8 : tas==2 ? 4 : 0;
            I son=tas==1 ? 16 : tas==3 ? 4 : 8;
            for (I j=ilk; j<son; ++j)
                for (I q=p+y[j]; !(q&136) && x[128*i+q]<=0; q+=y[j]) {
                    z[k++]=p*128+q;
                    if (tas==1 || x[128*i+q]) break;
                }
        }
        z[k++]=-1;
    }
    return k;
}

IS(carp, I) {
    for (I i=0; i<n; ++i) {
        I elde=0;
        for (I j=0; j<n; ++j) {
            I t=x[i]*y[j]+z[i+j]+elde;
            z[i+j]=t%10000; elde=t/10000;
        }
        z[i+n]=elde;
    }
    return 2*n;
}
