"""Özgün gövde ile aynı girdide tam çıktı, yerinde yazım ve hata eşliği."""
from pathlib import Path
import argparse
import subprocess as sp
import tempfile

from olcum import KOK, MODUL, degistir, lig

MODUL = dict(MODUL,metin='metin',json='json',regex='regex')
KOD = {
    'json': '''
işlev yaz215(x: tam64) -> metin { ver yaz(JsonDeger::Sayi(x)); }
işlev oku215(s: metin) -> metin {
    eşleş json_ayristir(s) {
        tamam(q) => {
            eşleş q {
                JsonDeger::Sayi(v) => { ver metin_birlestir("t",tam_metin(v)); }
                JsonDeger::Ondalik(x) => { ver metin_birlestir("k",kesirli_metin(x)); }
                _ => { ver metin_birlestir("j",yaz(q)); }
            }
        }
        hata(h) => { ver metin_birlestir("h",h); }
    }
    ver "";
}
işlev ondalik215(s: metin) -> kesirli64 {
    eşleş json_ayristir(s) {
        tamam(q) => { eşleş json_ondalik_al(q) { değer(x) => { ver x; } hiç => { ver 0.0; } } }
        hata(h) => { ver 0.0; }
    }
    ver 0.0;
}
''',
    'metin': '''
işlev ilk215(s: metin, p: metin) -> tam32 {
    eşleş indeks(s,p) { değer(j) => { ver j; } hiç => { ver -1; } }
    ver -2;
}
''',
    'sayi': '''
işlev sirala215(x: Dizi<tam32>) -> Dizi<tam32> { ver hizli_sirala(x); }
işlev kesir215(x: Dizi<kesirli64>) -> Dizi<kesirli64> { ver hizli_sirala(x); }
''',
    'dizi': '''
işlev bul215(x: Dizi<tam32>, h: tam32) -> tam32 {
    eşleş eslem_indeks(x,h) { değer(j) => { ver j; } hiç => { ver -1; } }
    ver -2;
}
işlev tek215(x: Dizi<tam32>) -> Dizi<tam32> { ver benzersiz(x); }
işlev uye215(x: Dizi<tam32>, y: tam32) -> mantıksal { ver icerir(x,y); }
işlev uyem215(x: Dizi<metin>, y: metin) -> mantıksal { ver icerir(x,y); }
işlev uyef215(x: Dizi<kesirli64>, y: kesirli64) -> mantıksal { ver icerir(x,y); }
''',
}
BOZ = {'json': [
    ('yaz215','d[i] = çift[k * 2 + 1];\n    eğer k >=', 'd[i] = 48;\n    eğer k >='),
    ('oku215','son == 8 ve ilk == bas','son == 7 ve ilk == bas'),
    ('oku215','ilk != 0 { m = 0 - m; }','ilk != 0 { m = m; }'),
    ('oku215','ilk != 0 { x = -x; }','ilk != 0 { x = x; }'),
    ('kesirli64_kisa','i != boy + e {','i != boy + e + 1 {'),
], 'metin': [
    ('ilk215','metin_bayt(s, 127) == 0 ve değil metin_icerir(s, alt) { ver hiç;',
     'metin_bayt(s, 127) == 0 ve değil metin_icerir(s, alt) { ver değer(0);'),
    ('sozluk_karsilastir','ilk < öteki { ver -1;', 'ilk < öteki { ver 1;'),
    ('kucukharf','metin_duz_harf(s, 73)','metin_duz_harf(s, 105)'),
    ('buyukharf','metin_duz_harf(s, 105)','metin_duz_harf(s, 73)'),
    ('bol_metin','baş = i + 1;\n                i = baş;', 'baş = i;\n                i = i + 1;'),
    ('birlestir_liste','dizi_ekle(d, kaynak[i]);','dizi_ekle(d, kaynak[0]);'),
    ('tekrarla','tur < n {\n                değişken i = 0;', 'tur < n - 1 {\n                değişken i = 0;'),
    ('kod_noktalari','vektor_min(v) >= 0 { son = dene; }','vektor_min(v) >= 0 { son = dene - 1; dene = son + 1; i = i + 1; }'),
], 'sayi': [
    ('sirala215','xs[sağ] = t;', 'xs[sağ] = xs[sol];'),
    ('kesir215','xs[j - 1] <= xs[j]', 'değil (xs[j] < xs[j - 1])'),
    ('ist_sirala_kopya','konum, 24, 128);','konum, 24, 0);'),
], 'dizi': [
    ('uye215','a veya b veya c veya d veya e veya f veya g veya h { ver doğru;',
     'a veya b veya c veya d veya e veya f veya g { ver doğru;'),
    ('bul215','eğer c { ver değer(i + 2); }','eğer c { ver değer(i + 1); }'),
    ('tablo_var_mi','eş | vektor_esit(h, sıfırlar)','vektor_esit(h, sıfırlar)'),
]}


def kur(d, grup, boz=None):
    dosyalar = []
    for eski in (True,False):
        kod = '\n'.join(lig.kaynak(mod,eski) for mod in MODUL[grup].split())
        if boz and not eski:
            kod = degistir(kod,*boz)
        ll = lig.derle(d,grup+str(int(eski)),kod+'\n'+KOD[grup])
        if eski:
            lig.ayir(ll)
        dosyalar.append(ll)
    return lig.bagla(*dosyalar,'-D'+grup.upper(),KOK/'eslik.c').resolve()


def dene(d, grup, adet, sabotaj):
    exe = kur(d,grup)
    sp.run([exe,str(adet)],cwd=d,check=True,timeout=540)
    if sabotaj:
        for ad,a,b in BOZ[grup]:
            exe = kur(d,grup,(a,b))
            p = sp.run([exe,'512'],cwd=d,capture_output=True,encoding='utf-8',timeout=30)
            if p.returncode != 3 or not p.stderr.startswith('FARK '+ad+' '):
                raise ValueError((ad,p.returncode,p.stderr))
            print('KIRMIZI',a,p.stderr.strip(),flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('grup',nargs='*')
    p.add_argument('--adet',type=int,default=1000000)
    p.add_argument('--boz',action='store_true')
    a = p.parse_args()
    lig.sinirla()
    with tempfile.TemporaryDirectory(dir='build',prefix='esle215-') as td:
        for grup in a.grup or KOD:
            dene(Path(td),grup,a.adet,a.boz)
