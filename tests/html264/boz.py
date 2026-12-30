"""Her bozmayı ayrı geçici kaynaktan derle. Yalnız beklenen fark ret sayılır."""
from itertools import zip_longest
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from kapi import bekle, d, derle

BOZ = {
    'baslik': ('h*HTML_BASLIK', '0*HTML_BASLIK'),
    'tarif': ('kat-1,liste[kat-1]+1', 'kat-1,liste[kat-1]+0'),
    'puan': ('ekle(d,124,bicim,bag)', 'ekle(d,33,bicim,bag)'),
    'log': ('iken j<4', 'iken j<3'),
    'bag': ('nitelik(t,"href")', 'nitelik(t,"title")'),
    'sozluk': ('Capa {ad:id,yer:', 'Capa {ad:id,yer:1+'),
    'bulten': ('bul(t,"hidden")>=0', 'bul(t,"hidden")>0'),
}


def bozmalar():
    kaynak = Path('test/kullanici/tarayici/gezin.kem').read_text(encoding='utf-8')
    ana = (d.KOK/'oku.kem.in').read_text(encoding='utf-8').splitlines()
    s = 'kullan drivers::uygulama::html_metin::{ html_belge_satirlari };\n'+kaynak+'\n'.join(ana[2:])
    for ad, (eski, yeni) in BOZ.items():
        assert s.count(eski) == 1, eski
        with TemporaryDirectory(dir='build', prefix='boz264-') as td:
            w = Path(td)
            yol = w/'oku.kem'
            yol.write_text(s.replace(eski, yeni), encoding='utf-8', newline='')
            sayfa = d.EL[ad]
            r = run([derle(w, 'oku', yol)], input=sayfa.encode(), stdout=-1, timeout=3, check=True)
            fark = next(((a, b) for a, b in zip_longest(bekle(d.Duzen(sayfa)), r.stdout.decode().splitlines())
                         if a != b), None)
            assert fark, ad
            print('KIRMIZI', ad, fark)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    bozmalar()
