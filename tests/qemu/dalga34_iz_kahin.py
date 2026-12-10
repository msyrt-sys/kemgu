"""Yalıtık bir programın çağrı numarası, argümanları ve sonuçlarını ölç."""
from pathlib import Path
import re
import sys

from dalga12_kahin import boot
from surec_imaj import imajlar
from surec_kahin import SurecConsole


def kos(w):
    u, n, s = imajlar(w, {'izden.elf': (w/'izden.elf').read_bytes()})
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = SurecConsole(w, q, p, seri)
        c.run('iz', b'HATA iz <on plan komutu>\n')
        c.run('iz olmayan', b'HATA bilinmeyen komut\n')
        pid = c.sayi('kxs_pid_son') + 1

        def denetle(gelen):
            satirlar = re.findall(rb'^IZ (\w+)\((-?\d+),(-?\d+),(-?\d+)\) = (-?\d+)$', gelen, re.M)
            olcum = [(ad.decode(), *map(int, alanlar)) for ad, *alanlar in satirlar]
            assert [ad for ad, *_ in olcum] == ['abi_surumu', 'pid', 'durum', 'oku', 'sis_116', 'yaz', 'cik'], gelen
            assert olcum[0][1:] == (0, 0, 0, 2), olcum
            assert olcum[1][1:] == (0, 0, 0, pid), olcum
            assert olcum[2][1:] == (pid, 0, 0, 0), olcum
            assert olcum[3][1:] == (-1, 0, 0, -9), olcum
            assert olcum[4][1:] == (1, 2, 3, -38), olcum
            assert olcum[5][1] == 1 and olcum[5][2] > 0 and olcum[5][3:] == (12, 12), olcum
            assert olcum[6][1:] == (0, 0, 0, 0), olcum
            assert b'IZDEN TAMAM\n' in gelen and f'[izden.elf pid={pid} cikis=0]\n'.encode() in gelen, gelen

        c.run('iz izden', denetle)
        c.run('izden', f'IZDEN TAMAM\n[izden.elf pid={pid+1} cikis=0]\n'.encode())
        c.shutdown()
    print('Sistem çağrısı izi: 7 çağrı, argüman ve dönüşler ile iz kapsamı doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
