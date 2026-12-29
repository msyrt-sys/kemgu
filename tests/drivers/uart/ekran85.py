"""Tek bir q35 açılışında seri H6 turunu bağımsız QMP kareleriyle karşılaştır."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import masa_tam
import masaustu_denetle
import gorunum139 as r
from masa_model139 import sahne, fiziksel, PID

from dalga76 import hazirla, paketle, pxe, gop_kipi, gpt, DATA, oku, ekran, duvar_ornekleri
from hizlandirici import sec
from kabul import tam_hd
from masa_soket import oturum
from masa_ozet import ozetler
from masa_tam import ILK, RESIM, IZLE, adimlar as seri_adimlari

BOY = (960, 528)
GOP = (1920, 1080)


def adimlar():
    # Olaylar fiziksel, çekirdeğe bildirilen pencere koordinatları mantıksal.
    for ad, tur, _, _, olaylar in seri_adimlari():
        no = 1 if tur == ILK else 3 if tur == RESIM else 2
        _, x, y, _, h = r.pencere(*BOY, no)
        if ad.endswith(' taşı'):
            u, v = x+104, min(y+48, BOY[1]-24-h)
            olaylar = [f'fare {2*i} {2*j} {b}' for i, j, b in (
                (x+32, y+10, 0), (x+32, y+10, 1), (u+32, v+10, 1), (u+32, v+10, 0), (0, 0, 0))]
            x, y = u, v
        elif ad == RESIM+' aç':
            _, sol, ust, _, _ = r.pencere(*BOY, 2)
            olaylar = [f'fare {2*(sol+180)} {2*(ust+104)} {b}' for b in (0, 1, 0)]
            olaylar += ['fare 0 0 0', 'tus 28 0 2 0']
        yield ad, tur, x, y, olaylar


def hedef(adim):
    _, tur, x, y, _ = adim
    no = 1 if tur == ILK else 3 if tur == RESIM else 2
    p = no, x, y, *r.pencere(*BOY, no)[3:]
    return fiziksel(sahne(BOY, p, tur), *GOP).tobytes()


def denetle(adim, gelen):
    ad, _, x, y, _ = adim
    beklenen = ozetler(hedef(adim), *GOP, (1, x, y))
    if gelen != beklenen:
        raise ValueError(f'{ad} seri bölge farkı {gelen} / {beklenen}')


def kesit(veri, x, y, gen, yuk):
    return b''.join(veri[i:i+gen*3] for i in (3*(1920*r+x) for r in range(y, y+yuk)))


def kos(w):
    # Hazır RAM diskinde yalnız test PNG'si ve masaüstü ELF'i gereklidir.
    d = paketle(w, 'kemgu', 'temel')
    cmd = pxe(d, d) + ['-no-reboot']
    assert cmd[cmd.index('-M')+1] == 'q35'
    hiz = sec('x86_64')
    cmd[cmd.index('-accel')+1] = hiz
    cmd[cmd.index('-vga')+1] = 'std'
    gop_kipi(d/'vars.fd', (1920, 1080))
    (d/'veri.fat').write_bytes(oku(d/'rd'))
    gpt(d/'nvme.img', [(d/'veri.fat', 0, DATA)])
    cmd += ['-drive', f'if=none,file={d}/nvme.img,format=raw,id=n',
            '-device', 'nvme,drive=n,serial=K85']
    _, _, rgb = duvar_ornekleri()[0]
    _, _, gen, yuk = r.tuval(*BOY)
    resim = b''.join(rgb[(y//2)*3//yuk][(x//2)*4//gen] for y in range(2*yuk) for x in range(2*gen))
    print('q35', hiz, 'seri + GOP 1920x1080', flush=True)
    with oturum(d, cmd, False) as (q, s):
        def gozle(adim, satirlar):
            ad, tur, x, y, _ = adim
            veri = ekran(q, d, 1920, 1080)
            alan = ozetler(veri, 1920, 1080, (1, x, y))
            if satirlar != alan:
                raise ValueError(f'{ad} QMP ve seri farklı: {alan} / {satirlar}')
            # Seri kesit ölçeklenmediği için gerçek başlık ve araçları da karşılaştır.
            beklenen = hedef(adim)
            x, y = 2*x, 2*y
            assert kesit(veri, x, y, 320, 112) == kesit(beklenen, x, y, 320, 112), ad
            if tur == RESIM:
                assert kesit(veri, x+16, y+128, 2*gen, 2*yuk) == resim, ad
            if tur == IZLE:
                bolge = (x+16, y+192, len(PID)*16, 32)
                assert kesit(veri, *bolge) == kesit(beklenen, *bolge), ad

        q.call('cont')
        with patch.multiple(masa_tam, adimlar=adimlar, denetle=denetle):
            tam_hd(s, gozle)
    with patch.multiple(masa_tam, adimlar=adimlar, denetle=denetle):
        masaustu_denetle.incele(d/'seri.jsonl', qemu=True, tam_hd=True)


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='gop-') as td:
        w = Path(td).resolve()/'tur'
        hazirla(w, 'kemgu')
        kos(w)
