/* UEFI PXE Base Code, yalnız IPv4 ve TFTP READ_FILE. */
#include "yayinci.h"
typedef struct Pxe Pxe;
struct Pxe {
 U64 surum;
 Durum (*baslat)(Pxe*,U8);
 Durum (*durdur)(Pxe*);
 Durum (*dhcp)(Pxe*,U8);
 void *kesif;
 Durum (*tftp)(Pxe*,U32,void*,U8,U64*,U64*,void*,U8*,void*,U8);
 void *udp_yaz,*udp_oku,*filtre,*arp,*ayar,*istasyon,*paketler;
 U8 *kip;
};
OFS(Pxe,tftp,40); OFS(Pxe,kip,104);
static Guid pxe_guid={0x03c4e603,0xac28,0x11d3,{0x9a,0x2d,0,0x90,0x27,0x3f,0xc1,0x4d}};

/* runtime/kem_dizi_genis.kem ile aynı, salt okunur ödünç bayt dizileri. */
typedef struct { const U8 *veri; U32 boy,kapasite,adim; } Baytlar;
extern void kem_heap_kur(U64,U64);
extern void *kdl_global_bolge_al(void);
extern int ag_dogrula(void*,Baytlar*,Baytlar*,Baytlar*);
_Bool kdl_metin_esit(const char *a,const char *b){
 while(*a && *a==*b){++a;++b;}
 return *a==*b;
}
_Noreturn void kdl_panik(const char *m){
 (void)m;seri_yaz(L"EFI HATA AG PANIK\r\n");
 for(;;)__asm__ volatile("cli; hlt");
}
/* COFF değişken yığın ayırırken her 4 KiB sayfaya dokunur, RAX boyu korunur. */
__asm__(".globl __chkstk\n__chkstk:\n"
        "push %rcx\n push %rax\n lea 24(%rsp),%rcx\n"
        "1: cmp $4096,%rax\n jb 2f\n sub $4096,%rcx\n test %al,(%rcx)\n"
        "sub $4096,%rax\n jmp 1b\n"
        "2: sub %rax,%rcx\n test %al,(%rcx)\n pop %rax\n pop %rcx\n ret\n");

static Durum ag_al(Servis *bs,void *aygit,void **tampon,U64 *boy,const U8 **elf){
 Pxe *p=0;
 Durum rc=bs->protokol(aygit,&pxe_guid,(void**)&p);
 if(rc||!p||!p->kip)return hata(L"AG PXE",rc);
 int baslatti=!p->kip[0];
 if(baslatti){
  if((rc=p->baslat(p,0)))return hata(L"AG IPv4",rc);
  if((rc=p->dhcp(p,0))){p->durdur(p);return hata(L"AG DHCP",rc);}
 }
 U64 n=128+16773120,blok=1400;
 U8 *paket=0;
 rc=bs->havuz(2,n,(void**)&paket);
 if(!rc){
  seri_yaz(L"KEMGU EFI TFTP BASLA\r\n");
  rc=p->tftp(p,2,paket,0,&n,&blok,sunucu,(U8*)"KEMGU.KGU",0,0);
 }
 if(baslatti)p->durdur(p);
 if(rc||n<128+56+64||n>128+16773120){
  if(paket)bs->birak(paket);
  return hata(L"AG TFTP veya boy",rc);
 }
 seri_yaz(L"KEMGU EFI TFTP BITTI\r\n");
 U8 *alan=0;
 const U64 kapasite=32*1024*1024;
 if((rc=bs->havuz(2,kapasite,(void**)&alan))){bs->birak(paket);return hata(L"AG bellek",rc);}
 kem_heap_kur((U64)alan,(U64)alan+kapasite);
 Baytlar b={paket,128,128,1},k={yayinci,32,32,1},i={paket+128,n-128,n-128,1};
 int red=ag_dogrula(kdl_global_bolge_al(),&b,&k,&i);
 bs->birak(alan);
 if(red){
  bs->birak(paket);
  return hata(red==1?L"AG IMZA":L"AG PAKET",HATA|26);
 }
 seri_yaz(L"KEMGU EFI AG IMZA OK\r\n");
 *tampon=paket;*elf=paket+128+56;*boy=n-128-56;
 return 0;
}
