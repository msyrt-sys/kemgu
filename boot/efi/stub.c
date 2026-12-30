/* Freestanding EFI köprüsü: dosya yükle, firmware verisini taşı, devret.
 * Politika/ayırıcı/ACPI ayrıştırma/çizim KEMGU tarafındadır. */
#include "uefi.h"
#include "menu_font.h"
static Sistem *s;
static const U64 HATA = 1ULL<<63;
static Guid yuklu_guid={0x5b1b31a1,0x9562,0x11d2,{0x8e,0x3f,0,0xa0,0xc9,0x69,0x72,0x3b}};
/* UEFI 2.10 §10: UUID bytes_le = 916e57093f6dd2118e3900a0c969723b. */
static Guid yol_guid={0x09576e91,0x6d3f,0x11d2,{0x8e,0x39,0,0xa0,0xc9,0x69,0x72,0x3b}};
static Guid fs_guid={0x964e5b22,0x6459,0x11d2,{0x8e,0x39,0,0xa0,0xc9,0x69,0x72,0x3b}};
static Guid gop_guid={0x9042a9de,0x23dc,0x4a38,{0x96,0xfb,0x7a,0xde,0xd0,0x80,0x51,0x6a}};
static Guid disk_guid={0xce345171,0xba0b,0x11d2,{0x8e,0x4f,0,0xa0,0xc9,0x69,0x72,0x3b}};
static Guid blok_guid={0x964e5b21,0x6459,0x11d2,{0x8e,0x39,0,0xa0,0xc9,0x69,0x72,0x3b}};
static Guid global_guid={0x8be4df61,0x93ca,0x11d2,{0xaa,0x0d,0,0xe0,0x98,0x03,0x2b,0x8c}};
static U16 kurulum_yolu[]=L"\\EFI\\KEMGU\\KEMGU.EFI";
#ifdef KEMGU_AG_ACILIS
extern const U8 kemgu_ag_elf[],kemgu_ag_elf_son[];
#endif
#ifdef KEMGU_AG_KURULUM
extern const U8 kemgu_ag_kur[],kemgu_ag_kur_son[];
#endif
static void sifir(void *p,U64 n){U8 *b=p;while(n--)*b++=0;}
static void kopya(void *p,const void *q,U64 n){U8 *b=p;const U8 *a=q;while(n--)*b++=*a++;}
static U64 le(const U8 *p,unsigned n){U64 v=0;for(unsigned i=0;i<n;i++)v|=(U64)p[i]<<(8*i);return v;}
static int saglama(const U8 *p,U64 n){U8 v=0;while(n--)v+=*p++;return v==0;}
#if defined(__aarch64__)
static void seri_kur(U16 p,U32 hiz){(void)p;(void)hiz;}
static void seri_yaz(const U16 *m){if(s->cikti)s->cikti->yaz(s->cikti,(U16*)m);}
static void gorunur(U16 *m){seri_yaz(m);}
enum { ELF_MAKINE=183, ELF_ALT=0x40000000, ELF_UST=0x48000000 };
#else
static U16 seri_port;
static U8 port_oku(U16 p){U8 c;__asm__ volatile("inb %1,%0":"=a"(c):"Nd"(p));return c;}
static void port_yaz(U16 p,U8 c){__asm__ volatile("outb %0,%1"::"a"(c),"Nd"(p));}
static void seri_kur(U16 p,U32 hiz){
 U8 eski=port_oku(p+7);
 port_yaz(p+7,0x5a);U8 a=port_oku(p+7);
 port_yaz(p+7,0xa5);U8 b=port_oku(p+7);
 port_yaz(p+7,eski);seri_port=0;
 if(a!=0x5a||b!=0xa5)return;
 U32 bolen=115200/hiz;
 port_yaz(p+3,3);port_yaz(p+1,0);port_yaz(p+3,0x83);
 port_yaz(p,(U8)bolen);port_yaz(p+1,(U8)(bolen>>8));
 port_yaz(p+3,3);port_yaz(p+2,7);port_yaz(p+4,3);
 seri_port=p;
}
static void seri_yaz(const U16 *m){
 if(!seri_port)return;
 while(*m){
  unsigned n=100000;
  while(n&&!(port_oku(seri_port+5)&0x20))--n;
  if(!n)return;
  port_yaz(seri_port,(U8)*m++);
 }
}
static void gorunur(U16 *m){seri_yaz(m);if(s->cikti)s->cikti->yaz(s->cikti,m);}
enum { ELF_MAKINE=62, ELF_ALT=0x100000, ELF_UST=0x40000000 };
#endif
static Durum hata(U16 *m,Durum rc){gorunur(L"EFI HATA ");gorunur(m);gorunur(L"\r\n");return rc?rc:HATA|1;}
static void hex(U16 *ad,U64 v){U16 b[19];const U16 *d=L"0123456789abcdef";for(unsigned i=0;i<16;i++)b[i]=d[(v>>((15-i)*4))&15];b[16]='\r';b[17]='\n';b[18]=0;gorunur(ad);gorunur(b);}
/* Eksik dosya olağan açılıştır. Tanı anahtarları yalnız tam satır olarak tanınır. */
static U32 ondalik(const char *b,U64 n,const char *anahtar){
 U64 i=0;while(anahtar[i]&&i<n&&b[i]==anahtar[i])++i;
 if(anahtar[i]||i==n)return 0;
 U32 v=0;
 while(i<n){if(b[i]<'0'||b[i]>'9'||v>11520)return 0;v=v*10+(U32)(b[i++]-'0');}
 return v;
}
/* KIP1 bit sözleşmesi. Her satır bir sürücüyü kapatır. */
static U64 surucu_kapali(const char *b,U64 n){
 static const char *const ad[]={"xhci","nvme","ahci","hda","ac97","sol","smp","ecm",
                                "e1000","e1000e","igb","virtio-net","rtl8139","i219"};
 const char *anahtar="surucu_kapali=";U64 i=0;
 while(i<n&&anahtar[i]&&anahtar[i]==b[i])++i;
 if(anahtar[i]||i==n)return 0;
 for(U64 k=0;k<sizeof(ad)/sizeof(*ad);k++){
  U64 j=0;while(i+j<n&&ad[k][j]&&ad[k][j]==b[i+j])++j;
  if(i+j==n&&!ad[k][j])return 1ULL<<k;
 }
 return 0;
}
static int satir_esit(const char *b,U64 n,const char *metin){
 U64 i=0;while(i<n&&metin[i]&&metin[i]==b[i])++i;
 return i==n&&!metin[i];
}
enum { YUVA_KAPALI, YUVA_A, YUVA_B, YUVA_OTOMATIK };
static void acilis_ayar(Dosya *kok,U64 *etkin,U64 *istisna,U16 *port,U32 *hiz,U64 *menu,U64 *kara,U32 *yuva) {
 Dosya *f=0;
 if(kok->ac(kok,&f,L"\\EFI\\KEMGU\\AYAR.TXT",1,0)&&
    kok->ac(kok,&f,L"\\KEMGU\\AYAR.TXT",1,0))return;
 char b[257];U64 n=sizeof(b);
 Durum rc=f->oku(f,&n,b);f->kapat(f);
 if(rc||n>=sizeof(b))return;
 for(U64 i=0;i<n;){
  U64 son=i;while(son<n&&b[son]!='\n')++son;
  U64 boy=son-i;if(boy&&b[i+boy-1]=='\r')--boy;
  const char *ac="tani=1",*test="tani_istisna=";U64 j=0;
  while(j<boy&&ac[j]&&b[i+j]==ac[j])++j;
  if(j==6&&boy==6)*etkin=1;
  if(ondalik(b+i,boy,"acilis_menu=")==1)*menu=1;
  if(satir_esit(b+i,boy,"cekirdek_yuvasi=A"))*yuva=YUVA_A;
  if(satir_esit(b+i,boy,"cekirdek_yuvasi=B"))*yuva=YUVA_B;
  if(satir_esit(b+i,boy,"cekirdek_yuvasi=otomatik"))*yuva=YUVA_OTOMATIK;
  *kara|=surucu_kapali(b+i,boy);
  j=0;while(j<boy&&test[j]&&b[i+j]==test[j])++j;
  if(j==13&&boy==14&&b[i+j]>='1'&&b[i+j]<='4')*istisna=(U64)(b[i+j]-'0');
  U32 p=ondalik(b+i,boy,"seri_port="),h=ondalik(b+i,boy,"seri_hiz=");
  if(p==0x3f8||p==0x2f8||p==0x3e8||p==0x2e8)*port=(U16)p;
  if(h>=50&&h<=115200&&115200%h==0)*hiz=h;
  i=son+1;
 }
}
static U32 menu_renk(U32 bicim,U32 renk){
 return bicim==1?renk:((renk&255)<<16)|(renk&0xff00)|(renk>>16);
}
static void menu_satir(volatile U32 *fb,U32 adim,U32 x,U32 y,const char *metin,U32 on){
 for(;*metin;++metin,x+=8){
  const U8 *glif=menu_font[(U8)*metin];
  for(U32 r=0;r<16;r++)for(U32 k=0;k<8;k++)
   if(glif[r]&(128U>>k))fb[(y+r)*adim+x+k]=on;
 }
}
/* Tek baytlık tercih yalnız açılış ESP'sinde. Eksik kayıt otomatiğe döner. */
#if !defined(__aarch64__)
/* UEFI PCI I/O protokolünün kullandığımız başlangıç alanları. BAR sınırını
 * ve erişim türünü firmware denetler. Menü yalnız BAR0'ı kullanır. */
