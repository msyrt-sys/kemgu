"""RAM panelinde 10000 olay boyunca her ekranı eksiksiz karşılaştır."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from olc231 import olc
from piksel import govde

D = Path(__file__).parent


def kaynak(s):
    # Gerçek oturumların girişini değiştir, pencere ve yazı gövdelerini koru.
    ilk = s.index('işlev masa_yurut(')
    son = s.index('\n}', ilk)
    s = s[:s.index('{', ilk)+1]+'\n    ver dizi231(olay,baglam,oturumlar);'+s[son:]
    s = olc.degis(s, 'sis_piksel_dikdortgeni(alan,taban,adim)', 'sun231(alan,taban,adim)')
    s = olc.degis(s, 'sis_piksel_satiri_oku(j olarak tam64,h.taban,', 'oku231(j olarak tam64,h.taban,')
    s = olc.degis(s, 'sakla: mantıksal=tr.olcek', 'sakla: mantıksal=değil eski231() ve tr.olcek')
    s = olc.degis(s, 'eğer olcek==1 ve bas==x ve son==x+8 {', 'eğer değil eski231() ve olcek==1 ve bas==x ve son==x+8 {')
    return s + olc.oku(D/'dizi.kem.in')


def eski_cizim(s, taban):
    # Yalnız tam panelin geri çağrılarına tabandaki gövdeleri bağla.
    # Olağan kapı sığ klonda da çalışır, Git geçmişine ihtiyaç duymaz.
    adlar = ('masa_parca_icerik', 'masa_parca_simge', 'masa_simge_satiri',
             'term_gorunum', 'term_govde', 'term_glif_ciz', 'masa_satir_doldur', 'masa_doldur')
    eski = ''.join(govde(taban, ad) for ad in adlar)
    for ad in adlar:
        eski = eski.replace(ad+'(', 'eski231_'+ad+'(')
    yer = 'masa_satir_doldur,masa_parca_icerik,masa_parca_simge);'
    i = s.index('işlev dizi231(')
    return s[:i]+olc.degis(s[i:], yer, 'eski231_'+yer.replace(',', ',eski231_'))+eski


def hazirla(w, taban=None):
    p = w/'masaustu.kem'
    elf = w/'masaustu.elf'
    s = kaynak(olc.oku(olc.KAYNAK))
    if taban:
        s = eski_cizim(s, olc.oku(taban))
    p.write_text(s, encoding='utf-8', newline='')
    olc.m.derle('build/codegen', p, elf, arm=True)
    return elf.read_bytes()


def kos(w, elf):
    with olc.m.kabuk_ac(w/'q', Path('build/kem_os.img'), dosyalar={'bin': {'d.elf': elf}}) as (c, _, _):
        c.komut('baslat d terminal 2', b'10000\n', sure=55)
        c.komut('sonuc', b'0\n')
    print('DIZI231 OK 10000 ekran')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--taban', type=Path, help='Eski masaustu.kem ile tam çizim')
    a = p.parse_args()
    with TemporaryDirectory(dir='build', prefix='d231-') as td:
        w = Path(td).resolve()
        kos(w, hazirla(w, a.taban))
