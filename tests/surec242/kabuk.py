"""Gerçek kabukta sabit tohumlu komut dizileri. Her sıra tek bir çıktı etiketi üretir."""
import argparse
import hashlib
import os
from pathlib import Path
import random
import struct
import subprocess
from tempfile import TemporaryDirectory

from olc242 import D, PC, Console, SeriAkis, pc_ac, simgeler


def diziler(n):
    r = random.Random(242)
    for i in range(n):
        a, b = r.randrange(1000), r.randrange(1, 100)
        s = r.choice(['abc', 'çığ', 'İzmir', 'a-b', 'xy', 'a'*32])
        ad = r.choice(['A', 'DEGER', 'K', 'X'])
        et = f'D{i:04d}'
        komut, beklenen = r.choice([
            (f'ayarla {ad}={s}{a}\necho {et} ${ad}', f'{s}{a}'),
            (f'kosul {a} = {b}\necho {et} $?', str(int(a != b))),
            (f'echo {et} $(({a}+{b}))', str(a+b)),
            (f'echo {et} $(echo {s} {a})', f'{s} {a}'),
            (f'echo {et} $(echo $(echo {s}))', s),
            (f'kosul {a} = {a} && echo {et} {s}', s),
            (f'kosul {a} = {a+1} || echo {et} {b}', str(b)),
            (f'echo "{et} {s} {a}"', f'{s} {a}'),
            (f'{ad}=({s} {a})\necho {et} ${{{ad}[1]}}', str(a)),
            (f'echo {et}   {a} {s}   ', f'{a} {s}'),
            (f'echo "{et}   {a} {s}   "', f'  {a} {s}   '),
            (f'echo {et} $(kimlik)', 'kok 0 0'),
            (f'ayarla {ad}=echo\n${ad} {et} {s}', s),
            (f'takma kisa=echo $1 $2\nkisa {et} {b}', str(b)),
            (f'echo "{et} $(echo)"', ''),
        ])
        yield komut, f'{et} {beklenen}\n'.encode()


def sayac(w, pc):
    tablo = sorted(dict(simgeler(pc/'k.elf')).items())
    yol = w/'say'
    with yol.open('wb') as f:
        f.write(bytes(24))
        for (a, _), (b, _) in zip(tablo, tablo[1:]+[(1 << 32, '')]):
            f.write(struct.pack('=3Q', a, b, 0))
    so = w/'say.so'
    subprocess.run(['cc', '-O2', '-shared', '-Wall', '-Werror', '-fPIC',
                    D.parent/'qemu/say115.c', '-o', so], check=True)

    def oku():
        return {ad: t for (_, ad), (_, _, t) in zip(tablo, struct.iter_unpack('=3Q', yol.read_bytes()[24:]))}
    return ['-plugin', f'{so},yol={yol}'], oku


def kos(w, pc, n, profil):
    os.environ['KEMGU_HIZLANDIRICI'] = 'tcg'
    ek, say = sayac(w, pc) if profil else ([], None)
    satirlar, beklenen = zip(*diziler(n))
    grup = 250
    elf = {f'd{i}.ks': ('\n'.join(satirlar[i:i+grup])+'\n').encode() for i in range(0, n, grup)}
    d = w/'q'
    ham = bytearray()
    with pc_ac(d, pc, elf, 1, ek, ('-nic', 'none')) as (q, p, seri), seri.open('rb') as f:
        assert len(q.call('query-cpus-fast')) == 1 and not q.call('query-kvm')['enabled']
        c = Console(d, q, p, seri)
        f.seek(0, 2)
        uart = SeriAkis(p, f)
        if profil:
            ilk = say()
        for i, ad in enumerate(elf):
            uart.gonder(f'calistir /diskler/usb0p2/bin/{ad}\r'.encode())
            b = uart.bekle(b'KABUK_HAZIR\n', 30)
            assert b'HATA' not in b, b[:600]
            # İlk satır seri düzenleyicinin tuş yankısıdır.
            gercek = b.split(b'\n')[1:-2]
            hedef = [v[:-1] for v in beklenen[i*grup:(i+1)*grup]]
            assert len(gercek) == len(hedef), (ad, len(gercek), len(hedef), b[-200:])
            for j, (x, y) in enumerate(zip(gercek, hedef)):
                assert x == y, (ad, j, satirlar[i*grup+j], x, y)
            ham.extend(b)
        if profil:
            fark = {k: t-ilk[k] for k, t in say().items() if t>ilk[k]}
            print('profil', sorted(fark.items(), key=lambda x: -x[1])[:15])
            print('kabuk', sum(v for k, v in fark.items() if k.startswith('kb_') or k in ('bm_esit','kem_nul_ara')))
        c.expected = c.output()
        c.shutdown()
    return bytes(ham)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    p = argparse.ArgumentParser()
    p.add_argument('--pc', type=Path, default=PC)
    p.add_argument('--adet', type=int, default=10000)
    p.add_argument('--profil', action='store_true')
    p.add_argument('--kaydet', type=Path)
    a = p.parse_args()
    with TemporaryDirectory(dir='build', prefix='k242-') as td:
        ham = kos(Path(td).resolve(), a.pc, a.adet, a.profil)
        if a.kaydet:
            assert a.kaydet.resolve().is_relative_to(Path('build').resolve())
            a.kaydet.write_bytes(ham)
        print(len(ham), hashlib.sha256(ham).hexdigest())
