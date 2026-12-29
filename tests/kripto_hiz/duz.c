/* Taşınabilir, sabit süreli düz C karşılığı: elle yazılmış vektör ya da makine kodu yok. 64x64->128 çarpım dışında C11. */
#include <stdint.h>
#include <string.h>
typedef uint64_t u; typedef unsigned __int128 uu; typedef uint8_t b8; typedef uint32_t w32;
#define M51 0x7ffffffffffffULL
typedef struct { u v[5]; } fe;
static u oku8(const b8 *p){u r=0;for(int i=0;i<8;i++)r|=(u)p[i]<<(8*i);return r;}
static void yaz8(b8 *p,u x){for(int i=0;i<8;i++)p[i]=(b8)(x>>(8*i));}
static w32 oku4(const b8 *p){return (w32)p[0]|(w32)p[1]<<8|(w32)p[2]<<16|(w32)p[3]<<24;}
static void yaz4(b8 *p,w32 x){for(int i=0;i<4;i++)p[i]=(b8)(x>>(8*i));}
static inline fe top(fe a,fe b){fe r;for(int i=0;i<5;i++)r.v[i]=a.v[i]+b.v[i];return r;}
static inline fe cik(fe a,fe b){ /* a + 4p - b; girdi < 2^53 */
    fe r;r.v[0]=a.v[0]+0x1fffffffffffb4ULL-b.v[0];
    for(int i=1;i<5;i++)r.v[i]=a.v[i]+0x1ffffffffffffcULL-b.v[i];return r;}
static inline fe tasi(uu a,uu b,uu c,uu d,uu e){
    fe r;u k;
    r.v[0]=(u)a&M51;b+=(u)(a>>51);r.v[1]=(u)b&M51;c+=(u)(b>>51);r.v[2]=(u)c&M51;d+=(u)(c>>51);
    r.v[3]=(u)d&M51;e+=(u)(d>>51);r.v[4]=(u)e&M51;k=(u)(e>>51);
    r.v[0]+=k*19;r.v[1]+=r.v[0]>>51;r.v[0]&=M51;return r;}
static inline fe carp(fe x,fe y){
    u a=x.v[0],b=x.v[1],c=x.v[2],d=x.v[3],e=x.v[4],A=y.v[0],B=y.v[1],C=y.v[2],D=y.v[3],E=y.v[4];
    u B1=B*19,C1=C*19,D1=D*19,E1=E*19;
    return tasi((uu)a*A+(uu)b*E1+(uu)c*D1+(uu)d*C1+(uu)e*B1,(uu)a*B+(uu)b*A+(uu)c*E1+(uu)d*D1+(uu)e*C1,
        (uu)a*C+(uu)b*B+(uu)c*A+(uu)d*E1+(uu)e*D1,(uu)a*D+(uu)b*C+(uu)c*B+(uu)d*A+(uu)e*E1,
        (uu)a*E+(uu)b*D+(uu)c*C+(uu)d*B+(uu)e*A);}
static inline fe kare(fe x){
    u a=x.v[0],b=x.v[1],c=x.v[2],d=x.v[3],e=x.v[4],a2=2*a,b2=2*b,d1=19*d,e1=19*e,d2=2*d1,e2=2*e1;
    return tasi((uu)a*a+(uu)b*e2+(uu)c*d2,(uu)a2*b+(uu)c*e2+(uu)d*d1,(uu)a2*c+(uu)b*b+(uu)d*e2,
        (uu)a2*d+(uu)b2*c+(uu)e*e1,(uu)a2*e+(uu)b2*d+(uu)c*c);}
static fe kare_n(fe x,int n){while(n--)x=kare(x);return x;}
static fe carp121665(fe x){uu r[5];for(int i=0;i<5;i++)r[i]=(uu)x.v[i]*121665;return tasi(r[0],r[1],r[2],r[3],r[4]);}
/* a^(2^250-1); a^11 */
static fe us250(fe z,fe *z11){
    fe z2=kare(z),z9=carp(kare_n(z2,2),z);*z11=carp(z9,z2);
    fe a=carp(kare(*z11),z9),b=carp(kare_n(a,5),a),c=carp(kare_n(b,10),b),d=carp(kare_n(c,20),c);
    d=carp(kare_n(d,10),b);c=carp(kare_n(d,50),d);a=carp(kare_n(c,100),c);return carp(kare_n(a,50),d);}
