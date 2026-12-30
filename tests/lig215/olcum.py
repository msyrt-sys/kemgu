"""Aynı derleyiciyle görev tabanı ve güncel kitaplık. Üç kolun çıktısı zorunlu."""
from pathlib import Path
import os
import re
import subprocess as sp
import sys
import tempfile

KOK = Path(__file__).resolve().parent
sys.path.insert(0, str(KOK.parent / 'lig202'))
from olc import lig  # 202 karşılıklarını kaydeder.

lig.TABAN = '0470e4f03316edd813049db19bc6f6a3f06de513'
IS = lig.IS
GRUP = {
    'dizi': 'tablo.kur tablo.buyut tablo.zincir eslem.bul dizi.benzersiz sirali.hizli_sirala sirali.artan sirali.ters',
    'sayi': 'istatistik.sirala',
    'metin': '''metin.cift metin.yok metin.uzun metin.sozluk metin.sirala metin.buyuk_i metin.bol_metin metin.kucukharf metin.buyukharf
        metin.kod_noktalari metin.karma metin.tekrarla metin.birlestir_liste json.json_ayristir
        json.tam_oku json.tam_yaz json.kesir_oku json.kesir_yaz regex.ara regex.yok''',
    'dosya': 'dosya.cok_satir',
}
MODUL = {'dizi': 'temel/denetli sirali dizi tablo eslem', 'sayi': 'temel/denetli sirali istatistik',
         'metin': 'metin json regex', 'dosya': 'dosya'}
lig.GRUP.update(MODUL)


def degistir(s, a, b):
    if s.count(a) != 1:
        raise ValueError(a)
    return s.replace(a, b)


