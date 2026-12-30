"""Tek vCPU, sıcak çalıştır-bekle ve bir baytlık yankı. Bütün yollar depo kökünden."""
import argparse
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent/'cekirdek207'))
from olc207 import kabuk_ac, pc_ac, Console, SeriAkis, derle207, oku, KOK, govde, simgeler
from olc200 import olc

ADET = dict(surec=8, buyuk=2, cagri=512, boru=64)
PC = Path('build/onbellek197_pc')
ARM = Path('build/kem_os.img')


def programlar(w, arm):
    eski = oku(KOK/'is.kem.in')
    s = govde(eski, 'bildir') + govde(eski, 'bekle186')
    s += govde(eski, 'boru186').split('    i=0;')[0]
    s += '''    eğer sis_kapat(yaz)!=0 veya sis_oku(oku,p,1)!=0 veya sis_kapat(oku)!=0 veya değil bekle186(pid,p) { ver 25; }
    ver 0;
}
'''
    es = oku(KOK/'es.kem.in').split('    i=0;')[0]+'    ver sis_oku(0,p,1);\n}\n'
    s += oku(D/'is.kem.in')
    if arm:
        saat = olc.parca('runtime/kullanici/arm64/parcalar/masaustu.kem', 'masa_profil_saat')
    else:
        saat = olc.parca('runtime/mimari/x86_64/kem_pci_hw.kem', 'bm_tsc_oku')
        saat = saat.replace('bm_tsc_oku', 'masa_profil_saat')
        s = s.replace('/ev/', '/diskler/usb0p2/')
    elf = derle207(w, arm, {'is': saat+s, 'bos': oku(KOK/'bos.kem.in'),
                            'es': es, 'mb': oku(D/'mb.kem.in')})
    b = bytearray(elf['mb.elf'])
    ph, = struct.unpack_from('<Q', b, 32)
    n, = struct.unpack_from('<H', b, 56)
    son = ph+56*n
    assert len(b) <= 65536 and b[son:son+56] == bytes(56)
    struct.pack_into('<H', b, 56, n+1)
    boy = 2**20-65536
    struct.pack_into('<II6Q', b, son, 1, 4, 65536, 0x54300000, 0x54300000, boy, boy, 4096)
    b.extend(bytes(65536-len(b)))
    for i in range(240):
        b.extend(bytes([i+1])*4095+bytes([255-i]))
    assert len(b) == 2**20
    elf['mb.elf'] = bytes(b)
    bos = elf['bos.elf']
    elf['kisa.elf'] = bos[:63]
    elf['makine.elf'] = bos[:18]+struct.pack('<H', 62 if arm else 183)+bos[20:]
    # Geçerli ELF planı, süreç sözleşmesinde olmayan X izni (R yok).
    ph, = struct.unpack_from('<Q', bos, 32)
    n, = struct.unpack_from('<H', bos, 56)
    ilk, = [i for i in range(ph, ph+56*n, 56) if bos[i:i+8] == struct.pack('<II', 1, 5)]
    elf['izin.elf'] = bos[:ilk+4]+struct.pack('<I', 1)+bos[ilk+8:]
    return elf


def sayac(w, kernel=None):
    # Çocuklar aynı adresleri kullanır. Yanlış simge atfetmemek için kullanıcı tek kovada.
    simge = {0: 'kullanici', 1 << 63: 'linux'} if not kernel else {
        0: '?', **dict(simgeler(kernel)), 0x54200000: 'kullanici'}
    tab = sorted(simge)
    yol = w/'say'
    with yol.open('wb') as f:
        f.write(struct.pack(f'={3+len(tab)}Q', 0, len(tab), len(ADET), *tab))
        f.truncate(8*(3+(1+len(ADET))*len(tab)))
    so = w/'say.so'
    subprocess.run(['cc', '-O2', '-shared', '-Wall', '-Werror', '-fPIC',
                    D.parent/'cekirdek207/say207.c', '-o', so], check=True)

    def sonuc():
        veri = yol.read_bytes()
        assert struct.unpack_from('=Q', veri)[0] == 2*len(ADET), veri[:24]
        d = {}
        for i, ad in enumerate(ADET):
            v = struct.unpack_from(f'={len(tab)}Q', veri, 8*(3+(i+1)*len(tab)))
            assert 0 < v[tab.index(0x54200000 if kernel else 0)] < sum(v)
            d[ad] = {simge[a]: n for a, n in zip(tab, v) if n}
            assert sum(d[ad].values()) == sum(v)
        return d
    return ['-plugin', f'{so},yol={yol}'], sonuc


def dene(w, arm, pc=PC, imaj=ARM):
    os.environ['KEMGU_HIZLANDIRICI'] = 'tcg'
    elf = programlar(w, arm)
    ek, sonuc = sayac(w, imaj.with_suffix('.elf') if arm else pc/'k.elf')
    d = w/'q'
    if arm:
        with kabuk_ac(d, imaj, dosyalar={'bin': elf}, ek=['-no-reboot', *ek]) as (c, q, _):
            assert len(q.call('query-cpus-fast')) == 1 and not q.call('query-kvm')['enabled']
            ham = c.komut('baslat is', sure=35)
            assert c.komut('sonuc') == b'0\n', (ham, c.seri.read_bytes()[-400:])
    else:
        with pc_ac(d, pc, elf, 1, ek, ('-nic', 'none')) as (q, p, seri), seri.open('rb') as f:
            assert len(q.call('query-cpus-fast')) == 1 and not q.call('query-kvm')['enabled']
            c = Console(d, q, p, seri)
            f.seek(0, 2)
            uart = SeriAkis(p, f)
            uart.gonder(b'calistir /diskler/usb0p2/bin/is.elf\r')
            ham = uart.bekle(b'KABUK_HAZIR\n', 35)
            assert re.search(rb'\[is.elf pid=\d+ cikis=0\]\nKABUK_HAZIR\n$', ham), ham
            # Yalnız adla ve uzantı ile arama. Alt dizindeki dosyayı
            # açar, bulunmayan komutta aynı önbelleği kullanamaz.
            for ad in ('bos', 'bos.elf', 'bilinmeyen242'):
                uart.gonder(f'baslat {ad}\r'.encode())
                cevap = uart.bekle(b'KABUK_HAZIR\n', 10)
                if ad.startswith('bos'):
                    assert re.search(rb'\[bos.elf pid=\d+ cikis=0\]\nKABUK_HAZIR\n$', cevap), cevap
                else:
                    assert b'bilinmeyen komut' in cevap and b'cikis=' not in cevap, cevap
            c.expected = c.output()
            c.shutdown()
    assert re.findall(rb'^(\w+) [1-9]\d*$', ham, re.M) == [k.encode() for k in ADET], ham
    return sonuc()


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    p = argparse.ArgumentParser()
    p.add_argument('mimari', choices=['arm64', 'x86_64'])
    p.add_argument('--linux', type=Path)
    p.add_argument('--tur', type=int, default=1)
    a = p.parse_args()
    for _ in range(a.tur):
        with TemporaryDirectory(dir='build', prefix='s242-') as td:
            w = Path(td).resolve()
            arm = a.mimari == 'arm64'
            if a.linux:
                from linux242 import linux
                v = linux(w, arm, a.linux)
            else:
                v = dene(w, arm)
            print(json.dumps(v), flush=True)