static fe ters(fe z){fe t,a=us250(z,&t);return carp(kare_n(a,5),t);}
static fe us2523(fe z){fe t,a=us250(z,&t);return carp(kare_n(a,2),z);}
static fe sozden(u a,u b,u c,u d){fe r={{a&M51,(a>>51|b<<13)&M51,(b>>38|c<<26)&M51,(c>>25|d<<39)&M51,(d>>12)&M51}};return r;}
static fe ac(const b8 *s){return sozden(oku8(s),oku8(s+8),oku8(s+16),oku8(s+24));}
static void paket(b8 *s,fe a){
    u *v=a.v,k;
    for(int n=0;n<2;n++){for(int i=0;i<4;i++){v[i+1]+=v[i]>>51;v[i]&=M51;}v[0]+=19*(v[4]>>51);v[4]&=M51;}
    k=(v[0]+19)>>51;for(int i=1;i<5;i++)k=(v[i]+k)>>51;
    v[0]+=19*k;for(int i=0;i<4;i++){v[i+1]+=v[i]>>51;v[i]&=M51;}v[4]&=M51;
    yaz8(s,v[0]|v[1]<<51);yaz8(s+8,v[1]>>13|v[2]<<38);yaz8(s+16,v[2]>>26|v[3]<<25);yaz8(s+24,v[3]>>39|v[4]<<12);}
static const fe BIR={{1}},SIFIR={{0}};
static void takas(fe *a,fe *b,u m){for(int i=0;i<5;i++){u x=(a->v[i]^b->v[i])&m;a->v[i]^=x;b->v[i]^=x;}}
int duz_x25519(b8 *o,const b8 *k,const b8 *u8){
    b8 z[32];memcpy(z,k,32);z[0]&=248;z[31]=(z[31]&127)|64;
    fe x1=ac(u8),x2=BIR,z2=SIFIR,x3=x1,z3=BIR;u son=0;
    for(int i=254;i>=0;i--){
        u b=z[i/8]>>(i%8)&1,m=0-(b^son);son=b;takas(&x2,&x3,m);takas(&z2,&z3,m);
        fe A=top(x2,z2),B=cik(x2,z2),C=top(x3,z3),D=cik(x3,z3),DA=carp(D,A),CB=carp(C,B),AA=kare(A),BB=kare(B),E=cik(AA,BB);
        x3=kare(top(DA,CB));z3=carp(x1,kare(cik(DA,CB)));x2=carp(AA,BB);z2=carp(E,top(AA,carp121665(E)));
    }
    takas(&x2,&x3,0-son);takas(&z2,&z3,0-son);
    paket(o,carp(x2,ters(z2)));b8 r=0;for(int i=0;i<32;i++)r|=o[i];return r==0;}

/* Ed25519 */
typedef struct {fe x,y,z,t;} nk; typedef struct {fe p,m,z,t;} on; /* p1p1 için de nk */
static const u TAB[768]={
#include "tablo.inc"
};
static const fe DD={{0x34dca135978a3,0x1a8283b156ebd,0x5e7a26001c029,0x739c663a03cbb,0x52036cee2b6ff}},
 D2={{0x69b9426b2f159,0x35050762add7a,0x3cf44c0038052,0x6738cc7407977,0x2406d9dc56dff}},
 KI={{0x61b274a0ea0b0,0xd5a5fc8f189d,0x7ef5e9cbd0c60,0x78595a6804c9e,0x2b8324804fc1d}};
static inline nk kapat(nk r,int t){nk p;p.x=carp(r.x,r.t);p.y=carp(r.y,r.z);p.z=carp(r.z,r.t);p.t=t?carp(r.x,r.y):SIFIR;return p;}
static inline nk iki(nk p,int t){
    fe a=kare(p.x),b=kare(p.y),c=kare(p.z),d=kare(top(p.x,p.y));nk r;
    r.y=top(b,a);r.z=cik(b,a);r.x=cik(d,r.y);r.t=cik(top(top(c,c),a),b);
    return kapat(r,t);}