def isler():
    k, c, _, _ = IS['sirali.hizli_sirala']
    IS['sirali.artan'] = k, c, 'd', 'artan'
    IS['sirali.ters'] = k, c, 'd', 'azalan'
    IS['istatistik.sirala'] = ('ver ist_sirala_kopya(x);',
        'D *d=dizi(b,n);memcpy(d->v,x->v,4*n);qsort(d->v,n,4,sirala);DON(d);','d','karma')
    IS['eslem.bul'] = ('ver eslem_bul_ya_da(x,y,-1,0) olarak tam64;',
        'for(int i=0;i<n;i++)if(x->v[i]==-1)DON(y->v[i]);DON(0);','i','karma')
    IS['tablo.kur'] = ('''değişken a=tablo_olustur(2*n);
        için h: x { tablo_koy(a,h,h); }
        değişken toplam: tam64=0;
        için h: x { eşleş tablo_bul(a,h) { değer(v) => { toplam=toplam+(v olarak tam64); } hiç => { ver -1; } } }
        ver toplam;''', 'DON(kur215(b,x,0));','i','karma')
    # Sabit kapasiteli tabloyu büyüten çağıranın yeniden yerleştirme gideri dahil.
    kod = degistir(IS['tablo.kur'][0], 'değişken toplam: tam64=0;', '''
        değişken büyük = tablo_olustur(4*n);
        değişken j = 0;
        iken j < 2*n {
            eğer a[1+4*n+j] == 1 { tablo_koy(büyük,a[1+j],a[1+2*n+j]); }
            j = j+1;
        }
        a = büyük;
        değişken toplam: tam64=0;''')
    IS['tablo.buyut'] = kod, 'DON(kur215(b,x,2));','i','karma'
    IS['tablo.zincir'] = ('eğer tablo_var_mi(x,0) { ver 1; } ver 0;',
        'int k=x->v[0];for(int i=0;i<k;i++){int f=x->v[1+2*k+i];'
        'if(!f)break;if(f==1&&!x->v[1+i])DON(1);}DON(0);','i','zincir')
    IS['dizi.benzersiz'] = ('ver benzersiz(x);','DON(kur215(b,x,1));','d','kume')
    k = IS['metin.cift'][0]
    for ad, g in [('cift','ara'),('yok','harf')]:
        IS['metin.'+ad] = k, 'S p=memmem(s,strlen(s),"Z31",3);DON(p?p-s:YOK);','o',g
    for ad in ['buyukharf','kucukharf']:
        IS['metin.'+ad] = IS['metin.'+ad][0], f'DON(harf215(b,s,{int(ad=="buyukharf")}));','s','harf'
    IS['metin.karma'] = (*IS['metin.kod_noktalari'][:3],'utf215')
    IS['metin.buyuk_i'] = IS['metin.buyukharf']
    IS['metin.buyukharf'] = (*IS['metin.buyukharf'][:3],'harf215')
    IS['metin.kucukharf'] = (*IS['metin.kucukharf'][:3],'harf215')
    IS['metin.sozluk'] = ('ver sozluk_karsilastir(s,t) olarak tam64;',
        'int k=strcmp(s,t);DON((k>0)-(k<0));','i','onek')
    IS['metin.uzun'] = (k.replace('Z31','programlama'),
        'S p=memmem(s,strlen(s),"programlama",11);DON(p?p-s:YOK);','o','harf')
    IS['metin.birlestir_liste'] = IS['metin.birlestir_liste'][0], 'DON(liste215(b,x));','s','liste'
    IS['metin.tekrarla'] = 'ver tekrarla(s,16);','DON(tekrar215(b,s,16));','s','harf'
    IS['regex.yok'] = (*IS['regex.ara'][:3], 'harf')
    for ad,tip,cevir,oku in [('tam','Sayi','v','strtoll(s,&p,10)'),
                             ('kesir','Ondalik','v','strtod(s,&p)')]:
        IS['json.'+ad+'_oku'] = ('''eşleş json_ayristir(s) { tamam(q) => {
            eşleş q { JsonDeger::'''+tip+'''(v) => { ver '''+cevir+'''; } _ => { ver -1; } }
            } hata(h) => { ver -2; } } ver -3;''',
            'char *p;int64_t z='+oku+';if(*p)abort();DON(z);' if ad=='tam' else
            'char *p;double z=strtod(s,&p);if(*p)abort();DON(bit215(z));','i',ad)
    k, *kalan = IS['json.kesir_oku']
    IS['json.kesir_oku'] = (re.sub(r'ver (-[123]);',r'ver \1.0;',k), *kalan)
    IS['json.tam_yaz'] = ('ver yaz(JsonDeger::Sayi(v215(n)));',
        'char *p=kdl_bolge_ayir(b,24);snprintf(p,24,"%lld",tamsayi215(n));DON(p);','s','tam')
    IS['json.kesir_yaz'] = ('ver kesirli64_kisa(f215(n));',
        'char *p=kdl_bolge_ayir(b,32);snprintf(p,32,"%.15g",kesir215(n));DON(p);','s','kesir')


EK = '''
işlev v215(n: tam32) -> tam64 {
    eğer n == 16 { ver 123; }
    eğer n == 512 { ver -987654321; }
    ver 8123456789123456789;
}
işlev f215(n: tam32) -> kesirli64 {
    eğer n == 16 { ver 1.5; }
    eğer n == 512 { ver -9876.125; }
    ver 123456789.123456;
}
'''
isler()


