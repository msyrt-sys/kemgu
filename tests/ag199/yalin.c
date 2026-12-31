// QEMU virt, tek vCPU. Yalnız sabit slirp geçidi ve koşumun yerel TCP portu.
// Kayıpsız yolun tavanı için doğrudan DMA alanında veri, tek bağlantı, yoklama.
#include <stdint.h>
typedef uint8_t u8;
typedef uint16_t u16;
typedef uint32_t u32;
typedef uint64_t u64;

__asm__(".section .text.start,\"ax\"\n.global _start\n_start: nop\n"
        "ldr x0, =0x41000000\nmov sp, x0\nbl basla\nb .\n.previous");
static volatile u32 *kart;
#define Y(a) kart[(a)/4]
#define N 256
struct tanim { u64 adres; u32 boy; u16 bayrak, sonraki; };
struct kuyruk {
    struct tanim d[N];
    u16 bayrak, son, sira[N], olay;
    _Alignas(4) volatile u16 kesme;
    volatile u16 iade;
    volatile struct { u32 id, boy; } gelen[N];
};
static struct kuyruk rx, tx;
static u8 al[N][2048], yaz[N][2048];
static u16 okunan;
static u32 sira=100, onay, pencere, karsi;
static int yanit=-1;
static u32 hedef, gelen;
static void bariyer(void) { __asm__ volatile("dsb sy" ::: "memory"); }
static u64 saat(void) {
    u64 x;
    __asm__ volatile("isb; mrs %0,cntvct_el0" : "=r"(x) :: "memory");
    return x;
}
static void bas(u64 n) {
    if (n>=10) bas(n/10);
    *(volatile u32 *)0x9000000='0'+n%10;
}
static void satir(u64 n) { bas(n); *(volatile u32 *)0x9000000=10; }
#define denetle(x) dogru_mu(x,__LINE__)
static void dogru_mu(int dogru,int sat) { if (!dogru) { satir(sat); satir(999); for (;;) {} } }
static void kur(struct kuyruk *q,int gonder) {
    Y(48)=gonder;
    denetle(Y(52)>=N);
    Y(56)=N;
    for (int i=0;i<N;i++) {
        q->d[i]=(struct tanim){(u64)(gonder?yaz[i]:al[i]),2048,gonder?0:2,0};
        q->sira[i]=i;
    }
    q->son=gonder?0:N;
    q->bayrak=1;
    bariyer();
    Y(128)=(u64)q; Y(132)=0;
    Y(144)=(u64)&q->bayrak; Y(148)=0;
    Y(160)=(u64)&q->kesme; Y(164)=0;
    Y(68)=1;
}
static void koy(u8 *p,u32 v) { p[0]=v>>8; p[1]=v; }
static void koy32(u8 *p,u32 v) { koy(p,v>>16); koy(p+2,v); }
static u32 oku(u8 *p) { return 256*p[0]+p[1]; }
static u32 oku32(u8 *p) { return oku(p)*65536+oku(p+2); }
static u16 toplam(u8 *p,int n,u32 t) {
    for (;n>=2;n-=2,p+=2) t+=oku(p);
    if (n) t+=256*p[0];
    while (t>>16) t=(t&65535)+(t>>16);
    return ~t;
}
static void bildir(void) { bariyer(); Y(80)=1; }
static void girdi(void) {
    u16 son=rx.iade;
    if (okunan==son) return;
    bariyer();
    while (okunan!=son) {
        int i=okunan++%N;
        u32 id=rx.gelen[i].id, boy=rx.gelen[i].boy;
        denetle(id<N && boy<=2048 && boy>=26);
        u8 *p=al[id]+12;
        if (boy>=66 && oku(p+12)==2048 && p[23]==6 && oku(p+34)==PORT && oku(p+36)==49153) {
            u8 *t=p+34;
            int h=(t[12]>>4)*4, n=oku(p+16)-20-h;
            denetle(!(t[13]&4) && n>=0 && h>=20 && 46+h+n<=(int)boy);
            onay=oku32(t+8); pencere=oku(t+14);
            if (t[13]&2) karsi=oku32(t+4)+1;
            if (n) {
                denetle(oku32(t+4)==karsi);
                if (hedef) {
                    denetle(gelen+n<=hedef);
                    for (int j=0;j<n;j++,gelen++)
                        denetle(t[h+j]==(u8)(gelen+gelen/239));
                } else {
                    denetle(n==1);
                    yanit=t[h];
                }
                karsi+=n;
            }
        }
        rx.sira[rx.son%N]=id;
        bariyer(); rx.son++;
    }
    bariyer(); Y(80)=0;
}
static void gonder(int fl,int n,int deger) {
    int id=tx.son%N;
    u8 *p=yaz[id]+12,*ip=p+14,*t=ip+20;
    int h=fl==2?24:20;
    koy(p,0x5255); koy32(p+2,0x0a000202);
    koy(p+6,0x5254); koy32(p+8,0x00123456); koy(p+12,2048);
    for (int i=0;i<40;i++) ip[i]=0;
    ip[0]=69; koy(ip+2,20+h+n); ip[8]=64; ip[9]=6;
    koy32(ip+12,0x0a00020f); koy32(ip+16,0x0a000202);
    koy(ip+10,0); koy(ip+10,toplam(ip,20,0));
    koy(t,49153); koy(t+2,PORT); koy32(t+4,sira); koy32(t+8,karsi);
    t[12]=h*4; t[13]=fl; koy(t+14,65535);
    if (fl==2) koy32(t+20,0x020405b4);
    for (int i=0;i<n;i++) t[h+i]=i+deger;
    koy(t+16,0); koy(t+16,toplam(t,h+n,6+h+n+oku(ip+12)+oku(ip+14)+oku(ip+16)+oku(ip+18)));
    tx.d[id].boy=46+h+n;
    sira+=n+(fl==2);
    bariyer(); tx.son++;
}
static void aktar(int n,int bekle) {
    u64 baslangic=saat();
    yanit=-1;
    for (int i=0;i<n;) {
        if (saat()-baslangic>2000000000) { satir(i); satir(sira); satir(onay); satir(pencere); denetle(0); }
        int grup=0;
        while (i<n && grup<32 && (u16)(tx.son-tx.iade)<N) {
            int m=n-i>1460?1460:n-i;
            if (sira-onay+m>pencere) break;
            bariyer();
            gonder(24,m,n==1?bekle:i);
            grup++; i+=m;
        }
        if (grup) bildir();
        girdi();
    }
    while (yanit<0 || tx.son!=tx.iade) {
        if (saat()-baslangic>2000000000) { satir(n); satir(sira); satir(onay); satir(pencere); denetle(0); }
        girdi();
    }
    bariyer();
    denetle(yanit==bekle);
}
#if TERS
static u64 indir(u32 boy) {
    hedef=boy; gelen=0;
    u64 baslangic=saat();
    gonder(24,1,42); bildir();
    while (gelen<hedef) {
        u32 once=gelen;
        girdi();
        if (gelen!=once && gelen<hedef) {
            denetle((u16)(tx.son-tx.iade)<N);
            bariyer(); gonder(16,0,0); bildir();
        }
    }
    u64 sure=saat()-baslangic;
    denetle((u16)(tx.son-tx.iade)<N);
    bariyer(); gonder(24,1,255); bildir();
    while (tx.son!=tx.iade) girdi();
    bariyer();
    return sure;
}
#endif
void basla(void) {
    // Python: 0x0a000000 + (32-2)*512, ikinci aygıt blok.
    kart=(volatile u32 *)0x0a003c00;
    if (Y(8)!=1) kart=(volatile u32 *)0x0a003e00;
    denetle(Y(8)==1 && Y(4)==2);
    Y(112)=0; while (Y(112)) {}
    Y(112)=1; Y(112)=3; Y(20)=0; satir(Y(16));
    Y(36)=1; Y(32)=1; Y(36)=0; Y(32)=32;
    Y(112)=11; denetle(Y(112)&8);
    kur(&rx,0); kur(&tx,1); Y(112)=15; Y(80)=0;
    // ARP isteği slirp'in yerel adres kaydını kurar.
    u8 *p=yaz[0]+12;
    for (int i=0;i<6;i++) p[i]=255;
    koy(p+6,0x5254); koy32(p+8,0x00123456); koy(p+12,2054);
    koy32(p+14,0x00010800); koy32(p+18,0x06040001);
    koy(p+22,0x5254); koy32(p+24,0x00123456);
    koy32(p+28,0x0a00020f); koy32(p+38,0x0a000202);
    tx.d[0].boy=72; bariyer(); tx.son=1; bildir();
    while (!rx.iade) {}
    girdi();
    gonder(2,0,0); bildir();
    while (!karsi) girdi();
    for (int i=0;i<17;i++) aktar(1,i);
    u64 hz;
    __asm__ volatile("mrs %0,cntfrq_el0":"=r"(hz));
    satir(hz);
#if TERS
    u64 kisa=indir(32768);
    u64 uzun=indir(4194304);
    satir(kisa); satir(uzun);
#else
    u64 b=saat(); aktar(32768,255); u64 orta=saat();
    aktar(4194304,255); u64 son=saat();
    satir(orta-b); satir(son-orta);
#endif
    gonder(17,0,0); bildir();
    *(volatile u32 *)0x9000000='!';
    for (;;) {}
}
