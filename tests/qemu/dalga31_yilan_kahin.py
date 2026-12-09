"""Yılanın GOP karesini ve QMP klavyesiyle durum geçişlerini denetler."""
import os
from pathlib import Path
import subprocess
import sys

from boru_kahin import BoruConsole
from dalga12_kahin import boot, wait_for
from duzenle_kahin import tamam, tus
from psf_kahin import font_yukle, glif_ciz, screendump
from surec_imaj import imajlar


def ekran(c, bas, govde, yem, skor, bitti=False, rekor=None):
    font = font_yukle()
    renkler = {yer: 0x258869 for yer in govde}
    renkler[bas] = 0xc94b51 if bitti else 0x73d993
    renkler[yem] = 0xf29e4c
    satirlar = [b''.join(renkler.get((x, y), 0x102033).to_bytes(3, 'big') * 10
                         for x in range(20))
                for y in range(12)]
    sk_yazisi = f'Skor {skor}' if rekor is None else f'Skor {skor}  Rekor {rekor}'
    metin_gen = len(sk_yazisi) * 8
    metin = [0] * (metin_gen * 16)
    for i, harf in enumerate(sk_yazisi):
        glif_ciz(metin, metin_gen, 16, font, i * 8, 0, ord(harf), 0xffffff, 0)
    metin = [b''.join(v.to_bytes(3, 'big') for v in metin[y*metin_gen:(y+1)*metin_gen])
             for y in range(16)]

    def denetle():
        w, h, px = screendump(c.q.f, c.w / 'yilan.ppm', c.q.response)
        assert w >= 200 and h >= 152
        adim = 3 * w
        return (all(px[y*adim:y*adim + 3 * metin_gen] == metin[y] for y in range(16))
                and all(px[y*adim:y*adim + 600] == satirlar[(y - 32) // 10]
                        for y in range(32, 152)))

    try:
        wait_for(c.p, denetle, seconds=7)
    except AssertionError as hata:
        raise AssertionError((bas, govde, yem, skor, bitti, c.output()[-240:])) from hata


def kos(w):
    elf = w / 'yilan.elf'
    subprocess.run([sys.executable, 'tests/qemu/surec_elf.py', str(elf),
                    '--kaynak', 'test/kullanici/yilan.kem',
                    '--derleyici', os.environ['SUREC_KAHIN_DERLEYICI']], check=True)
    u, n, s = imajlar(w, {elf.name: elf.read_bytes()})
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = BoruConsole(w, q, p, seri)
        c.run('yilan fazla', b'yilan arguman almaz\n[yilan.elf pid=1 cikis=2]\n')
        c.input('yilan')
        ilk = ((7, 5), [(6, 5), (5, 5)], (8, 5), 0)
        ekran(c, *ilk)
        tus(c, 'ret')
        tus(c, 'left')
        ekran(c, (8, 5), [(7, 5), (6, 5), (5, 5)], (9, 4), 1)
        tus(c, 'down')
        ekran(c, (8, 6), [(8, 5), (7, 5), (6, 5)], (9, 4), 1)
        ekran(c, (8, 11), [(8, 10), (8, 9), (8, 8)], (9, 4), 1, bitti=True)
        tus(c, 'ret')
        ekran(c, *ilk)
        tus(c, 'q')
        tamam(c, 'yilan', 2)
    print('İlk kare, puan, QMP yön değişimi, duvar çarpması ve yeniden başlama doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
