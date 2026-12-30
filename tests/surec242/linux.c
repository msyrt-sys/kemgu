// Dalga 210'un çağrı, clone ve saat tanımları linux242.py ile başa eklenir.
#ifdef __aarch64__
enum { OKU=63, BORU=59, KLON=220 };
#else
enum { OKU=0, BORU=293, KLON=56 };
#endif
#ifdef BUYUK
// .yuk verisini derlemeden önce Python hazırlar.
asm(".section .yuk,\"a\"\n.balign 4096\n.global veri\nveri:\n.incbin \"yuk\"\n.text");
extern volatile const unsigned char veri[];
void _start(void) {
    for (int i=0;i<240;i++)
        if (veri[4096*i]!=i+1 || veri[4096*i+4095]!=255-i) cagri(CIK,9,0,0);
    cagri(CIK,0,0,0);
    __builtin_unreachable();
}
#else
static const char *argv[]={"/bos",0};
void cocuk(void) {
    cagri(CALISTIR,(long)argv[0],(long)argv,(long)(argv+1));
    cagri(CIK,127,0,0);
    __builtin_unreachable();
}
static int tur(void) {
    int durum=-1;
    long pid=baslat(yigin+sizeof yigin);
    return pid>0 && cagri(BEKLE,pid,(long)&durum,0)==pid && durum==0;
}
static int bayt(int oku, int yaz, int i, int es) {
    unsigned char b=i;
    if (!es && cagri(YAZ,yaz,(long)&b,1)!=1) return 0;
    b=255;
    if (cagri(OKU,oku,(long)&b,1)!=1 || b!=i) return 0;
    return !es || cagri(YAZ,yaz,(long)&b,1)==1;
}
#ifndef __aarch64__
__attribute__((force_align_arg_pointer))
#endif
void _start(void) {
    int a[2], b[2], durum=-1;
    unsigned long bas;
    for (int j=0;j<2;j++) {
        if (j) argv[0]="/mb";
        if (!tur()) goto hata;
        bas=saat();
        for (int i=0;i<(j?2:8);i++) if (!tur()) goto hata;
        if (saat()<=bas) goto hata;
    }
    bas=saat();
    for (int i=0;i<512;i++) if (cagri(999,0,0,0)!=-38) goto hata;
    if (saat()<=bas) goto hata;
    if (cagri(BORU,(long)a,0,0) || cagri(BORU,(long)b,0,0)) goto hata;
    long pid=cagri(KLON,17,0,0);
    if (pid<0) goto hata;
    if (!pid) {
        for (int i=0;i<=64;i++) if (!bayt(a[0],b[1],i,1)) goto hata;
        char son;
        if (cagri(OKU,a[0],(long)&son,1)!=1) goto hata;
        cagri(CIK,0,0,0);
    }
    if (!bayt(b[0],a[1],0,0)) goto hata;
    bas=saat();
    for (int i=1;i<=64;i++) if (!bayt(b[0],a[1],i,0)) goto hata;
    if (saat()<=bas || cagri(YAZ,a[1],(long)"!",1)!=1 ||
        cagri(BEKLE,pid,(long)&durum,0)!=pid || durum) goto hata;
    cagri(YAZ,1,(long)"OK242\n",6);
    for (;;) {}
hata:
    cagri(YAZ,1,(long)"HATA242\n",8);
    for (;;) {}
}
#endif