typedef struct Pci Pci;
typedef Durum (*PciBayt)(Pci*,U32,U8,U64,U64,void*);
typedef Durum (*PciAyar)(Pci*,U32,U32,U64,void*);
struct Pci {
 void *bellek_bekle,*port_bekle;
 PciBayt bellek_oku,bellek_yaz,port_oku,port_yaz;
 PciAyar oku,yaz;
};
_Static_assert(offsetof(Pci,oku)==6*sizeof(void*),"PCI IO");
typedef struct {
 Pci *p;
 PciBayt oku,yaz;
 U16 komut;
 U8 lcr;
} MenuSol;

static void sol_birak(MenuSol *a){
 if(!a->p)return;
 a->yaz(a->p,0,0,3,1,&a->lcr);
 a->p->yaz(a->p,1,4,1,&a->komut);
 a->p=0;
}
static int sol_dene(MenuSol *a,Pci *p){
 U32 h[5];
 if(p->oku(p,2,0,5,h))return 0;
 U32 sinif=h[2]>>8,bar=h[4];
 int intel=h[0]==0xa13d8086||h[0]==0x06e38086||h[0]==0x02e38086;
 if(sinif!=0x070002&&!(intel&&sinif==0x070000))return 0;
 if(!bar||bar==0xffffffffU)return 0;
 if(bar&1){
  if(!(bar&~3U))return 0;
  a->oku=p->port_oku;a->yaz=p->port_yaz;
 }else{
  if(!(bar&~15U))return 0;
  a->oku=p->bellek_oku;a->yaz=p->bellek_yaz;
 }
 a->komut=(U16)h[1];
 U16 komut=a->komut|((bar&1)?1:2);
 if(komut!=a->komut&&p->yaz(p,1,4,1,&komut))return 0;
 U8 durum,kip=3;
 if(a->oku(p,0,0,5,1,&durum)||durum==255||a->oku(p,0,0,3,1,&a->lcr)||
    a->yaz(p,0,0,3,1,&kip)){
  p->yaz(p,1,4,1,&a->komut);
  return 0;
 }
 a->p=p;
 return 1;
}
static void sol_bul(MenuSol *a,Servis *bs){
 Guid guid={0x4cf5b200,0x68b8,0x4ca5,{0x9e,0xec,0xb2,0x3e,0x3f,0x50,0x02,0x9a}};
 U64 n=0;void **liste=0;
 if(bs->tara(2,&guid,0,&n,&liste))return;
 for(U64 i=0;i<n;i++){
  Pci *p=0;
  if(!bs->protokol(liste[i],&guid,(void**)&p)&&p&&sol_dene(a,p))break;
 }
 bs->birak(liste);
}
static void sol_yaz(MenuSol *a,const U16 *m){
 if(!a->p)return;
 while(*m){
  U8 durum,c=(U8)*m++;
  unsigned n=2048;
  do{
   if(!n--||a->oku(a->p,0,0,5,1,&durum)||durum==255)return;
  }while(!(durum&32));
  if(a->yaz(a->p,0,0,0,1,&c))return;
 }
}
static U16 sol_tus(MenuSol *a){
 U8 durum,c;
 if(a->oku(a->p,0,0,5,1,&durum)||!(durum&1)||durum==255)return 0;
 if(a->oku(a->p,0,0,0,1,&c)||(durum&30))return 0;
 return c;
}

/* OVMF seri terminali de ConIn'e katabilir. PCI seri kapalıyken
 * birleştirilmiş girdiden aynı tuşun yeniden gelmesini önle. */
static U64 menu_klavye(Servis *bs,Girdi **g,U64 sinir){
 Guid guid={0x387477c1,0x69c7,0x11d2,{0x8e,0x39,0,0xa0,0xc9,0x69,0x72,0x3b}};
 U64 n=0,adet=0;void **liste=0;int seri=0;
 if(bs->tara(2,&guid,0,&n,&liste))return 0;
 for(U64 i=0;i<n;i++){
  const U8 *yol=0;Girdi *aygit=0;
  if(bs->protokol(liste[i],&yol_guid,(void**)&yol)||!yol)continue;
  for(U64 j=0;j<=4092;){
   const U8 *p=yol+j;U64 boy=le(p+2,2);
   if(boy<4||boy>4096-j)break;
   if(p[0]==3&&p[1]==14){seri=1;break;}
   if(p[0]==0x7f){
    if(p[1]==0xff&&j&&adet<sinir&&!bs->protokol(liste[i],&guid,(void**)&aygit)
       &&aygit&&aygit->bekle)g[adet++]=aygit;
    break;
   }
   j+=boy;
  }
 }
 bs->birak(liste);
 if(!seri&&s->girdi&&s->girdi->bekle){g[0]=s->girdi;return 1;}
 return adet;
}

