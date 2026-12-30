"""RAM panelinde 10000 olay boyunca her ekranı eksiksiz karşılaştır."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from olc231 import olc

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


def kos():
    os.environ['KEMGU_HIZLANDIRICI'] = 'tcg'
    with TemporaryDirectory(dir='build', prefix='d231-') as td:
        w = Path(td).resolve()
        p = w/'masaustu.kem'
        elf = w/'masaustu.elf'
        p.write_text(kaynak(olc.oku(olc.KAYNAK)), encoding='utf-8', newline='')
        olc.m.derle('build/codegen', p, elf, arm=True)
        with olc.m.kabuk_ac(w/'q', Path('build/kem_os.img'), dosyalar={'bin': {'d.elf': elf.read_bytes()}}) as (c, _, _):
            c.komut('baslat d terminal 2', b'10000\n', sure=55)
            c.komut('sonuc', b'0\n')
        print('DIZI231 OK 10000 ekran')


if __name__ == '__main__':
    kos()
