"""Masaüstünden çıkarılan gerçek işlevler. Yalnız sistem çağrıları ve çizim sahtedir."""
from pathlib import Path
import re

KAYNAK = Path('test/kullanici/masaustu.kem')
ORTAK = """
kullan drivers::duzenle::islem::{du_goto,du_degistir_sinir,du_sonraki_eslesme,DuEslesme};
kullan drivers::ortak::utf8::{utf8_coz,utf8_kodla};
kullan drivers::duzenle::tampon::{du_geri};
kullan drivers::uygulama::bul::{bul_kod_on_ek,bul_akis_adimi,BulAkis,bul_harf};
yapı MasaBelge {
    t: DuTampon; gecmis: DuGecmis; yol: metin; ileti: metin; girdi: tam32;
    aranan: metin; yerine: metin; sec: tam32; katla: mantıksal; kayit_hata: mantıksal;
    disk: tam64; ezme: tam64;
}
yapı MasaDosya { sec: tam32; ileti: metin; }
yapı MasaTakvim { duzen: mantıksal; }
yapı MasaDuzen { kodlar: Dizi<tam32>; }
yapı MasaTerminal { tur: tam32; belge: MasaBelge; dosya: MasaDosya; takvim: MasaTakvim; duzen: MasaDuzen; }
işlev masa_ust(x: tam32,y: tam32) -> tam32 { eğer x>y { ver x; } ver y; }
yapı Pencere { acik: mantıksal; kimlik: tam32; }
yapı PencereMasa { pencereler: Dizi<Pencere>; }
sabit MENU_DUZENLE: tam32=3;
sabit MENU_KAPAT: tam32=6;
sabit MENU_TAKVIM: tam32=7;
işlev belge_yazma_siniri() -> tam32 { ver 1048576; }
işlev belge_damga(yol: metin,is: tam64) -> tam64 { ver 1; }
işlev kag_esit(x: metin,y: metin) -> mantıksal { ver metin_esit(x,y); }
işlev masa_alt(x: tam32,y: tam32) -> tam32 { eğer x<y { ver x; } ver y; }
işlev kag_sayi(s: metin,n: tam64) -> tam64 { ver 0; }
işlev masa_son_dosya_ekle(s: metin) {}
işlev sis_ac(yol: metin,kip: tam64) -> tam64 {
    eğer kag_esit(yol,"/ev/dolu") { ver -28; }
    eğer kag_esit(yol,"/ev/salt") { ver -30; }
    eğer kag_esit(yol,"/ev/var") ve kip==35 { ver -17; }
    ver 4;
}
işlev sis_dosya_akis(fd: tam64,k: tam64,n: tam64) -> tam64 { ver 0; }
işlev sis_bayt_koy(p: tam64,k: tam32) {}
işlev kag_hepsini_yaz(fd: tam64,p: tam64,n: tam64) -> tam64 { ver n; }
işlev sis_kapat(fd: tam64) -> tam64 { ver 0; }
işlev sis_sil(y: metin) -> tam64 { ver 0; }
işlev sis_esitle() -> tam64 { ver 0; }
"""