static inline on hazir(nk p){on q={top(p.y,p.x),cik(p.y,p.x),top(p.z,p.z),carp(p.t,D2)};return q;}
static inline nk ekle(nk p,on q,int t){
    fe a=carp(cik(p.y,p.x),q.m),b=carp(top(p.y,p.x),q.p),c=carp(p.t,q.t),d=carp(p.z,q.z);
    nk r={cik(b,a),top(b,a),top(d,c),cik(d,c)};return kapat(r,t);}
static inline nk eklek(nk p,on q){
    fe a=carp(cik(p.y,p.x),q.m),b=carp(top(p.y,p.x),q.p),c=carp(p.t,q.t),d=top(p.z,p.z);
    nk r={cik(b,a),top(b,a),top(d,c),cik(d,c)};return kapat(r,1);}
/* m: tümü bir ya da sıfır. Doğruysa -q. */
static inline on eksi(on q,u m){takas(&q.p,&q.m,m);fe n=cik(SIFIR,q.t);for(int i=0;i<5;i++)q.t.v[i]^=(q.t.v[i]^n.v[i])&m;return q;}
static on tabandan(int j,u k){
    u r[12]={0};
    for(u i=0;i<8;i++){u m=0-(((i^k)-1)>>63);for(int w=0;w<12;w++)r[w]|=TAB[(j*8+i)*12+w]&m;}
    on q={sozden(r[0],r[1],r[2],r[3]),sozden(r[4],r[5],r[6],r[7]),SIFIR,sozden(r[8],r[9],r[10],r[11])};return q;}
static const u L[4]={0x5812631a5cf5d3ed,0x14def9dea2f79cd6,0,0x1000000000000000},MU[5]={0xed9ce5a30a2c131b,0x2106215d086329a7,0xffffffffffffffeb,0xffffffffffffffff,0xf};
static void bcarp(u *r,const u *a,int n,const u *b,int m){
    for(int i=0;i<n+m;i++)r[i]=0;
    for(int i=0;i<n;i++){u c=0;for(int j=0;j<m;j++){uu t=(uu)a[i]*b[j]+r[i+j]+c;r[i+j]=(u)t;c=(u)(t>>64);}r[i+m]=c;}}
static void azalt(u *r,const u *x){
    u q[10],t[9],e[5];bcarp(q,x+3,5,MU,5);bcarp(t,q+5,5,L,4);u k=0;
    for(int i=0;i<5;i++){uu d=(uu)x[i]-t[i]-k;e[i]=(u)d;k=(u)(d>>64)&1;}
    for(int n=0;n<2;n++){u f[5];k=0;for(int i=0;i<5;i++){uu d=(uu)e[i]-(i<4?L[i]:0)-k;f[i]=(u)d;k=(u)(d>>64)&1;}
        u m=k-1;for(int i=0;i<5;i++)e[i]^=(e[i]^f[i])&m;}
    for(int i=0;i<4;i++)r[i]=e[i];}
static void carptop(u *r,const u *a,const u *b,const u *c){u t[8];bcarp(t,a,4,b,4);u k=0;for(int i=0;i<8;i++){uu d=(uu)t[i]+(i<4?c[i]:0)+k;t[i]=(u)d;k=(u)(d>>64);}azalt(r,t);}
static nk tabanla(const u *s){
    static const u Y[4]={0x2c09318d2e7ae9f7,0xa6f7cef517bce6b,0,0x800000000000000},K[4]={0x6b7618ba46cc4a8e,0x6377adfa39bee7b8,0xffffffffffffffff,0x7ffffffffffffff};
    u k[4];carptop(k,s,Y,K);nk p={SIFIR,BIR,BIR,SIFIR};
    for(int i=7;i>=0;i--){
        if(i<7)p=iki(p,1);
        for(int j=0;j<8;j++){u w=k[j/2]>>(32*(j&1)+i);u e=0-(1-(w>>24&1)),x=(w&1)|(w>>7&2)|(w>>14&4);p=eklek(p,eksi(tabandan(j,(x^e)&7),e));}
    }
    return p;}
