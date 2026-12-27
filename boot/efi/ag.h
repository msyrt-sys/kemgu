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

static int paket_dogrula(U8 *paket,U64 n){
 Baytlar b={paket,128,128,1},k={yayinci,32,32,1},i={paket+128,n-128,n-128,1};
 return ag_dogrula(kdl_global_bolge_al(),&b,&k,&i);
}

#ifdef KEMGU_PXE_ONBELLEK
/* Yalnız deney imajının önceden ayırdığı, işaretli dosyayı aç.
 * Dosya oluşturma, uzatma veya ham bölüm yazma yok. */
static Dosya *onbellek_ac(Servis *bs){
 void **liste=0;
 U64 adet=0;
 if(bs->tara(2,&fs_guid,0,&adet,&liste))return 0;
 Dosya *dosya=0;
 for(U64 i=0;i<adet;i++){
  Fs *fs=0;
  Dosya *kok=0;
  if(bs->protokol(liste[i],&fs_guid,(void**)&fs)||!fs||fs->kok(fs,&kok))continue;
  Durum rc=kok->ac(kok,&dosya,L"\\K58CACHE.BIN",3,0);
  kok->kapat(kok);
  if(rc){dosya=0;continue;}
  U64 boy=0,n=8;
  U8 im[8];
  if(!dosya->konumla(dosya,~(U64)0)&&!dosya->konum(dosya,&boy)&&boy==16777216&&
     !dosya->konumla(dosya,0)&&!dosya->oku(dosya,&n,im)&&n==8&&
     satir_esit((const char*)im,8,"K58CACHE"))break;
  dosya->kapat(dosya);dosya=0;
 }
 bs->birak(liste);
 return dosya;
}

static int onbellek_oku(Dosya *f,U8 *paket){
 U64 n=128;
 if(f->oku(f,&n,paket)||n!=128)return 0;
 /* Başlık aynı özeti taşısa da gövdeyi yeniden doğrula. */
 for(U32 i=0;i<128;i++)if(paket[i]!=beklenen[i])return 0;
 n=paket_boyu-128;
 if(f->oku(f,&n,paket+128)||n!=paket_boyu-128)return 0;
 return paket_dogrula(paket,paket_boyu)==0;
}

static void onbellek_yaz(Dosya *f,U8 *paket,U64 n){
 U64 yazilan=n;
 if(f->konumla(f,8)||f->yaz(f,&yazilan,paket)||yazilan!=n||f->aktar(f))
  seri_yaz(L"KEMGU EFI ONBELLEK YAZMA HATA\r\n");
 else seri_yaz(L"KEMGU EFI ONBELLEK YAZILDI\r\n");
}
#endif

#ifdef KEMGU_PXE_RAM
extern int ag_ram_dogrula(void*,Baytlar*,Baytlar*,Baytlar*);
static U64 rd_adres,rd_boy;
/* Tek makinede 64 deneme. Silme veya tahliye yok. Değişken kaybolursa
 * önceki kullanımı kanıtlayamayız. Yalnız imzalı ve işaretli A defteri
 * bu kaydı ister. PSK ve sıradan dosyalar firmware'e yazmaz. */
static U8 rd_kimlik[16];
static int rd_yeni;
static void ram_muhur(const U8 *b,U64 n){
 const U8 *id=0;
 for(U64 i=0;i+512<=n;i+=512){
  if(!satir_esit((const char*)b+i,9,"KGDEFTER1")||b[i+10]!=0||
     !satir_esit((const char*)b+i+48,8,"KGRAM73!"))continue;
  if(id)return;
  id=b+i+12;
 }
 if(!id||!s->runtime)return;
 static Guid guid={0x413bd243,0x68cf,0x4c97,{0x87,0xf3,0x58,0x8d,0xe4,0x6a,0xad,0xd5}};
 U8 liste[64*16];
 U64 boy=sizeof(liste);
 U32 tur=0;
 Runtime *rt=s->runtime;
 Durum rc=rt->degisken_oku(L"KemguRamOtp1",&guid,&tur,&boy,liste);
 if(rc==(HATA|14))boy=0;
 else if(rc||tur!=3||boy<16||boy%16||boy>sizeof(liste)-16)return;
 for(U64 i=0;i<boy;i+=16){
  unsigned j=0;
  while(j<16&&liste[i+j]==id[j])j++;
  if(j==16)return;
 }
 kopya(liste+boy,id,16);
 if(rt->degisken_yaz(L"KemguRamOtp1",&guid,3,boy+16,liste))return;
 kopya(rd_kimlik,id,16);
 rd_yeni=1;
}



/* Çekirdek doğrulandıktan sonra aynı PXE oturumunu kullan. Paket
 * tamponu ve geçici doğrulama yığını konuk belleğine devredilmez. */