DENE = """
işlev dene() -> tam32 {
    değişken b: MasaBelge=MasaBelge {t:du_bos(),gecmis:du_gecmis(),yol:"",ileti:"",
        girdi:BELGE_KAYDET,aranan:"",yerine:"",sec:-1,katla:yanlış,kayit_hata:yanlış,disk:0,ezme:1};
    b.t.kirli=doğru;
    belge_girdi_uygula(&değişken b,"var","/ev",0);
    eğer değil b.t.kirli { ver 1; }
    eğer değil kag_esit(b.ileti,"Ad kullanımda. Ctrl+Shift+S") { ver 2; }
    b.yol="/ev/asıl"; b.girdi=BELGE_KAYDET;
    belge_girdi_uygula(&değişken b,"salt","/ev",0);
    eğer değil kag_esit(b.yol,"/ev/asıl") { ver 3; }
    eğer değil kag_esit(b.ileti,"Salt okunur. Ctrl+Shift+S") { ver 4; }
    b.girdi=BELGE_KAYDET;
    belge_girdi_uygula(&değişken b,"","/ev",0);
    eğer değil kag_esit(b.ileti,"Dosya adı boş. Ctrl+Shift+S") { ver 5; }
    b.girdi=BELGE_BUL;
    belge_girdi_uygula(&değişken b,"","/ev",0);
    eğer değil kag_esit(b.ileti,"Arama metni boş") { ver 6; }
    b.girdi=BELGE_DEGISTIR;
    belge_girdi_uygula(&değişken b,"3","/ev",0);
    eğer b.girdi!=BELGE_DEGISTIR veya değil kag_esit(b.ileti,"1 veya 2 girin") { ver 7; }
    değişken m: PencereMasa=PencereMasa {pencereler:[Pencere {acik:yanlış,kimlik:1},Pencere {acik:doğru,kimlik:2}]};
    değişken t: MasaTerminal=MasaTerminal {tur:3,belge:b,dosya:MasaDosya {sec:-1,ileti:""},
        takvim:MasaTakvim {duzen:yanlış},duzen:MasaDuzen {kodlar:[]}};
    değişken ts: Dizi<MasaTerminal> = [t,t];
    eğer masa_kirli_bul(&m,ts)!=2 { ver 8; }
    b.girdi=0;
    kisayol(&değişken b,3,31);
    eğer b.girdi!=BELGE_KAYDET { ver 9; }
    belge_girdi_uygula(&değişken b,"dolu","/ev",0);
    eğer değil b.t.kirli veya değil kag_esit(b.ileti,"Yer açıp Ctrl+Shift+S kullanın") { ver 10; }
    b.girdi=BELGE_KAYDET;
    belge_girdi_uygula(&değişken b,"yeni","/ev",0);
    eğer b.t.kirli veya değil kag_esit(b.yol,"/ev/yeni") { ver 20; }
    eğer değil kag_esit(isimsiz(),"İsimsiz · Ctrl+S Kaydet") { ver 11; }
    secimsiz(&değişken t,63);
    eğer değil kag_esit(t.dosya.ileti,"Önce oklarla bir dosya seçin") { ver 12; }
    eğer değil kag_esit(ipucu(),"F4 Dizin F5 Kopya F6 Taşı F7 Çöp") { ver 13; }
    eğer değil kag_esit(kuyruk("Kopyala hedefi: ",32,utf8_coz("123456789çiçekli.txt")),"56789çiçekli.txt") { ver 14; }
    eğer değil kag_esit(program(-2),"Program bulunamadı. Yolu denetle") { ver 15; }
    eğer değil menuden(6) veya menuden(3) { ver 16; }
    ver 0;
}
"""

BOZ = [
    ('eğer ayri { kip=35;', 'eğer ayri { kip=11;'),
    ('sonuc== -17', 'sonuc== -16'),
    ('b.yol=once;', 'b.yol=hedef;'),
    ('sonuc== -30', 'sonuc== -31'),
    ('Dosya adı boş. Ctrl+Shift+S', 'Boş'),
    ('b.ileti="Arama metni boş"; ver;', 'b.ileti="Bulunamadı"; ver;'),
    ('b.ileti="1 veya 2 girin"', 'b.ileti=""'),
    ('p.acik ve masa_belge_kirli', 'yanlış ve masa_belge_kirli'),
    ('mod==3 ve kod==31', 'mod==2 ve kod==31'),
    ('sonuc== -28', 'sonuc== -29'),
    (' · Ctrl+S Kaydet', ''),
    ('t.dosya.sec<0', 't.dosya.sec>0'),
    ('F5 Kopya F6 Taşı', 'F5/F6'),
    ('sutun-x', 'sutun-x+1'),
    ('pid== -2', 'pid== -1'),
    ('eylem==MENU_KAPAT', 'eylem!=MENU_KAPAT'),
]