static void npaket(b8 *s,nk p,fe zi){b8 x[32];paket(x,carp(p.x,zi));paket(s,carp(p.y,zi));s[31]|=(b8)(x[0]<<7);}
/* düz SHA-512 */
static const u K5[80]={
#include "k512.inc"
};
#define RR(x,n) ((x)>>(n)|(x)<<(64-(n)))
typedef struct {u h[8];b8 t[128];u n;} sha;
static void blok(u *h,const b8 *p){u w[80],s[8];for(int i=0;i<16;i++){u x=0;for(int j=0;j<8;j++)x=x<<8|p[8*i+j];w[i]=x;}
    for(int i=16;i<80;i++)w[i]=(RR(w[i-2],19)^RR(w[i-2],61)^w[i-2]>>6)+w[i-7]+(RR(w[i-15],1)^RR(w[i-15],8)^w[i-15]>>7)+w[i-16];
    memcpy(s,h,64);
    for(int i=0;i<80;i++){u a=s[7]+(RR(s[4],14)^RR(s[4],18)^RR(s[4],41))+((s[4]&s[5])^(~s[4]&s[6]))+K5[i]+w[i],b=(RR(s[0],28)^RR(s[0],34)^RR(s[0],39))+((s[0]&s[1])^(s[0]&s[2])^(s[1]&s[2]));
        memmove(s+1,s,56);s[4]+=a;s[0]=a+b;}
    for(int i=0;i<8;i++)h[i]+=s[i];}
static void s_ac(sha *c){static const u i[8]={0x6a09e667f3bcc908,0xbb67ae8584caa73b,0x3c6ef372fe94f82b,0xa54ff53a5f1d36f1,0x510e527fade682d1,0x9b05688c2b3e6c1f,0x1f83d9abfb41bd6b,0x5be0cd19137e2179};memcpy(c->h,i,64);c->n=0;}
static void s_yedir(sha *c,const b8 *p,u n){while(n--){c->t[c->n++%128]=*p++;if(c->n%128==0){blok(c->h,c->t);while(n>=128){blok(c->h,p);p+=128;n-=128;c->n+=128;}}}}
static void s_bit(sha *c,b8 *o){u n=c->n;b8 z=128;s_yedir(c,&z,1);z=0;while(c->n%128!=112)s_yedir(c,&z,1);b8 l[16]={0};for(int i=0;i<8;i++)l[15-i]=(b8)(n*8>>(8*i));s_yedir(c,l,16);for(int i=0;i<64;i++)o[i]=(b8)(c->h[i/8]>>(56-8*(i%8)));}
static void indir(u *r,const b8 *h){u x[8];for(int i=0;i<8;i++)x[i]=oku8(h+8*i);azalt(r,x);}
void duz_acik(b8 *pk,const b8 *t){sha c;b8 h[64];u a[4];s_ac(&c);s_yedir(&c,t,32);s_bit(&c,h);h[0]&=248;h[31]=(h[31]&63)|64;for(int i=0;i<4;i++)a[i]=oku8(h+8*i);nk p=tabanla(a);npaket(pk,p,ters(p.z));}
void duz_imzala(b8 *im,const b8 *tohum,const b8 *m,u n){
    sha c;b8 h[64],o[64],pk[32];u a[4],r[4],k[4];s_ac(&c);s_yedir(&c,tohum,32);s_bit(&c,h);h[0]&=248;h[31]=(h[31]&63)|64;
    for(int i=0;i<4;i++)a[i]=oku8(h+8*i);
    s_ac(&c);s_yedir(&c,h+32,32);s_yedir(&c,m,n);s_bit(&c,o);indir(r,o);
    nk A=tabanla(a),R=tabanla(r);fe t=ters(carp(A.z,R.z));npaket(pk,A,carp(t,R.z));npaket(im,R,carp(t,A.z));
    s_ac(&c);s_yedir(&c,im,32);s_yedir(&c,pk,32);s_yedir(&c,m,n);s_bit(&c,o);indir(k,o);
    carptop(k,k,a,r);for(int i=0;i<4;i++)yaz8(im+32+8*i,k[i]);}
static int esit(const b8 *a,const b8 *b){b8 d=0;for(int i=0;i<32;i++)d|=a[i]^b[i];return d==0;}
static int eksi_ac(nk *p,const b8 *s){
    b8 e[32],f[32];p->y=ac(s);p->z=BIR;paket(e,p->y);memcpy(f,s,32);f[31]&=127;if(!esit(e,f))return 0;
    fe n=kare(p->y),d=carp(n,DD);n=cik(n,BIR);d=top(d,BIR);
    fe d3=carp(kare(d),d),x=carp(kare(d3),d);x=carp(carp(us2523(carp(x,n)),d3),n);
    paket(e,carp(kare(x),d));paket(f,n);
    if(!esit(e,f)){x=carp(x,KI);paket(e,carp(kare(x),d));if(!esit(e,f))return 0;}
    paket(e,x);b8 z[32]={0};if((e[0]&1)==s[31]>>7){if((s[31]>>7)&&esit(e,z))return 0;x=cik(SIFIR,x);}
    else if((s[31]>>7)&&esit(e,z))return 0;
    p->x=x;p->t=carp(x,p->y);return 1;}