static void ram_indir(Servis *bs,Pxe *p,U64 surum){
 U64 n=128+16773120,blok=1400;
 U8 *rd=0;
 if(bs->havuz(2,n,(void**)&rd)){seri_yaz(L"RAMDISK RED bellek. Sanal makineye 512 MiB RAM ayirin.\r\n");return;}
 U16 *red=L"RAMDISK RED tftp\r\n";
 if(p->tftp(p,2,rd,0,&n,&blok,sunucu,(U8*)"KEMGU.RD",0,0))goto son;
 red=L"RAMDISK RED boy\r\n";
 if(n<136+512||n>128+16773120)goto son;
 Baytlar b={rd,128,128,1},k={yayinci,32,32,1},i={rd+128,n-128,n-128,1};
 int rc=ag_ram_dogrula(kdl_global_bolge_al(),&b,&k,&i);
 if(rc){red=rc==3?L"RAMDISK RED karma\r\n":L"RAMDISK RED imza\r\n";goto son;}
 if(surum!=KEMGU_PXE_RAM||le(rd+16,8)!=surum){red=L"RAMDISK RED surum\r\n";goto son;}
 U64 boy=le(rd+128,8),adres=0xffffffff;
 if(boy<1024||boy>134217728||boy%512||n-136>boy)goto son;
 /* AllocateMaxAddress, EfiLoaderData: ayırıcı bu sayfaları geri almaz. */
 if(bs->sayfa(1,2,(boy+4095)/4096,&adres)){red=L"RAMDISK RED bellek. Sanal makineye 512 MiB RAM ayirin.\r\n";goto son;}
 kopya((void*)adres,rd+136,n-136);
 sifir((void*)(adres+n-136),boy-(n-136));
 ram_muhur((const U8*)adres,boy);
 rd_adres=adres;rd_boy=boy;red=0;
son:
 if(red)seri_yaz(red);
 bs->birak(rd);
}
#endif

static Durum ag_indir(Servis *bs,void *aygit,U8 *paket,U64 *n){
 Pxe *p=0;
 Durum rc=bs->protokol(aygit,&pxe_guid,(void**)&p);
 if(rc||!p||!p->kip)return hata(L"AG PXE",rc);
 int baslatti=!p->kip[0];
 if(baslatti){
  if((rc=p->baslat(p,0)))return hata(L"AG IPv4",rc);
  if((rc=p->dhcp(p,0))){p->durdur(p);return hata(L"AG DHCP",rc);}
 }
 U64 blok=1400;
 seri_yaz(L"KEMGU EFI TFTP BASLA\r\n");
 rc=p->tftp(p,2,paket,0,n,&blok,sunucu,(U8*)"KEMGU.KGU",0,0);
 if(rc||*n<128+56+64||*n>128+16773120){
  if(baslatti)p->durdur(p);
  return hata(L"AG TFTP veya boy",rc);
 }
 seri_yaz(L"KEMGU EFI TFTP BITTI\r\n");
 int red=paket_dogrula(paket,*n);
#ifdef KEMGU_PXE_RAM
 if(!red)ram_indir(bs,p,le(paket+16,8));
#endif
 if(baslatti)p->durdur(p);
 /* OVMF konsolu seri uca da bağlı olabilir. Önek ile açıklama arasına
  * ikinci bir önek girmemesi için tüm satırı tek seferde gönder. */
 if(red==1){
  gorunur(L"EFI HATA AG IMZA. EFI ve KGU dosyalarini ayni guvenilir paketten yenileyin.\r\n");
  return HATA|26;
 }
 if(red)return hata(L"AG PAKET",HATA|26);
#ifdef KEMGU_PXE_ONBELLEK
 for(U32 i=0;i<128;i++)if(paket[i]!=beklenen[i])return hata(L"AG SURUM",HATA|26);
#endif
 return 0;
}

static Durum ag_al(Servis *bs,void *aygit,void **tampon,U64 *boy,const U8 **elf){
 U64 n=128+16773120;
 U8 *paket=0,*alan=0;
 const U64 kapasite=32*1024*1024;
 Durum rc=bs->havuz(2,n,(void**)&paket);
 if(rc)return hata(L"AG bellek",rc);
 if((rc=bs->havuz(2,kapasite,(void**)&alan))){bs->birak(paket);return hata(L"AG bellek",rc);}
 kem_heap_kur((U64)alan,(U64)alan+kapasite);
#ifdef KEMGU_PXE_ONBELLEK
 Dosya *f=onbellek_ac(bs);
 if(f&&onbellek_oku(f,paket)){
  n=paket_boyu;
  seri_yaz(L"KEMGU EFI ONBELLEK ISABET\r\n");
 }else{
  rc=ag_indir(bs,aygit,paket,&n);
  if(!rc&&f)onbellek_yaz(f,paket,n);
 }
 if(f)f->kapat(f);
#else
 rc=ag_indir(bs,aygit,paket,&n);
#endif
 bs->birak(alan);
 if(rc){bs->birak(paket);return rc;}
 seri_yaz(L"KEMGU EFI AG IMZA OK\r\n");
 *tampon=paket;*elf=paket+128+56;*boy=n-128-56;
 return 0;
}