def bozma_govdesi():
    s = KAYNAK.read_text(encoding='utf-8')
    sabit = s[s.index('sabit BELGE_KAYDET:'):s.index('sabit BELGE_IR_SINIRI:')]
    adlar = ['belge_kaydet_goster', 'belge_kaydet_izinli', 'belge_girdi_uygula',
             'dosya_yol', 'belge_sinir_ileti', 'belge_ara', 'belge_bul', 'masa_kirli_bul', 'masa_belge_kirli']
    govde = ''
    for ad in adlar:
        i = s.index(f'işlev {ad}(')
        govde += s[i:s.index('\n}', i)+2]+'\n'
    i = s.index('eğer yaz ve mod==3 ve kod==31')
    govde += ('işlev kisayol(b: &değişken MasaBelge,mod: tam64,kod: tam64) {'
              'değişken yaz: mantıksal=doğru; '+s[i:s.index('}', i)+1]+' }\n')
    def satir(ara):
        tek, = [x.strip() for x in s.splitlines() if ara in x]
        return tek
    # Kısayollar artık üstte. Üretim düğmelerindeki başlık, tuş ve tarama kodunu birlikte denetle.
    arac = s[s.index('işlev masa_arac('):s.index('işlev masa_araclar(')]
    def etiketler(tur, kodlar):
        bolum = arac.split('tur==MENU_'+tur+' {', 1)[1].split('}', 1)[0]
        kayit = re.findall(r'masa_eylem\("([^"]+)","([^"]+)",(\d+),(\d+),0\)', bolum)
        return ' '.join(tus+' '+ad for ad, tus, kod, mod in kayit if (int(kod), int(mod)) in kodlar)

    kaydet = etiketler('DUZENLE', {(31, 2)})
    ipucu = etiketler('DOSYALAR', {(k, 0) for k in range(62, 66)})
    govde += ('işlev isimsiz() -> metin { değişken alt: metin=""; '+satir('alt="İsimsiz')+
              ' ver metin_birlestir(alt," · '+kaydet+'"); }\n')
    govde += 'işlev ipucu() -> metin { ver "'+ipucu+'"; }\n'
    i = s.index('eğer t.dosya.sec<0 ve (kod==28')
    govde += 'işlev secimsiz(t: &değişken MasaTerminal,kod: tam64) -> metin {'+s[i:s.index('}', i)+1]+' ver ""; }\n'
    i = s.index('değişken x: tam32=dizi_boyut(utf8_coz(alt))')
    govde += 'işlev kuyruk(alt: metin,sutun: tam32,kodlar: Dizi<tam32>) -> metin {'+s[i:s.index('değişken kodlar:', i)]
    govde += s[s.index('değişken i:', i):s.index('eğer x<sutun', i)]+'ver utf8_kodla(son); }\n'
    govde += 'işlev program(pid: tam64) -> metin {'+satir('Program bulunamadı').split('değilse ')[1].split('kutu_ac')[0].replace('term_satir(t,','ver ').replace(');',';')+'}'+' ver ""; }\n'
    govde += 'işlev menuden(eylem: tam32) -> mantıksal {'+satir('değişken menu_cik:')+' ver menu_cik; }\n'
    adlar += ['isimsiz', 'ipucu', 'secimsiz', 'kuyruk', 'program', 'menuden']
    return govde, adlar, sabit


def onarim(bas):
    govde, adlar, sabit = bozma_govdesi()
    kod = bas.split('işlev ayni')[0]+ORTAK+sabit
    ana = 'işlev main() -> tam32 {\n'
    for no, (eski, yeni) in enumerate([('', ''), *BOZ]):
        k = govde
        if no:
            assert k.count(eski) == 1, eski
            k = k.replace(eski, yeni)
        # Tüm bozulan işlevler de derlenmeli ve yalnız kendi davranışında düşmeli.
        kod += re.sub(r'\b('+'|'.join(adlar+['kisayol', 'dene'])+r')\b',
                      lambda m: m[0]+str(no), k+DENE)
        ana += f'eğer dene{no}()!={no} {{ ver {no+1}; }}\n'
    return kod+ana+'ver 0;\n}\n'