static U8 konsol;
static U16 *konsol_yol=L"\\EFI\\KEMGU\\SERI.CFG";
static void konsol_oku(Dosya *kok){
 Dosya *f=0;U8 b[2];U64 n=sizeof(b);
 if(kok->ac(kok,&f,konsol_yol,1,0))return;
 if(!f->oku(f,&n,b)&&n==1&&b[0]>='0'&&b[0]<='3')konsol=b[0]-'0';
 f->kapat(f);
}
static int konsol_yaz(Dosya *kok){
 Dosya *f=0;U8 b='0'+konsol;U64 n=1;
 if(kok->ac(kok,&f,konsol_yol,0x8000000000000003ULL,0))return 0;
 /* EFI oluşturma kipi uzun, bozuk bir dosyayı kendiliğinden kısaltmaz. */
 U8 eski[2];U64 boy=sizeof(eski);
 if(f->oku(f,&boy,eski)||boy>1||f->konumla(f,0)){f->kapat(f);return 0;}
 Durum rc=f->yaz(f,&n,&b);
 if(!rc&&n==1)rc=f->aktar(f);
 return !f->kapat(f)&&!rc&&n==1;
}
static const char *const konsol_ad[]={"5 SERI KONSOL OTOMATIK","5 SERI KONSOL COM1",
                                      "5 SERI KONSOL PCI SERI","5 SERI KONSOL KAPALI"};
#endif
static int menu_gop(void){
 Gop *g=0;
 if(s->servis->bul(&gop_guid,0,(void**)&g)||!g||!g->kip||!g->kip->bilgi)return 0;
 KipBilgi *k=g->kip->bilgi;
 U64 adim=k->satir;
 if(k->bicim>1||!g->kip->fb||g->kip->fb%4||k->gen<320||k->gen>8192||
    k->yuk<200||k->yuk>8192||adim<k->gen||adim>g->kip->fb_boy/(4*k->yuk))return 0;
 volatile U32 *fb=(volatile U32*)g->kip->fb;
 U32 arka=menu_renk(k->bicim,0x17283b),on=menu_renk(k->bicim,0xe6eef5);
 U32 sec=menu_renk(k->bicim,0x29445d);
 for(U32 y=0;y<k->yuk;y++)for(U32 x=0;x<k->gen;x++)fb[y*adim+x]=arka;
 for(U32 y=64;y<88;y++)for(U32 x=28;x<274;x++)fb[y*adim+x]=sec;
 menu_satir(fb,k->satir,36,26,"KEMGU ACILIS MENUSU",on);
 menu_satir(fb,k->satir,36,68,"1 NORMAL",on);
 menu_satir(fb,k->satir,36,96,"2 GUVENLI KIP",on);
 menu_satir(fb,k->satir,36,124,"3 AYRINTILI GUNLUK",on);
 menu_satir(fb,k->satir,36,152,"4 BELLEK TESTI",on);
#if !defined(__aarch64__)
 menu_satir(fb,k->satir,36,180,konsol_ad[konsol],on);
#endif
 return 1;
}

/* EFI zamanlayıcısı 100 ns birimindedir. Hatalı tuş süreyi baştan başlatmaz. */
/* Yalnız firmware'in bu deneme için ayırdığı belleği yazar. */
static U64 bellek_sina(Servis *bs){
 U64 n=32768;volatile U64 *p=0;void *tampon=0;
 if(bs->havuz(2,n*sizeof(*p),&tampon))return 3;
 p=tampon;U64 sonuc=1;
 for(U64 desen=0;desen<2&&sonuc==1;desen++){
  U64 maske=desen?0x5555555555555555ULL:0xaaaaaaaaaaaaaaaaULL;
  for(U64 i=0;i<n;i++)p[i]=maske^i;
  for(U64 i=0;i<n;i++)if(p[i]!=(maske^i)){sonuc=2;break;}
 }
 bs->birak(tampon);
 return sonuc;
}
/* İsteğe bağlı menüyü normal açılışın çağrılarına açma. */
__attribute__((cold,noinline))
static U64 acilis_menu(U64 *bellek,Dosya *kok,U64 kara){
#if !defined(__aarch64__)
 U8 once=konsol;
#else
 (void)kok;(void)kara;
#endif
 Servis *bs=s->servis;Girdi *g[8]={s->girdi};void *sure=0;
 if(bs->olay_yeni(0x80000000U,0,0,0,&sure))return 0;
 if(bs->sayac(sure,2,30000000)){bs->olay_kapat(sure);return 0;}
 void *olaylar[10]={sure};U64 secim=0,no,adet=1;
 U64 klavye=g[0]&&g[0]->bekle?1:0;
#if !defined(__aarch64__)
 MenuSol sol={0};void *yokla=0;
 if(!(kara&32)&&(konsol==0||konsol==2))sol_bul(&sol,bs);
 if(sol.p){
  /* Seri alıcıyı 10 ms'de bir yokla. Üç saniye sınırı ayrı olayda. */
  if(bs->olay_yeni(0x80000000U,0,0,0,&yokla)||bs->sayac(yokla,1,100000)){
   sol_birak(&sol);
  }
 }
 if(!sol.p)klavye=menu_klavye(bs,g,8);
#endif
 for(U64 i=0;i<klavye;i++)olaylar[adet++]=g[i]->bekle;
#if !defined(__aarch64__)
 if(sol.p)olaylar[adet++]=yokla;
#endif
 U16 *metin=L"\r\nKEMGU ACILIS MENUSU\r\n1 Normal\r\n2 Guvenli kip\r\n3 Ayrintili gunluk\r\n4 Bellek testi\r\n";
 if(menu_gop())seri_yaz(metin);else gorunur(metin);
#if !defined(__aarch64__)
 U16 *secenek=L"5 Seri konsol (otomatik / COM1 / PCI seri / kapali)\r\n";
 seri_yaz(secenek);sol_yaz(&sol,metin);sol_yaz(&sol,secenek);
#endif
 while(adet>1&&!bs->olay_bekle(adet,olaylar,&no)&&no){
  Tus tus={0};
#if !defined(__aarch64__)
  if(no>klavye)tus.karakter=sol_tus(&sol);
#endif
  if(no<=klavye&&g[no-1]->oku(g[no-1],&tus))continue;
#if !defined(__aarch64__)
  if(tus.karakter=='5'){
   konsol=(konsol+1)%4;
   menu_gop();
   const char *ad=konsol_ad[konsol];
   U16 satir[32];unsigned i=0;
   while(*ad)satir[i++]=(U8)*ad++;
   satir[i++]='\r';satir[i++]='\n';satir[i]=0;
   seri_yaz(satir);sol_yaz(&sol,satir);
   bs->sayac(sure,2,30000000);
   continue;
  }
#endif
  if(tus.karakter=='1' ||tus.karakter==13)break;
  if(tus.karakter=='2'){secim=1;break;}
  if(tus.karakter=='3'){secim=2;break;}
  if(tus.karakter=='4'){*bellek=bellek_sina(bs);break;}
 }
 bs->olay_kapat(sure);
#if !defined(__aarch64__)
 if(yokla)bs->olay_kapat(yokla);
 sol_yaz(&sol,secim==1?L"KEMGU EFI KIP GUVENLI\r\n":
              secim==2?L"KEMGU EFI KIP AYRINTILI\r\n":L"KEMGU EFI KIP NORMAL\r\n");
 if(once!=konsol&&!konsol_yaz(kok)){
  U16 *uyari=L"KEMGU EFI SERI KAYDEDILEMEDI\r\n";
  gorunur(uyari);sol_yaz(&sol,uyari);
 }
 sol_birak(&sol);
#endif
 if(secim==1)gorunur(L"KEMGU EFI KIP GUVENLI\r\n");
 else if(secim==2)gorunur(L"KEMGU EFI KIP AYRINTILI\r\n");
 else gorunur(L"KEMGU EFI KIP NORMAL\r\n");
 return secim;
}
static void harita_tani(U64 lo,U64 hi){
 void *buf=0;if(s->servis->havuz(2,65536,&buf))return;
 U64 n=65536,key=0,step=0;U32 ver=0;
 if(!s->servis->harita(&n,buf,&key,&step,&ver)&&step>=40){
  for(U64 i=0;i<n;i+=step){U8 *p=(U8*)buf+i;U64 a=le(p+8,8),z=a+le(p+24,8)*4096;
   if(a<hi&&lo<z){hex(L"MAP tur ",le(p,4));hex(L"MAP bas ",a);hex(L"MAP son ",z);}
  }
 }
 s->servis->birak(buf);
}
static U64 sayfa(U64 n){U64 a=ELF_UST-1;return s->servis->sayfa(1,2,n,&a)?0:a;}
/* ACPI GUID varsayılmaz: imza ve iki sağlama doğrulanıp bulunan GUID taşınır. */
static void acpi(Acilis *b){
 for(U64 i=0;i<s->adet;i++){
  const U8 *p=s->tablolar[i].adres;if(!p)continue;
  const char *sig="RSD PTR ";unsigned j=0;while(j<8&&p[j]==(U8)sig[j])j++;
  if(j!=8||!saglama(p,20))continue;
  if(p[15]>=2){U64 n=le(p+20,4);if(n<36||n>4096||!saglama(p,n))continue;}
  if(!b->alan[13]||p[15]>=2){b->alan[13]=(U64)p;kopya(&b->alan[18],&s->tablolar[i].guid,16);}
 }
}
/* İlk 192 bayt v1 olarak kalır. 22/23 alanları, aynı bilgi
 * sayfasındaki sürümlü bölüm uzantısının ofseti ve uzunluğudur. */
