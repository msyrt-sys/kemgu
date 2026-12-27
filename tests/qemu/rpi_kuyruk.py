"""Pi bakım kabuğunda iki imajı ve aynı dinamik kuyruğu doğrula."""
import argparse
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
from tempfile import TemporaryDirectory

from rpi import agac, bekle, komut, makine
from rpi_derle import pi_derle, paketle
from rpi_qmp import bellek, semboller


def karsilastir(urun, deney, elf):
    # Adres ve komutu nesne dökümünden al. Tüm ham imajda bunun dışında tek bayt değişemez.
    dokum = subprocess.check_output(['llvm-objdump', '-d', '--no-show-raw-insn', elf], text=True)
    kod = {int(a, 16): s.split() for a, s in re.findall(r'^\s*([0-9a-f]+):\s+(.+)$', dokum, re.M)}
    sim = semboller(elf)
    assert 'cekirdek1_isi' not in sim and 'kuyrugu_isle' in sim
    yerler = {a for a, s in kod.items() if s[0] == 'dc' and s[1] in ('ivac,', 'civac,')}
    assert {kod[a][1] for a in yerler} == {'ivac,', 'civac,'} and sim['pi_ilk_dc'] in yerler
    assert {'ldaxr', 'stxr', 'stlr'} <= {s[0] for s in kod.values()}
    beklenen = bytearray(urun.read_bytes())
    for a in yerler:
        assert kod[a+4] == ['dsb', 'sy']
        # llvm-mc -triple=aarch64 -show-encoding ile NOP kodu.
        struct.pack_into('<II', beklenen, a-sim['_start'], 0xd503201f, 0xd503201f)
    if deney.read_bytes() != beklenen:
        raise ValueError('İmaj farkı DC/DSB → NOP çiftleriyle sınırlı değil')
    print('Pi imaj farkı', len(yerler), 'DC/DSB çifti', flush=True)


def calistir(w, imaj, deney, *, kart=3, ek=()):
    sim = semboller(w/'pi.elf')
    with makine(w, imaj, agac(kart), ek, kart=kart) as (q, p, seri):
        acilis = bekle('Pi istemi', seri.read_bytes, lambda b: b.endswith(b'pi> '), surec=p)
        assert acilis.count(b'KEMGU EL') == 1 and b'CPU 4\r\n' in acilis, acilis
        assert acilis.count(b'DENEY BARIYERSIZ\r\n') == int(deney)
        assert len(q.call('query-cpus-fast')) == 4
        assert f'PLATFORM Pi {kart}\r\n'.encode() in acilis
        assert b'yardim | donanim rapor' in komut(p, seri, b'yardim')
        assert b'CPU 4\r\n' in komut(p, seri, b'donanim rapor')
        for ad in (b'kuyruk', b'smp_queue'):
            yanit = komut(p, seri, ad)
            m = re.fullmatch(ad+rb'\r\nKUYRUK tur=(\d+) kayip=(\d+) yinelenen=(\d+) sira=(\d+) '
                             rb'us=(\d+) toplam=(\d+) eksik_cpu=(\d+)\r\npi> ', yanit)
            assert m, yanit
            tur, kayip, tekrar, sira, sure, toplam, eksik = map(int, m.groups())
            rapor = struct.unpack('<10Q', bellek(q, w, sim['pi_sonuc'], 80))
            assert rapor[:5] == (tur, kayip, tekrar, sira, toplam) and rapor[9] == eksik
            assert tur == 32 and sure > 0 and min(rapor[5:9]) > 0, rapor
            if not deney:
                assert kayip == tekrar == sira == eksik == 0
                assert toplam == tur*sum(i*i for i in range(40)) and sum(rapor[5:9]) == tur*40
            print('deney' if deney else 'ürün', yanit.splitlines()[1].decode(), rapor[5:9], flush=True)


def uret(w, hedef):
    imajlar = []
    for deney, ad in enumerate(('urun', 'deney')):
        d = w/ad
        d.mkdir()
        imaj = pi_derle(d, 'build/codegen', deney=bool(deney))
        imajlar.append(paketle(imaj, hedef/ad))
    karsilastir(*imajlar, w/'urun/pi.elf')
    return imajlar


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--paket', action='store_true')
    a = p.parse_args()
    if os.name == 'nt' or not shutil.which('llvm-objdump') or (not a.paket and not shutil.which('qemu-system-aarch64')):
        if a.paket:
            p.error('Paket için POSIX ve LLVM araçları gerekli')
        print('ATLANDI (POSIX, LLVM veya QEMU yok): Pi kuyruk')
        return
    with TemporaryDirectory(dir='build', prefix='pi87-') as td:
        w = Path(td).resolve()
        hedef = Path('build/pi87') if a.paket else w/'paket'
        hedef.mkdir(exist_ok=True)
        imajlar = uret(w, hedef)
        if a.paket:
            print(*imajlar)
            return
        for deney, imaj in enumerate(imajlar):
            calistir(w/imaj.parent.name, imaj, bool(deney))


if __name__ == '__main__':
    main()
