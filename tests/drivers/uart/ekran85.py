"""Tek bir q35 açılışında seri H6 turunu bağımsız QMP kareleriyle karşılaştır."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess

from dalga76 import hazirla, paketle, pxe, gop_kipi, gpt, DATA, oku, ekran, duvar_ornekleri
from dalga33_pencere_kahin import kare, yazi, IC
from hizlandirici import sec
from kabul import tam_hd
from masa_soket import oturum
from masa_ozet import ozetler
from masa_piksel import model
from masa_tam import ILK, RESIM, IZLE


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
    ilk = model(1920, 1080)
    _, _, rgb = duvar_ornekleri()[0]
    resim = b''.join(rgb[y*3//120][x*4//256] for y in range(120) for x in range(256))
    print('q35', hiz, 'seri + GOP 1920x1080', flush=True)
    with oturum(d, cmd, False) as (q, s):
        def gozle(adim, satirlar):
            ad, tur, x, y, _ = adim
            veri = ekran(q, d, 1920, 1080)
            alan = ozetler(veri, 1920, 1080, (1, x, y))
            if satirlar != alan:
                raise ValueError(f'{ad} QMP ve seri farklı: {alan} / {satirlar}')
            # İlk pencereyi, diğer başlıkları ve PNG içeriğini konuğun
            # bildirdiği karmadan bağımsız olarak PSF ve RGB'den de kur.
            if tur == ILK:
                assert alan == ozetler(ilk, 1920, 1080, (1, x, y)), ad
            else:
                beklenen = kare([(2, 0, 0)], 2, (300, 180), {2: []}, gen=320,
                                yuk=200, denetimler=True, basliklar={2: tur})
                baslik = b''.join(beklenen[960*i:960*i+480] for i in range(24))
                assert kesit(veri, x, y, 160, 24) == baslik, ad
            if tur == RESIM:
                assert kesit(veri, x+8, y+28, 256, 120) == resim, ad
            if tur == IZLE:
                # Sayaç satırlarının hemen altındaki sabit süreç sütunları.
                etiket = 'PID   Durum Dilim  Surec'
                gen = len(etiket)*8
                piksel = bytearray(IC * gen * 16)

                def satir(x, y, n, renk):
                    i = 3*(gen*y+x)
                    piksel[i:i+3*n] = renk*n
                yazi(satir, 0, 0, etiket)
                assert kesit(veri, x+8, y+60, gen, 16) == piksel, ad

        q.call('cont')
        tam_hd(s, gozle)
    subprocess.run(['python3', '-B', 'tools/g6/masaustu_denetle.py', '--qemu',
                    '--tam-hd', d/'seri.jsonl'], check=True)


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='gop-') as td:
        w = Path(td).resolve()/'tur'
        hazirla(w, 'kemgu')
        kos(w)