static const U8 *acilis_hd(Servis *bs,void *aygit,U64 *usb){
 const U8 *yol=0,*hd=0;
 if(bs->protokol(aygit,&yol_guid,(void**)&yol)||!yol)return 0;
 for(U64 i=0;i<=4092;){
  const U8 *p=yol+i;
  U64 n=le(p+2,2);
  if(n<4||n>4096-i)return 0;
  if(p[0]==0x7f){
   return p[1]==0xff&&n==4?hd:0;
  }
  if(p[0]==4&&p[1]==1){
   if(n!=42||hd)return 0;
   hd=p;
  }
  if(usb&&p[0]==3&&(p[1]==5||p[1]==15||p[1]==16))*usb=1;
  i+=n;
 }
 return 0;
}
static int tani_esp(Dosya *kok){
 Dosya *f=0;
 if(kok->ac(kok,&f,L"\\EFI\\KEMGU\\TANI.AC",1,0))return 0;
 U64 boy=1;
 Durum rc=f->konumla(f,~0ULL);
 if(!rc)rc=f->konum(f,&boy);
 f->kapat(f);
 return !rc&&!boy;
}
static void acilis_bolumu(Acilis *b,const U8 *hd){
 if(!hd)return;
 U8 *uzanti=(U8*)b+sizeof(*b);
 uzanti[0]=1;
 kopya(uzanti+8,hd,42);
 b->alan[22]=sizeof(*b);b->alan[23]=56;
}
static int bayt_esit(const void *a,const void *b,U64 n){
 const U8 *x=a,*y=b;while(n--)if(*x++!=*y++)return 0;return 1;
}
static int kurulu_esp(Servis *bs,void *aygit,Dosya *root,const U8 *hd){
 BlokGiris *blok=0;DiskGiris *disk=0;Dosya *f=0;
 U8 oem[8];
 if(!hd||hd[40]!=2||hd[41]!=2||
    bs->protokol(aygit,&blok_guid,(void**)&blok)||!blok||!blok->ortam||
    bs->protokol(aygit,&disk_guid,(void**)&disk)||!disk||
    disk->oku(disk,*blok->ortam,3,sizeof(oem),oem)||!bayt_esit(oem,"KEMINST ",8)||
    root->ac(root,&f,kurulum_yolu,1,0))return 0;
 f->kapat(f);return 1;
}
static void boot_adi(U16 *name,U16 no){
 const U16 *d=L"0123456789ABCDEF";
 for(unsigned i=0;i<4;++i)name[4+i]=d[(no>>((3-i)*4))&15];
}
/* UEFI 2.10: HD()/FilePath() kısa biçimi bölümün GPT kimliğiyle eşleşir. */
static void kurulum_onceligi(Runtime *rt,const U8 *hd){
 if(!rt)return;
 U16 sira[256],name[]=L"Boot0000",etiket[]=L"KEMGU";
 const U16 yol_boyu=4+sizeof(kurulum_yolu),liste_boyu=42+yol_boyu+4;
 U8 secenek[6+sizeof(etiket)+42+4+sizeof(kurulum_yolu)+4];
 U8 *y=secenek+6+sizeof(etiket);
 sifir(secenek,sizeof(secenek));
 secenek[0]=1;secenek[4]=(U8)liste_boyu;
 kopya(secenek+6,etiket,sizeof(etiket));kopya(y,hd,42);y+=42;
 y[0]=4;y[1]=4;y[2]=(U8)yol_boyu;
 kopya(y+4,kurulum_yolu,sizeof(kurulum_yolu));y+=yol_boyu;
 y[0]=0x7f;y[1]=0xff;y[2]=4;
 U64 n=sizeof(sira);Durum rc=rt->degisken_oku(L"BootOrder",&global_guid,0,&n,sira);
 if(rc==(HATA|14))n=0;
 else if(rc||n%2||n>sizeof(sira))return;
 U64 adet=n/2;
 U32 sec=0x10000;
 for(U32 no=0xff00;no<=0xff3f;++no){
  U8 deger[sizeof(secenek)];U64 boy=sizeof(deger);
  boot_adi(name,(U16)no);
  rc=rt->degisken_oku(name,&global_guid,0,&boy,deger);
  if(!rc&&boy==sizeof(secenek)&&bayt_esit(deger,secenek,boy)){sec=no;break;}
  if(rc==(HATA|14)&&sec==0x10000)sec=no;
 }
 if(sec==0x10000||(adet==sizeof(sira)/2&&sira[0]!=sec))return;
 boot_adi(name,(U16)sec);
 U8 deger[sizeof(secenek)];U64 boy=sizeof(deger);
 rc=rt->degisken_oku(name,&global_guid,0,&boy,deger);
 if(rc==(HATA|14))rc=rt->degisken_yaz(name,&global_guid,7,sizeof(secenek),secenek);
 if(rc||(adet&&sira[0]==sec))return;
 U64 kalan=0;
 for(U64 i=0;i<adet;++i)if(sira[i]!=sec)sira[kalan++]=sira[i];
 for(U64 i=kalan;i>0;--i)sira[i]=sira[i-1];
 sira[0]=(U16)sec;
 if(!rt->degisken_yaz(L"BootOrder",&global_guid,7,2*(kalan+1),sira))seri_yaz(L"KEMGU EFI KURULUM SIRASI\r\n");
}
static U32 crc32(const U8 *b,U64 n){
 U32 c=0xffffffffU;
 while(n--){c^=*b++;for(unsigned i=0;i<8;++i)c=(c>>1)^((0U-(c&1U))&0xedb88320U);}
 return ~c;
}
static int sistem_diski(Servis *bs,const U8 *esp,U32 no,DiskGiris **disk,BlokGiris **blok_io){
 U64 n=0;void **aygitlar=0;
 if(!esp||bs->tara(2,&disk_guid,0,&n,&aygitlar))return 0;
 U8 kimlik[16];kopya(kimlik,esp+24,16);kimlik[0]^=(U8)(1^no);
 int bulundu=0;
 for(U64 i=0;i<n;++i){
  const U8 *hd=acilis_hd(bs,aygitlar[i],0);BlokGiris *blok=0;DiskGiris *g=0;
  if(!hd||hd[40]!=2||hd[41]!=2||le(hd+4,4)!=no||le(hd+16,8)!=32768||!bayt_esit(hd+24,kimlik,16))continue;
  if(bulundu){bulundu=0;break;}
  if(bs->protokol(aygitlar[i],&blok_guid,(void**)&blok)||!blok||!blok->ortam||
     bs->protokol(aygitlar[i],&disk_guid,(void**)&g)||!g)continue;
  *disk=g;*blok_io=blok;bulundu=1;
 }
 bs->birak(aygitlar);return bulundu;
}
static void yaz32(U8 *b,U32 v){for(unsigned i=0;i<4;++i)b[i]=(U8)(v>>(8*i));}
enum { YUVA_DENEME=1, YUVA_IYI, YUVA_RED };
typedef struct { U8 veri[512]; U64 surum; } EspYuva;
static U16 *yuva_kaydi[2]={L"\\EFI\\KEMGU\\YUVA-A.DAT",L"\\EFI\\KEMGU\\YUVA-B.DAT"};
static U16 *yuva_elf[2]={L"\\EFI\\KEMGU\\KERN-A.ELF",L"\\EFI\\KEMGU\\KERN-B.ELF"};

