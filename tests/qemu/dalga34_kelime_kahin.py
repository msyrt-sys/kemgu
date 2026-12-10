"""QEMU klavyesi ve bağımsız PSF ile kelime avı ızgarasını ve skoru oku."""
from itertools import product
from pathlib import Path
import re
import sys

from dalga12_kahin import boot, wait_for
from psf_kahin import font_yukle, glif_ciz, screendump
from surec_imaj import imajlar
from surec_kahin import SurecConsole

ON = bytes.fromhex('e8eef2')
YESIL = bytes.fromhex('39725c')
SOZ = 'KEMGU'


def glifler():
    font=font_yukle()
    arsiv={}
    for h in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789':
        p=[0]*128
        glif_ciz(p,8,16,font,0,0,ord(h),1,0)
        arsiv[tuple(p)]=h
    assert len(arsiv)==36
    return arsiv


def oku(w,q,arsiv):
    gen,yuk,rgb=screendump(q.f,w/'kelime-avi.ppm',q.response)

    def hucre(x,y):
        return tuple(
            rgb[((y*16+j)*gen+x*8+i)*3:((y*16+j)*gen+x*8+i)*3+3]
            for j in range(16) for i in range(8))

    def harf(x,y):
        return arsiv.get(tuple(int(p==ON) for p in hucre(x,y)))

    assert gen>=550 and yuk>=272
    harfler=tuple(tuple(harf(6+2*x,4+y) for x in range(10)) for y in range(10))
    puan=harf(36,11)
    if any(h is None for satir in harfler for h in satir) or puan not in set('0123456789'):
        return None
    yesiller = {(x,y) for x,y in product(range(10),repeat=2) if YESIL in hucre(6+2*x,4+y)}
    return harfler, int(puan), yesiller


def ara(izgara,kelime):
    adim=len(kelime)-1
    for x,y,dx,dy in product(range(10),range(10),(-1,0,1),(-1,0,1)):
        son=(x+adim*dx,y+adim*dy)
        if (dx or dy) and all(0<=i<10 for i in son):
            if ''.join(izgara[y+i*dy][x+i*dx] for i in range(adim+1))==kelime:
                return (x,y),son
    raise AssertionError((izgara,kelime))


def kos(w):
    u,n,s=imajlar(w, {'kelime_avi.elf':(w/'kelime_avi.elf').read_bytes()})
    with boot(w,u[0],n,s,ag_aygitlari=('-nic','none')) as (q,p,seri):
        c=SurecConsole(w,q,p,seri)
        def gecersiz(ham):
            assert b'kelime_avi [tohum]' in ham and b'cikis=2]' in ham,ham
        c.run('kelime_avi yanlis',gecersiz)
        arsiv=glifler()

        def ac(komut):
            bas=len(c.output())
            c.input(komut)
            ilk=wait_for(p,lambda: oku(w,q,arsiv),seconds=12)
            assert ilk[1:]==(0,set()),ilk
            return bas,ilk[0]

        def kapat(bas):
            c.vurus('esc')
            wait_for(p,lambda: re.search(rb'\[kelime_avi\.elf pid=\d+ cikis=0\]\nKABUK_HAZIR\n',
                                         c.output()[bas:]),seconds=10)
            c.expected=c.output()

        bas,izgara=ac('kelime_avi 5')
        for k in ('KEMGU','BILGI','AGAC','YILDIZ'):
            ara(izgara,k)
        x,y=0,0

        def git(hedef):
            nonlocal x,y
            a,b=hedef
            for _ in range(abs(a-x)):
                c.vurus('right' if a>x else 'left')
            for _ in range(abs(b-y)):
                c.vurus('down' if b>y else 'up')
            x,y=a,b

        c.vurus('spc')
        c.vurus('spc')
        wait_for(p, lambda: oku(w,q,arsiv)[1]==0)
        a,b=ara(izgara,SOZ)
        git(a)
        c.vurus('spc')
        git(b)
        c.vurus('spc')
        wait_for(p,lambda: (res:=oku(w,q,arsiv)) and res[1]==5 and len(res[2])==4)
        c.vurus('spc')
        git(a)
        c.vurus('spc')
        c.vurus('right' if x<9 else 'left')
        wait_for(p,lambda: (res:=oku(w,q,arsiv)) and res[1]==5 and len(res[2])>=4)
        kapat(bas)
        bas,tekrar=ac('kelime_avi 5')
        assert tekrar==izgara
        kapat(bas)
        bas,farkli=ac('kelime_avi 6')
        assert farkli!=izgara
        kapat(bas)
        c.shutdown()
    print('Kelime avı: 100 PSF glifi, dört kelime, ters tekrar, skor ve iki tohum doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
