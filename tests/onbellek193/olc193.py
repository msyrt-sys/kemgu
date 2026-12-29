"""Dalga 186'nın iş yükünde komut sayımı veya iki tarafta birer ısınma turu."""
import argparse
import os
from pathlib import Path
from statistics import median
import subprocess
from tempfile import TemporaryDirectory

from arm_ramfb_kahin import kabuk_ac
from kapi import io
import olc
from surec_elf import derle
from yas115 import Sayac


def say(w, imaj, elf):
    w.mkdir()
    iz = Sayac(w, imaj.with_suffix('.elf'))
    with kabuk_ac(w/'q', imaj, dosyalar={'bin': elf, **olc.girdi()},
                  ek=('-no-reboot', *iz.ek), ag=olc.AG) as (c, q, _):
        assert len(q.call('query-cpus-fast')) == 1
        for ad in ('cpu', 'disk', 'dizin'):
            once = iz.oku()
            ilk = io(q)
            c.komut('baslat is '+ad, sure=30)
            fark = io(q)-ilk
            print(imaj, ad, sum(iz.fark(once).values()), dict(fark), flush=True)
            c.komut('sonuc', b'0\n')
            if ad == 'dizin':
                assert (fark['wr_operations'], fark['flush_operations']) == (40, 24)


def isin(p, eski, yeni):
    s = p.read_text(encoding='utf-8')
    assert s.count(eski) == 1
    return s.replace(eski, yeni)


def dizin(w, imajlar, cpu, tekrar, elf):
    # Her iki uygulamada da ilk tam turun ardından saati yeniden başlat.
    kaynak = w/'is.kem'
    s = isin(kaynak, 'iken i<8 {\n            değişken f: tam64=sis_ac("/ev/liste"',
             'iken i<9 {\n            eğer i==1 { bas=masa_profil_saat(); }\n'
             '            değişken f: tam64=sis_ac("/ev/liste"')
    kaynak.write_text(s, encoding='utf-8', newline='')
    derle('build/codegen', kaynak, w/'sicak.elf', arm=True)
    elf['is.elf'] = (w/'sicak.elf').read_bytes()
    s = isin(olc.KOK/'linux.c', 'i < 8; i++) {\n        DIR *d',
             'i < 9; i++) {\n        if (i == 1) bas = simdi();\n        DIR *d')
    subprocess.run(['cc', '-O2', '-std=c11', '-Wall', '-Wextra', '-Werror', '-Wpedantic',
                    '-x', 'c', '-', '-o', w/'linux'], input=s.encode(), check=True)
    veriler = olc.girdi()
    olcum = {k: [] for k in [*imajlar, 'Linux']}
    for i in range(tekrar):
        for j, imaj in enumerate(imajlar if i % 2 else reversed(imajlar)):
            yer = w/f'k{i}-{j}'
            t = olc.konuk(yer, elf, veriler, imaj, False, cpu)
            olcum[imaj].append(t['dizin'])
        yer = w/f'l{i}'
        yer.mkdir()
        olcum['Linux'].append(olc.linux(yer, veriler, cpu)['dizin'])
    for ad, d in olcum.items():
        print('Sıcak dizin', ad, d, median(d), median(d)/median(olcum['Linux']))


def main():
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--taban', required=True, type=Path)
    p.add_argument('--cpu', type=int, default=min(os.sched_getaffinity(0)))
    p.add_argument('--tekrar', type=int, default=9)
    p.add_argument('--say', action='store_true')
    a = p.parse_args()
    imajlar = [a.taban, Path('build/kem_os.img')]
    with TemporaryDirectory(dir='build', prefix='olc193-') as td:
        w = Path(td).resolve()
        elf = olc.programlar(w)
        if a.say:
            os.environ['KEMGU_ARM_HIZ'] = 'tcg'
            for j, imaj in enumerate(imajlar):
                say(w/str(j), imaj, elf)
        else:
            assert olc.hizlandirici() == 'kvm' and a.cpu in os.sched_getaffinity(0) and a.tekrar > 0
            dizin(w, imajlar, a.cpu, a.tekrar, elf)


if __name__ == '__main__':
    main()