static void esp_yuva_oku(Dosya *kok,unsigned i,EspYuva *y){
 Dosya *f=0;U64 n=0;y->surum=0;
 if(kok->ac(kok,&f,yuva_kaydi[i],1,0))return;
 Durum rc=f->konumla(f,~0ULL);
 if(!rc)rc=f->konum(f,&n);
 if(!rc&&n==sizeof(y->veri)){
  rc=f->konumla(f,0);
  if(!rc)rc=f->oku(f,&n,y->veri);
  if(!rc&&n==sizeof(y->veri)&&bayt_esit(y->veri,"KEMAB41",8)&&
     le(y->veri+508,4)==crc32(y->veri,508)){
   U64 surum=le(y->veri+8,8),boy=le(y->veri+16,4);
   U64 kalan=le(y->veri+20,4),durum=le(y->veri+24,4);
   if(surum<=0x7fffffffffffffffULL&&boy>=64&&boy<=16*1024*1024-4096&&
      durum>=YUVA_DENEME&&durum<=YUVA_RED&&kalan<=2&&
      (durum==YUVA_DENEME||kalan==0))y->surum=surum;
  }
 }
 f->kapat(f);
}

static int esp_yuva_tuket(Dosya *kok,unsigned i,EspYuva *y){
 Dosya *f=0;U64 n=sizeof(y->veri);U64 kalan=le(y->veri+20,4);
 if(kok->ac(kok,&f,yuva_kaydi[i],3,0))return 0;
 if(kalan)yaz32(y->veri+20,(U32)(kalan-1));
 else yaz32(y->veri+24,YUVA_RED);
 yaz32(y->veri+508,crc32(y->veri,508));
 Durum rc=f->yaz(f,&n,y->veri);
 if(!rc&&n==sizeof(y->veri))rc=f->aktar(f);
 Durum kapat=f->kapat(f);
 return !rc&&!kapat&&n==sizeof(y->veri);
}

static U16 *elf_denetle(const U8 *elf,U64 boy,U64 *alt,U64 *ust){
 if(boy<64||le(elf,4)!=0x464c457f||elf[4]!=2||elf[5]!=1||elf[6]!=1||le(elf+20,4)!=1||le(elf+52,2)!=64||le(elf+16,2)!=2||le(elf+18,2)!=ELF_MAKINE||le(elf+54,2)!=56)return L"ELF baslik";
 U64 ph=le(elf+32,8),adet=le(elf+56,2),entry=le(elf+24,8);int giris=0;
 *alt=~0ULL;*ust=0;
 if(!adet||adet>128||ph>boy||adet*56>boy-ph)return L"ELF program tablosu";
 for(U64 i=0;i<adet;i++){
  const U8 *p=elf+ph+i*56;if(le(p,4)!=1)continue;
  U64 off=le(p+8,8),v=le(p+16,8),a=le(p+24,8),disk=le(p+32,8),mem=le(p+40,8),flags=le(p+4,4);
  if(!mem||v!=a||a<ELF_ALT||a>=ELF_UST||mem>ELF_UST-a||disk>mem||off>boy||disk>boy-off||(flags&3)==3)return L"ELF LOAD";
  U64 lo=a&~4095ULL,hi=(a+mem+4095)&~4095ULL;
#if defined(__aarch64__)
  /* ARM .rodata ve .got bir sayfayı paylaşabilir. Bayt aralıkları ayrıdır. */
  for(U64 j=0;j<i;j++){const U8 *q=elf+ph+j*56;if(le(q,4)==1){U64 x=le(q+24,8),y=x+le(q+40,8);if(a<y&&x<a+mem)return L"ELF cakisma";}}
#else
  for(U64 j=0;j<i;j++){const U8 *q=elf+ph+j*56;if(le(q,4)==1){U64 x=le(q+24,8)&~4095ULL,y=(le(q+24,8)+le(q+40,8)+4095)&~4095ULL;if(lo<y&&x<hi)return L"ELF cakisma";}}
#endif
  if(lo<*alt)*alt=lo;if(hi>*ust)*ust=hi;if((flags&1)&&entry>=a&&entry<a+mem)giris=1;
 }
 return giris?0:L"ELF giris";
}

static int esp_yuva_elf(Servis *bs,Dosya *kok,U32 secim,void **tampon,U64 *boy,U64 *surum){
 EspYuva y[2];esp_yuva_oku(kok,0,&y[0]);esp_yuva_oku(kok,1,&y[1]);
 unsigned i=secim==YUVA_B||(secim==YUVA_OTOMATIK&&y[1].surum>y[0].surum);
 for(unsigned tur=0;tur<2;++tur,i^=1){
  if(!y[i].surum)continue;
  U64 durum=le(y[i].veri+24,4),kalan=le(y[i].veri+20,4);
  if(durum==YUVA_RED||(tur&&durum!=YUVA_IYI))continue;
  if(durum==YUVA_DENEME){
   if(!esp_yuva_tuket(kok,i,&y[i]))continue;
   if(!kalan){seri_yaz(L"KEMGU EFI ESP GERI DONUS\r\n");continue;}
   seri_yaz(i?L"KEMGU EFI ESP B DENEME\r\n":L"KEMGU EFI ESP A DENEME\r\n");
  }
  Dosya *f=0;U64 n=0;
  if(kok->ac(kok,&f,yuva_elf[i],1,0))continue;
  Durum rc=f->konumla(f,~0ULL);
  if(!rc)rc=f->konum(f,&n);
  U64 veri_boyu=le(y[i].veri+16,4);
  if(!rc&&n>=veri_boyu&&n<=16*1024*1024){
   n=veri_boyu;
   rc=f->konumla(f,0);
   if(!rc)rc=bs->havuz(2,n,tampon);
   if(!rc){
    U64 okunan=n,alt,ust;
    if(!f->oku(f,&okunan,*tampon)&&okunan==n&&!elf_denetle(*tampon,n,&alt,&ust)){
     f->kapat(f);*boy=n;*surum=y[i].surum;
     seri_yaz(i?L"KEMGU EFI ESP B IMI\r\n":L"KEMGU EFI ESP A IMI\r\n");
     return i+1;
    }
    bs->birak(*tampon);*tampon=0;
   }
  }
  f->kapat(f);
  seri_yaz(L"KEMGU EFI ESP ELF HATA\r\n");
 }
 return 0;
}