def kur(d, grup, adlar):
    # 198'in bölge ve karşılaştırma düzenini değiştirmeden yalnız girdi ve örneklem seç.
    kaynak = lig.oku(lig.KOK/'olcu.c')
    kaynak = degistir(kaynak, '    D *x=&dx,*y=&dy;', '#include "girdi215.h"\n    D *x=&dx,*y=&dy;')
    kaynak = degistir(kaynak, 'ns[i][tekrar/2]', 'ns[i][0]')
    kaynak = degistir(kaynak, 'if(strcmp(a.girdi,"yerinde"))tur[k]=boy>=262144?1:262144/boy;',
        'if(strcmp(a.girdi,"yerinde")&&strcmp(a.girdi,"artan")&&strcmp(a.girdi,"azalan")&&strcmp(a.girdi,"yazi"))'
        'tur[k]=(!strcmp(a.girdi,"tam")||!strcmp(a.girdi,"kesir"))?1024:65536/boy;')
    kaynak = degistir(kaynak, 'kos(isler[i],8192,0);kos(isler[i],1048576,0);',
                      'kos(isler[i],2048,0);kos(isler[i],32768,0);')
    lig.yaz(d/'saat.c', kaynak)
    # Metin karşılaştırıcısını üç kolda da aynı glibc qsort sürer.
    yazi = 'metin.sirala' in adlar
    adlar = [ad for ad in adlar if ad!='metin.sirala']
    baslik = lig.baslik(adlar, True)
    if yazi:
        satir = '{"metin.sirala","l","yazi",c_sirala215,k_sirala215,e_sirala215}'
        baslik = degistir(baslik, 'static Satir isler[]={', 'static Satir isler[]={'+satir+',')
        baslik = '#include "sirala215.h"\n'+baslik
    # Kesirli okumada kesir kısmını ve sıfırın işaretini de karşılaştır.
    if 'json.kesir_oku' in adlar:
        for on in ('','eski_'):
            fn = on + 'lig_json_kesir_oku'
            baslik = degistir(baslik, 'extern int64_t '+fn, 'extern double '+fn)
            baslik = degistir(baslik, 'DON('+fn+'(ARG))', 'DON(bit215('+fn+'(ARG)))')
    lig.yaz(d/'isler.h', '#include "karsilik.h"\n#include "karsilik215.h"\n'+baslik)
    ll = []
    for eski in (True, False):
        kod = lig.govde(grup, adlar, eski)
        if 'json.kesir_oku' in adlar:
            kod = re.sub(r'(işlev lig_json_kesir_oku\(.*?\) -> )tam64',r'\1kesirli64',kod)
        yol = lig.derle(d, 'once' if eski else 'sonra', kod + (EK if grup=='metin' else ''))
        if eski:
            lig.ayir(yol)
        ll.append(yol)
    return lig.bagla(*ll, d/'saat.c', '-D_GNU_SOURCE', '-DLIG206', '-I'+str(KOK),
                     '-I'+str(lig.KOK), '-I'+str(KOK.parent/'lig202'),
                     *(['-DDOSYA'] if grup=='dosya' else [])).resolve()


BOYLAR = (64,2048,32768)


def yuk(ad, boy):
    # Sayı satırında düzenek tamponunu değil, karşılaştırılan yazımı bildir.
    if ad == 'metin.sirala':
        return boy
    tur = IS[ad][3]
    if tur == 'tam':
        return len(('123','-987654321','8123456789123456789')[BOYLAR.index(boy)])
    if tur == 'kesir':
        return len(('1.5','-9876.125','123456789.123456')[BOYLAR.index(boy)])
    return boy


def olc(d, desen):
    print('iş\tbayt\tC_ns\ttaban_ns\tson_ns\tC/son_%\ttaban/son',flush=True)
    for grup, liste in GRUP.items():
        adlar = [ad for ad in liste.split() if re.search(desen,ad)]
        if not adlar:
            continue
        exe = kur(d, grup, adlar)
        sonuc = {(ad,n): [] for ad in adlar for n in BOYLAR}
        for _ in range(3):
            for satir in sp.check_output([exe],cwd=d,encoding='utf-8',timeout=90).splitlines():
                ad,n,c,y,e,_ = satir.split()
                sonuc[ad,int(n)].append(tuple(map(float,(c,e,y))))
        for (ad,n),v in sonuc.items():
            if len(v)!=3:
                raise ValueError((ad,n,v))
            c,e,y = map(min,zip(*v))
            print(ad,yuk(ad,n),c,e,y,f'{100*c/y:.2f}',f'{e/y:.3f}',sep='\t',flush=True)


if __name__ == '__main__':
    lig.sinirla()
    if hasattr(os,'sched_getaffinity'):
        os.sched_setaffinity(0,{max(os.sched_getaffinity(0))})
        print(os.sched_getaffinity(0),os.getloadavg(),file=sys.stderr)
    with tempfile.TemporaryDirectory(dir='build',prefix='lig215-') as td:
        olc(Path(td),sys.argv[1] if len(sys.argv)>1 else '.')