static nk secs(const nk *k,u j){nk r;memset(&r,0,sizeof r);for(u i=0;i<8;i++){u m=0-((((i+1)^j)-1)>>63);for(int w=0;w<20;w++)((u*)&r)[w]|=((const u*)&k[i])[w]&m;}return r;}
static void yazs(nk *k,nk v,u j){for(u i=0;i<8;i++){u m=0-((((i+1)^j)-1)>>63);for(int w=0;w<20;w++){u*x=(u*)&k[i]+w;*x^=(*x^((u*)&v)[w])&m;}}}
static nk topla8(nk *k){nk a=k[7],t=k[7];for(int i=6;i>=0;i--){a=ekle(a,hazir(k[i]),1);t=ekle(t,hazir(a),1);}return t;}
static void onalti(int8_t *d,const u *s){int c=0;for(int i=0;i<64;i++){int v=(int)(s[i/16]>>(4*(i%16))&15)+c;c=(v+8)>>4;d[i]=(int8_t)(v-(c<<4));}}
int duz_dogrula(const b8 *im,const b8 *pk,const b8 *m,u n){
    u s[4],k[4],b=0;for(int i=0;i<4;i++){s[i]=oku8(im+32+8*i);uu d=(uu)s[i]-L[i]-b;b=(u)(d>>64)&1;}if(!b)return 0;
    nk q;if(!eksi_ac(&q,pk))return 0;b8 bir[32]={1};if(esit(pk,bir))return 0;
    sha c;b8 o[64];s_ac(&c);s_yedir(&c,im,32);s_yedir(&c,pk,32);s_yedir(&c,m,n);s_bit(&c,o);indir(k,o);
    int8_t dk[64],dl[64];onalti(dk,k);onalti(dl,L);
    nk kk[8],kl[8],B={SIFIR,BIR,BIR,SIFIR};for(int i=0;i<8;i++)kk[i]=kl[i]=B;
    for(int i=0;i<64;i++){
        on h=hazir(q);u e=0-((u)(int64_t)dk[i]>>63),a=(((u)(int64_t)dk[i])^e)-e;
        yazs(kk,ekle(secs(kk,a),eksi(h,e),1),a);
        if(dl[i]){int g=dl[i];u f=g<0?~(u)0:0;g=g<0?-g:g;kl[g-1]=ekle(kl[g-1],eksi(h,f),1);}
        if(i<63){q=iki(q,0);q=iki(q,0);q=iki(q,0);q=iki(q,1);}
    }
    nk l=topla8(kl);b8 e[32],f[32];paket(e,l.x);paket(f,cik(l.y,l.z));b8 z[32]={0};if(!esit(e,z)||!esit(f,z))return 0;
    nk p=ekle(topla8(kk),hazir(tabanla(s)),0);npaket(e,p,ters(p.z));return esit(e,im);}

/* ChaCha20 ve Poly1305 (44/44/42 bit) */
#define RL(x,n) ((x)<<(n)|(x)>>(32-(n)))
#define QR(a,b,c,d) a+=b;d=RL(d^a,16);c+=d;b=RL(b^c,12);a+=b;d=RL(d^a,8);c+=d;b=RL(b^c,7);
static void cc(w32 *o,const w32 *s){w32 x[16];memcpy(x,s,64);for(int i=0;i<10;i++){QR(x[0],x[4],x[8],x[12])QR(x[1],x[5],x[9],x[13])QR(x[2],x[6],x[10],x[14])QR(x[3],x[7],x[11],x[15])QR(x[0],x[5],x[10],x[15])QR(x[1],x[6],x[11],x[12])QR(x[2],x[7],x[8],x[13])QR(x[3],x[4],x[9],x[14])}for(int i=0;i<16;i++)o[i]=x[i]+s[i];}
void duz_chacha(b8 *o,const b8 *m,u n,const b8 *k,const b8 *iv,w32 c){
    w32 s[16]={0x61707865,0x3320646e,0x79622d32,0x6b206574},x[16];for(int i=0;i<8;i++)s[4+i]=oku4(k+4*i);s[12]=c;for(int i=0;i<3;i++)s[13+i]=oku4(iv+4*i);
    while(n>=64){cc(x,s);for(int i=0;i<16;i++)yaz4(o+4*i,oku4(m+4*i)^x[i]);s[12]++;o+=64;m+=64;n-=64;}
    if(n){b8 t[64];cc(x,s);for(int i=0;i<16;i++)yaz4(t+4*i,x[i]);for(u i=0;i<n;i++)o[i]=m[i]^t[i];}}
