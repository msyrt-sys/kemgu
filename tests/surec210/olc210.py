"""Sekiz sıcak çocuğu ayrı ayrı ölç. Tek vCPU, her turda yeni QEMU."""
import argparse
import os
from pathlib import Path
import re
from statistics import median
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent/'cekirdek207'))
from olc207 import kabuk_ac, pc_ac, Console, SeriAkis, derle207, oku, KOK, govde, simgeler
from olc200 import olc


def blok_eklenti(w):
    # Dalga 207 tek simge kovası, çekirdek yüksek adresleri dahil.
    subprocess.run(['cc', '-O2', '-Wall', '-Werror', '-shared', '-fPIC',
                    D.parent/'cekirdek207/say207.c', '-o', w/'say.so'], check=True)
    (w/'say').write_bytes(struct.pack('=12Q', 0, 1, 8, *([0]*9)))
    return ['-plugin', f'{w}/say.so,yol={w}/say']


def blok_sonuc(w):
    n, _, _, _, *v = struct.unpack('=12Q', (w/'say').read_bytes())
    assert n == 16 and min(v)>0, (n, v)
    print('TCG', v)
    return sorted(v)[4]


def program(w, arm):
    s = govde(oku(KOK/'is.kem.in'), 'bekle186') + oku(D/'is.kem.in')
    if arm:
        saat = olc.parca('runtime/kullanici/arm64/parcalar/masaustu.kem', 'masa_profil_saat')
        saat += olc.parca('runtime/mimari/arm64/kem_gic_hw.kem', 'kz_cntfrq')
        s = s.replace('    ver 0;', '    kag_satir(metin_birlestir("hz ",tam_metin(kz_cntfrq())));\n    ver 0;')
    else:
        saat = olc.parca('runtime/mimari/x86_64/kem_pci_hw.kem', 'bm_tsc_oku').replace('bm_tsc_oku', 'masa_profil_saat')
        s = s.replace('/ev/', '/diskler/usb0p2/')
    return derle207(w, arm, {'bos': oku(KOK/'bos.kem.in'), 'is': saat+s})


def eklenti(w, arm, kernel):
    topla, = [a for a, ad in simgeler(kernel) if ad == ('ael_kapat' if arm else 'ks_birak')]
    giris, = struct.unpack_from('<Q', (w/'bos.elf').read_bytes(), 24)
    say = w/'say.bin'
    say.write_bytes(struct.pack('=3Q', arm, giris, topla)+bytes(8*(2+8*4*3)))
    so = w/'evre.so'
    subprocess.run(['cc', '-O2', '-Wall', '-Werror', '-shared', '-fPIC', D/'say.c', '-o', so], check=True)
    return ['-plugin', f'{so},yol={say}']


def pencere(w):
    veri = struct.unpack('=101Q', (w/'say.bin').read_bytes())
    assert veri[3:5] == (16, 0), veri
    satir = [veri[i:i+12] for i in range(5, len(veri), 12)]
    for t in satir:
        assert all(t[::3]) and all(t[1::3]) and sum(t[2::3]), t
    return sorted(satir, key=lambda t: sum(t[::3]))[4]


def dene(w, arm, kvm, pc, imaj, cpu):
    os.environ['KEMGU_HIZLANDIRICI'] = 'auto' if kvm else 'tcg'
    elf = program(w, arm)
    ek = [] if kvm else eklenti(w, arm, imaj.with_suffix('.elf') if arm else pc/'k.elf')

    if not kvm and not arm:
        ek.extend(blok_eklenti(w))
    if arm and kvm:
        ek.extend(['-m', '256M'])

    def dogrula(q):
        tek, = q.call('query-cpus-fast')
        assert q.call('query-kvm')['enabled'] == kvm
        if kvm:
            os.sched_setaffinity(tek['thread-id'], {cpu})

    if arm:
        with kabuk_ac(w/'q', imaj, dosyalar={'bin': elf}, ek=['-no-reboot', *ek]) as (c, q, _):
            dogrula(q)
            ham = c.komut('baslat is', sure=40)
            assert c.komut('sonuc') == b'0\n', ham
            hz = int(re.search(rb'^hz (\d+)$', ham, re.M)[1])
    else:
        ag = ('-nic', 'user,model=e1000,restrict=on,ipv6=off')
        with pc_ac(w/'q', pc, elf, 1, ek, ag) as (q, p, seri), seri.open('rb') as f:
            dogrula(q)
            c = Console(w/'q', q, p, seri)
            f.seek(0, 2)
            uart = SeriAkis(p, f)
            uart.gonder(b'calistir /diskler/usb0p2/bin/is.elf\r')
            ham = uart.bekle(b'KABUK_HAZIR\n', 40)
            assert re.search(rb'\[is.elf pid=\d+ cikis=0\]\nKABUK_HAZIR\n$', ham), ham
            hz = int.from_bytes(c.mem(c.symbols['bm_cevrim_us'], 8), 'little')*1000000
            c.expected = c.output()
            c.shutdown()
    n, = re.findall(rb'^surec (\d+)$', ham, re.M)
    assert int(n)>0 and hz>0
    if kvm:
        return int(n)*1e9/hz/8
    t = pencere(w)
    print('başlat / ilk komut / bitir / topla', *t, flush=True)
    if not arm:
        blok = blok_sonuc(w)
        assert abs(blok-sum(t[::3])) < sum(t[::3])//100
        return blok
    return sum(t[::3])


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--arm', action='store_true')
    p.add_argument('--kvm', action='store_true')
    p.add_argument('--pc', type=Path, default=Path('build/onbellek197_pc'))
    p.add_argument('--imaj', type=Path, default=Path('build/kem_os.img'))
    p.add_argument('--cpu', type=int, default=12)
    p.add_argument('--tur', type=int, default=3)
    a = vars(p.parse_args())
    v = []
    for _ in range(a.pop('tur')):
        with TemporaryDirectory(dir='build', prefix='s210-') as d:
            v.append(dene(Path(d).resolve(), **a))
    print('ns' if a['kvm'] else 'komut', v, 'ortanca', median(v))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    main()
