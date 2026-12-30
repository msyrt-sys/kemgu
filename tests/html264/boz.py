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


def masa_boz():
    from masa264 import KAYNAK, degis, kos, oku
    s = oku(KAYNAK)
    for eski, yeni in [
        ('web_kaydir(t,t.konsol.satirlar-3)', 'web_kaydir(t,1)'),
        ('web_bul(t,sis_dize(t.web.aranan))', 'web_bul(t,"zz")'),
        ('(w.bas+w.konum)%WEB_GECMIS,w.kaydir', '(w.bas+w.konum)%WEB_GECMIS,0'),
        ('web_satir(&t.web,t.web.hedef)', 'web_satir(&t.web,0)'),
        ('web_metin_odak(t,(mod&1)!=0)', 'web_metin_odak(t,yanlış)'),
        ('t.web.ileti="Sayfa 64 KiB sınırını aşıyor"; }\n    eğer ok', 't.web.ileti=""; }\n    eğer ok'),
    ]:
        s = degis(s, eski, yeni)
    with TemporaryDirectory(dir='build', prefix='b264-') as td:
        ret = kos(Path(td).resolve(), s, kare=False)
        assert {'sayfa', 'yine', 'geri', 'ileri', 'capa', 'ters', 'buyuk'} <= set(ret), ret
        print('KIRMIZI', *ret)


def sayim_boz():
    from kes import TANIK, denetle
    sayilar = [n for _, n in TANIK]+[3]*100
    for ad, veri in [('eksik', sayilar[:-1]), ('boş', [0]*len(sayilar))]:
        try:
            denetle('\n'.join(map(str, veri)), 100)
        except AssertionError:
            print('KIRMIZI kesme', ad)
        else:
            raise AssertionError(ad)


def kaydirma_boz():
    # Son görünümü okumazsak harf ve satır sayıları yine doğru çıkar.
    # Gerçek kapının üçüncü sayıyla reddettiğini denetle.
    from unittest.mock import patch
    import hiz
    s = (d.KOK/'olc.kem.in').read_text(encoding='utf-8')
    assert s.count('iken k<128') == 1
    with TemporaryDirectory(dir='build', prefix='kay264-') as td:
        w = Path(td)
        p = w/'olc.kem'
        p.write_text(s.replace('iken k<128', 'iken k<127'), encoding='utf-8', newline='')
        with patch.object(hiz, 'derle', lambda w, ad, ek: derle(w, ad, p, ek)):
            try:
                hiz.olc(w, 1)
            except AssertionError as e:
                ad, beklenen, gelen = e.args[0]
                assert ad == 'yazi' and gelen[:2] == beklenen[:2] and 0 < gelen[2] < beklenen[2]
                print('KIRMIZI kaydırma', beklenen[2], gelen[2])
            else:
                raise AssertionError('Son görünüm eksik')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    sayim_boz()
    kaydirma_boz()
    bozmalar()
    masa_boz()