#define M44 0xfffffffffffULL
#define M42 0x3ffffffffffULL
typedef struct {u h[3],r[3],s[2];} pol;
static void p_ac(pol *p,const b8 *k){u a=oku8(k),b=oku8(k+8);p->r[0]=a&0xffc0fffffff;p->r[1]=(a>>44|b<<20)&0xfffffc0ffff;p->r[2]=(b>>24)&0x00ffffffc0f;p->h[0]=p->h[1]=p->h[2]=0;p->s[0]=oku8(k+16);p->s[1]=oku8(k+24);}
static void p_blok(pol *p,const b8 *m,u n,u ust){
    u h0=p->h[0],h1=p->h[1],h2=p->h[2],r0=p->r[0],r1=p->r[1],r2=p->r[2],s1=r1*20,s2=r2*20;
    while(n>=16){u a=oku8(m),b=oku8(m+8);h0+=a&M44;h1+=(a>>44|b<<20)&M44;h2+=(b>>24)|ust;
        uu d0=(uu)h0*r0+(uu)h1*s2+(uu)h2*s1,d1=(uu)h0*r1+(uu)h1*r0+(uu)h2*s2,d2=(uu)h0*r2+(uu)h1*r1+(uu)h2*r0;
        h0=(u)d0&M44;d1+=(u)(d0>>44);h1=(u)d1&M44;d2+=(u)(d1>>44);h2=(u)d2&M42;h0+=(u)(d2>>42)*5;h1+=h0>>44;h0&=M44;m+=16;n-=16;}
    p->h[0]=h0;p->h[1]=h1;p->h[2]=h2;}
static void p_bit(pol *p,b8 *o){u a=p->h[0],b=p->h[1],c=p->h[2],k;
    for(int i=0;i<2;i++){c+=b>>44;b&=M44;a+=(c>>42)*5;c&=M42;b+=a>>44;a&=M44;}
    u x=a+5,y=b+(x>>44);x&=M44;u z=c+(y>>44);y&=M44;k=0-(z>>42);z&=M42;a^=(a^x)&k;b^=(b^y)&k;c^=(c^z)&k;
    u l=a|b<<44,h=b>>20|c<<24;uu t=(uu)l+p->s[0];yaz8(o,(u)t);yaz8(o+8,h+p->s[1]+(u)(t>>64));}
void duz_poly(b8 *o,const b8 *m,u n,const b8 *k){pol p;p_ac(&p,k);u t=n&~15ULL;p_blok(&p,m,t,1ULL<<40);if(n>t){b8 s[16]={0};memcpy(s,m+t,n-t);s[n-t]=1;p_blok(&p,s,16,0);}p_bit(&p,o);}
static void p_dolgulu(pol *p,const b8 *m,u n){u t=n&~15ULL;p_blok(p,m,t,1ULL<<40);if(n>t){b8 s[16]={0};memcpy(s,m+t,n-t);p_blok(p,s,16,1ULL<<40);}}
void duz_aead(b8 *o,b8 *e,const b8 *m,u n,const b8 *a,u an,const b8 *k,const b8 *iv){
    b8 z[64]={0},l[16];pol p;duz_chacha(z,z,64,k,iv,0);duz_chacha(o,m,n,k,iv,1);p_ac(&p,z);p_dolgulu(&p,a,an);p_dolgulu(&p,o,n);yaz8(l,an);yaz8(l+8,n);p_blok(&p,l,16,1ULL<<40);p_bit(&p,e);}