static int guncel_elf(Servis *bs,const U8 *hd,void **tampon,U64 *boy,U64 *surum){
 DiskGiris *disk=0;BlokGiris *blok=0;U8 b[512];
 if(!sistem_diski(bs,hd,3,&disk,&blok))return 0;
 U32 ortam=*blok->ortam;
 if(disk->oku(disk,ortam,0,sizeof(b),b)||!bayt_esit(b,"KEMAB41",8)||
    le(b+508,4)!=crc32(b,508)||!le(b+8,8))return 0;
 U64 durum=le(b+24,4),kalan=le(b+20,4);
 if(durum==1){
  if(kalan>3)return 0;
  /* Deneme, çekirdek çalışmadan önce kalıcı olarak tüketilir. */
  if(kalan)yaz32(b+20,(U32)(kalan-1));else yaz32(b+24,3);
  yaz32(b+508,crc32(b,508));
  if(disk->yaz(disk,ortam,0,sizeof(b),b)||blok->aktar(blok))return 0;
  if(!kalan){seri_yaz(L"KEMGU EFI A GERI DONUS\r\n");return 0;}
 }else if(durum!=2)return 0;
 U64 n=le(b+16,4);
 if(n<64||n>16*1024*1024-4096||bs->havuz(2,n,tampon))return 0;
 if(disk->oku(disk,ortam,4096,n,*tampon)){bs->birak(*tampon);*tampon=0;return 0;}
 *boy=n;*surum=le(b+8,8);return 1;
}
static void smbios_dizgi(U8 *cikti,const U8 *p,const U8 *son,U8 no){
 if(!no)return;
 while(--no&&p<son){while(p<son&&*p)++p;if(p<son)++p;}
 for(unsigned i=0;i<63&&p<son&&*p;++i,++p)cikti[i]=*p>=32&&*p<=126?*p:'?';
}
/* Firmware'in SMBIOS 2.x veya 3.x girişinden 0/1 türlerinin üç dizgisini taşı. */
static void smbios_rapor(U8 *cikti){
 static const Guid guid2={0xeb9d2d31,0x2d88,0x11d3,{0x9a,0x16,0,0x90,0x27,0x3f,0xc1,0x4d}};
 static const Guid guid3={0xf2fd1544,0x9794,0x4a2c,{0x99,0x2e,0xe5,0xbb,0xcf,0x20,0xe3,0x94}};
 U64 adres=0,boy=0;int genis=0;
 for(U64 i=0;i<s->adet;i++){
  const Tablo *t=s->tablolar+i;const U8 *p=t->adres;if(!p)continue;
  if(bayt_esit(&t->guid,&guid3,16)&&bayt_esit(p,"_SM3_",5)&&p[6]>=24&&p[6]<=32&&saglama(p,p[6])){
   genis=1;boy=le(p+12,4);adres=le(p+16,8);
  }else if(!genis&&bayt_esit(&t->guid,&guid2,16)&&bayt_esit(p,"_SM_",4)&&p[5]>=31&&p[5]<=32&&
           saglama(p,p[5])&&bayt_esit(p+16,"_DMI_",5)&&saglama(p+16,15)){
   boy=le(p+22,2);adres=le(p+24,4);
  }
 }
 if(!adres||boy<6||boy>1048576||adres>~0ULL-boy)return;
 const U8 *tablo=(void*)adres;
 for(U64 i=0;i+6<=boy;){
  const U8 *p=tablo+i;U8 n=p[1];
  if(n<4||n>boy-i-2||p[0]==127)return;
  U64 son=i+n;while(son+1<boy&&(tablo[son]||tablo[son+1]))++son;
  if(son+1>=boy)return;
  if(p[0]==0&&n>=6)smbios_dizgi(cikti+128,p+n,tablo+son,p[5]);
  if(p[0]==1&&n>=6){smbios_dizgi(cikti,p+n,tablo+son,p[4]);smbios_dizgi(cikti+64,p+n,tablo+son,p[5]);}
  i=son+2;
 }
}
static U32 gop_kayit_sec(Dosya *root){
 Dosya *f=0;
 if(root->ac(root,&f,L"\\AYARLAR\\SISTEM.CFG",1,0))return 0;
 U8 veri[1025];U64 n=sizeof(veri);
 Durum rc=f->oku(f,&n,veri);f->kapat(f);
 if(rc||n>=sizeof(veri))return 0;
 U32 sec=0,goruldu=0;
 for(U64 i=0;i<n;){
  U64 son=i;while(son<n&&veri[son]!='\n')++son;
  U64 boy=son-i;if(boy&&veri[son-1]=='\r')--boy;
  if(boy>=6&&bayt_esit(veri+i,"ekran=",6)){
   if(goruldu++)return 0;
   if(boy==14&&bayt_esit(veri+i+6,"1024x768",8))sec=1;
   if(boy==14&&bayt_esit(veri+i+6,"1280x800",8))sec=2;
   if(boy==15&&bayt_esit(veri+i+6,"1920x1080",9))sec=3;
   if(boy==15&&bayt_esit(veri+i+6,"2560x1440",9))sec=4;
  }
  i=son+1;
 }
 return sec;
}
static void gop_kayit_uygula(Servis *bs,const U8 *esp,Gop *g){
 U64 n=0;void **aygitlar=0;void *veri_aygiti=0;
 if(!esp||bs->tara(2,&fs_guid,0,&n,&aygitlar))return;
 U8 kimlik[16];kopya(kimlik,esp+24,16);kimlik[0]^=1^4;
 for(U64 i=0;i<n;++i){
  const U8 *hd=acilis_hd(bs,aygitlar[i],0);
  if(!hd||hd[40]!=2||hd[41]!=2||le(hd+4,4)!=4||!bayt_esit(hd+24,kimlik,16))continue;
  if(veri_aygiti){veri_aygiti=0;break;}
  veri_aygiti=aygitlar[i];
 }
 bs->birak(aygitlar);
 Fs *fs=0;Dosya *root=0;
 if(!veri_aygiti||bs->protokol(veri_aygiti,&fs_guid,(void**)&fs)||!fs||fs->kok(fs,&root))return;
 U32 sec=gop_kayit_sec(root);root->kapat(root);
 if(!sec)return;
 static const U32 genler[]={0,1024,1280,1920,2560},yukler[]={0,768,800,1080,1440};
 U32 gen=genler[sec],yuk=yukler[sec];
 if(g->kip->bilgi->gen==gen&&g->kip->bilgi->yuk==yuk)return;
 for(U32 i=0;i<g->kip->azami&&i<64;++i){
  U64 boy=0;KipBilgi *b=0;
  if(g->sorgu(g,i,&boy,&b)||!b)continue;
  int uygun=boy>=sizeof(*b)&&b->gen==gen&&b->yuk==yuk&&b->bicim<3;
  bs->birak(b);
  if(uygun&&!g->ayarla(g,i)){seri_yaz(L"KEMGU EFI GOP AYAR\r\n");return;}
 }
}
static void gop_rapor(Gop *g,U8 *veri){
 U64 *adet=(U64*)veri;U32 *v=(U32*)(veri+8);
 for(U32 i=0;i<g->kip->azami&&i<64;++i){
  U64 boy=0;KipBilgi *b=0;
  if(g->sorgu(g,i,&boy,&b)||!b)continue;
  if(boy>=sizeof(*b)){*v++=b->gen;*v++=b->yuk;*v++=b->satir;*v++=b->bicim;++*adet;}
  s->servis->birak(b);
 }
}
#if defined(__aarch64__)
static U64 arm_dtb(void){
 for(U64 i=0;i<s->adet;i++){
  const Tablo *t=&s->tablolar[i];
  if(t->guid.a!=0xb1b621d5U||t->guid.b!=0xf19c||t->guid.c!=0x41a5||le(t->guid.d,8)!=0xe0aa692c15d90b83ULL)continue;
  const U8 *p=t->adres;
  if(p&&le(p,4)==0xedfe0dd0U){
   U32 n=__builtin_bswap32((U32)le(p+4,4));
   if(n>=40&&n<=2*1024*1024)return (U64)p;
  }
 }
 return 0;
}
static void arm_bellek_yay(U64 alt,U64 ust){
 U64 ctl;__asm__ volatile("mrs %0,ctr_el0":"=r"(ctl));
 U64 satir=4ULL<<((ctl>>16)&15);
 for(U64 a=alt&~(satir-1);a<ust;a+=satir)__asm__ volatile("dc cvac,%0"::"r"(a):"memory");
}
static _Noreturn void arm_atla(U64 giris,U64 dtb,U64 yuva,U64 surum){
 register U64 a __asm__("x0")=dtb;
 register U64 b __asm__("x1")=0x31424159ULL;
 register U64 c __asm__("x2")=yuva;
 register U64 d __asm__("x3")=surum;
 __asm__ volatile(
  "msr daifset,#15\n dsb sy\n ic iallu\n dsb sy\n isb\n"
  "mrs x9,CurrentEL\n cmp x9,#8\n b.eq 1f\n"
  "mrs x9,sctlr_el1\n bic x9,x9,#1\n bic x9,x9,#4\n bic x9,x9,#4096\n msr sctlr_el1,x9\n b 2f\n"
  "1: mrs x9,sctlr_el2\n bic x9,x9,#1\n bic x9,x9,#4\n bic x9,x9,#4096\n msr sctlr_el2,x9\n"
  "2: isb\n br %4"::"r"(a),"r"(b),"r"(c),"r"(d),"r"(giris):"x9","cc","memory");
 __builtin_unreachable();
}
static Durum arm_devret(void *handle,U64 giris,U64 alt,U64 ust,U64 yuva,U64 surum){
 U64 dtb=arm_dtb();void *map=(void*)sayfa(16);
 if(!dtb||!map)return hata(L"ARM DTB/harita",0);
 U64 dtb_boyu=__builtin_bswap32((U32)le((const U8*)dtb+4,4));
 arm_bellek_yay(alt,ust);arm_bellek_yay(dtb,dtb+dtb_boyu);
 gorunur(L"KEMGU EFI ARM DEVIR\r\n");
 for(unsigned dene=0;dene<8;dene++){
  U64 n=65536,key=0,adim=0;U32 ver=0;
  Durum rc=s->servis->harita(&n,map,&key,&adim,&ver);
  if(rc)break;
  rc=s->servis->bitir(handle,key);
  if(!rc)arm_atla(giris,dtb,yuva,surum);
  if(rc!=(HATA|2))break;
 }
 for(;;)__asm__ volatile("msr daifset,#15; wfi");
}
#endif
#ifdef KEMGU_PXE_IMZALI
#include "ag.h"
#endif
Durum efi_main(void *handle,Sistem *system){
 s=system;Servis *bs=s->servis;Durum rc;Yuklu *image=0;Fs *fs=0;Dosya *root=0,*f=0;
#if !defined(__aarch64__)
 Gop *g=0;
#endif
 U16 port=0x3f8;U32 hiz=115200;
 seri_kur(port,hiz);
 seri_yaz(L"KEMGU EFI GIRIS\r\n");
 bs->watchdog(0,0,0,0);
 if((rc=bs->protokol(handle,&yuklu_guid,(void**)&image)))return hata(L"LoadedImage",rc);
 U64 usb=0,usb_tani=0;
 const U8 *hd=acilis_hd(bs,image->aygit,&usb);int kurulu=0;
 U64 tani=0,istisna=0,boy=0,guncel=0,menu=0,kip=0,kara=0,bellek=0;
 U64 yuva_surum=0;U32 yuva_ayar=YUVA_KAPALI;int yuva=0;
 const U8 *elf=0;void *elf_tampon=0;
#ifdef KEMGU_PXE_IMZALI
 if((rc=ag_al(bs,image->aygit,&elf_tampon,&boy,&elf)))return rc;
 else if(!elf)
#endif
 {
 rc=bs->protokol(image->aygit,&fs_guid,(void**)&fs);
#ifdef KEMGU_AG_ACILIS
 if(rc){elf=kemgu_ag_elf;boy=(U64)kemgu_ag_elf_son-(U64)kemgu_ag_elf;}
 else
#endif
 {
  if(rc)return hata(L"SimpleFileSystem",rc);
  if((rc=fs->kok(fs,&root)))return hata(L"kok",rc);
  kurulu=kurulu_esp(bs,image->aygit,root,hd);
  if(usb&&hd)usb_tani=tani_esp(root);
  acilis_ayar(root,&tani,&istisna,&port,&hiz,&menu,&kara,&yuva_ayar);
#if !defined(__aarch64__)
  konsol_oku(root);
#endif
  if(menu)kip=acilis_menu(&bellek,root,kara);
#if !defined(__aarch64__)
  if(konsol==1||konsol==3)kara|=32;
  if(konsol==1)port=0x3f8;
  if(konsol>=2){seri_port=0;port=0xffff;}
#endif
  if(yuva_ayar!=YUVA_KAPALI)yuva=esp_yuva_elf(bs,root,yuva_ayar,&elf_tampon,&boy,&yuva_surum);
  if(yuva||(yuva_ayar==YUVA_KAPALI&&kurulu&&guncel_elf(bs,hd,&elf_tampon,&boy,&guncel))){
   elf=elf_tampon;root->kapat(root);
  }else{
   if((rc=root->ac(root,&f,L"\\KEMGU\\CEKIRDEK.ELF",1,0)))return hata(L"ELF ac",rc);
   if((rc=f->konumla(f,~0ULL))||(rc=f->konum(f,&boy))||(rc=f->konumla(f,0)))return hata(L"ELF boy",rc);
  }
 }
 }
 if(port!=0xffff&&(port!=0x3f8||hiz!=115200))seri_kur(port,hiz);
 seri_yaz(L"KEMGU EFI AYAR\r\n");
 if(boy<64||boy>64*1024*1024)return hata(L"ELF sinir",0);
 if(f){
  if((rc=bs->havuz(2,boy,&elf_tampon)))return hata(L"ELF tampon",rc);
  DiskGiris *disk=0;BlokGiris *blok=0;
  if(kurulu&&boy<=16*1024*1024&&sistem_diski(bs,hd,2,&disk,&blok)){
   if((rc=disk->oku(disk,*blok->ortam,0,boy,elf_tampon)))return hata(L"ELF A oku",rc);
   seri_yaz(L"KEMGU EFI A IMI\r\n");
  }else{
   U64 okunan=boy;if((rc=f->oku(f,&okunan,elf_tampon))||okunan!=boy)return hata(L"ELF oku",rc);
  }
  f->kapat(f);root->kapat(root);elf=elf_tampon;
 }else if(guncel)seri_yaz(L"KEMGU EFI B IMI\r\n");
 else if(!yuva)seri_yaz(L"KEMGU EFI AG IMI\r\n");
 /* Önce bütün aralıkları doğrula; bozuk dosya kısmen yüklenmez. */
 U64 alt,ust;U16 *elf_hata=elf_denetle(elf,boy,&alt,&ust);
 if(elf_hata)return hata(elf_hata,0);
 U64 ph=le(elf+32,8),adet=le(elf+56,2),entry=le(elf+24,8);
#if defined(__aarch64__)
 U64 bas=alt;
 if((rc=bs->sayfa(2,2,(ust-alt)/4096,&bas))){harita_tani(alt,ust);return hata(L"ARM AllocateAddress",rc);}
 sifir((void*)alt,ust-alt);
#endif
 for(U64 i=0;i<adet;i++){
  const U8 *p=elf+ph+i*56;if(le(p,4)!=1)continue;
  U64 a=le(p+24,8);
#if !defined(__aarch64__)
  U64 mem=le(p+40,8),lo=a&~4095ULL,hi=(a+mem+4095)&~4095ULL;
  if((rc=bs->sayfa(2,2,(hi-lo)/4096,&lo))){hex(L"LOAD bas ",lo);hex(L"LOAD son ",hi);hex(L"LOAD rc ",rc);harita_tani(lo,hi);return hata(L"AllocateAddress",rc);}
  sifir((void*)lo,hi-lo);
#endif
  kopya((void*)a,elf+le(p+8,8),le(p+32,8));
 }
 if(elf_tampon)bs->birak(elf_tampon);
#if defined(__aarch64__)
 (void)usb_tani;(void)kip;
 return arm_devret(handle,entry,alt,ust,(U64)yuva,yuva_surum);
#else
 if(kurulu)kurulum_onceligi(s->runtime,hd);
 Acilis *b=(Acilis*)sayfa(1);void *map=(void*)sayfa(16);
 if(!b||!map)return hata(L"bilgi/harita sayfasi",0);sifir(b,4096);
 b->alan[0]=3551447044756161867ULL;b->alan[1]=sizeof(*b);b->alan[2]=1;
 *(U64*)((U8*)b+328)=1;
#ifdef KEMGU_PXE_IMZALI
 *(U64*)((U8*)b+1704)=826628176;
#ifdef KEMGU_PXE_RAM
 *(U64*)((U8*)b+1712)=rd_adres;
 *(U64*)((U8*)b+1720)=rd_boy;
 kopya((U8*)b+1728,rd_kimlik,16);
 *(U64*)((U8*)b+1744)=rd_yeni;
#endif
#endif
 if(guncel){
  U64 *saglik=(U64*)((U8*)b+1600);saglik[0]=3554549879135880523ULL;saglik[1]=guncel;
 }
 smbios_rapor((U8*)b+336);
 U64 *gop_ek=(U64*)((U8*)b+280);
 if(!bs->bul(&gop_guid,0,(void**)&g)&&g&&g->kip&&g->kip->bilgi){
 if(kurulu)gop_kayit_uygula(bs,hd,g);
 b->alan[3]=g->kip->fb;b->alan[4]=g->kip->fb_boy;b->alan[5]=g->kip->bilgi->gen;b->alan[6]=g->kip->bilgi->yuk;
 b->alan[7]=(U64)g->kip->bilgi->satir*4;b->alan[8]=g->kip->bilgi->bicim;
 gop_ek[0]=g->kip->bilgi->bicim;
 for(U32 i=0;i<4;i++)gop_ek[i+1]=g->kip->bilgi->maskeler[i];
 if(gop_ek[0]==2){
  U32 kullanilan=(U32)(gop_ek[1]|gop_ek[2]|gop_ek[3]|gop_ek[4]);
  unsigned bayt=1;while(bayt<4 && (kullanilan>>(bayt*8)))++bayt;
  b->alan[7]=(U64)g->kip->bilgi->satir*bayt;
  if(bayt==4 && gop_ek[1]==0xff0000 && gop_ek[2]==0xff00 && gop_ek[3]==0xff)b->alan[8]=1;
 }
 gop_rapor(g,(U8*)b+528);
 }
 b->alan[9]=(U64)map;b->alan[14]=alt;b->alan[15]=ust;b->alan[16]=65536;
 b->alan[20]=(U64)image->taban;b->alan[21]=(U64)image->taban+image->boy;
 U64 *ek=(U64*)((U8*)b+256);ek[0]=0x21494e4154ULL;ek[1]=tani;ek[2]=kip==1?0:istisna;
 U64 *seri_ek=(U64*)((U8*)b+320);seri_ek[0]=port;
 U64 *kip_ek=(U64*)((U8*)b+1632);kip_ek[0]=0x3150494bULL;kip_ek[1]=kip;kip_ek[2]=kara;kip_ek[3]=bellek;kip_ek[4]=usb_tani;
 U64 *yuva_ek=(U64*)((U8*)b+1672);
 if(yuva){yuva_ek[0]=0x31424159ULL;yuva_ek[1]=(U64)yuva;yuva_ek[2]=yuva_surum;yuva_ek[3]=yuva_ayar;}
 if(bellek==1)seri_yaz(L"KEMGU EFI BELLEK TESTI TAMAM\r\n");
 else if(bellek==2)seri_yaz(L"KEMGU EFI BELLEK TESTI HATA\r\n");
 else if(bellek==3)seri_yaz(L"KEMGU EFI BELLEK TESTI AYRILAMADI\r\n");
 acilis_bolumu(b,hd);
#ifdef KEMGU_AG_KURULUM
 if(elf==kemgu_ag_elf){
  U64 *kaynak=(U64*)((U8*)b+1616);
  kaynak[0]=(U64)kemgu_ag_kur;
  kaynak[1]=(U64)kemgu_ag_kur_son-(U64)kemgu_ag_kur;
 }
#endif
 acpi(b);if(!b->alan[13])return hata(L"gecerli RSDP yok",0);
 hex(L"GOP adres ",b->alan[3]);hex(L"GOP bayt ",b->alan[4]);hex(L"GOP bicim ",gop_ek[0]);
 gorunur(L"KEMGU EFI DEVIR\r\n");
 /* Başarısız ExitBootServices sonrası yalnız harita/çıkış yeniden denenir. */
 for(unsigned dene=0;dene<8;dene++){
  U64 n=65536,key=0,adim=0;U32 ver=0;
  rc=bs->harita(&n,map,&key,&adim,&ver);if(rc)break;
  b->alan[10]=n;b->alan[11]=adim;b->alan[12]=ver;b->alan[17]=dene+1;
  rc=bs->bitir(handle,key);if(!rc){
   seri_yaz(L"KEMGU EFI SONRASI\r\n");
   void (__attribute__((sysv_abi)) *gir)(Acilis*)=(void*)entry;gir(b);
   for(;;)__asm__ volatile("cli; hlt");
  }
  if(rc!=(HATA|2))break;
 }
 /* Kısmen sonlandırılmış firmware'e dönülmez; görünür debug portu ve HLT. */
 seri_yaz(L"EFI HATA ExitBootServices\r\n");
 for(;;)__asm__ volatile("cli; hlt");
#endif
}
