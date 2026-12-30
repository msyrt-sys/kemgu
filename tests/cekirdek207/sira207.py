"""BSP hizmeti, AP işçileri ve seri ön plan."""
import argparse
from contextlib import contextmanager
import os
from pathlib import Path
import re
import struct
from tempfile import TemporaryDirectory

from olc207 import D, derle207, oku, pc_ac, SeriAkis
from surec_kahin import SurecConsole
from bekle import bekle
from kabuk100 import seri_komut


def sinama(w):
    return derle207(w, False, {'s': oku(D/'sina.kem.in')+oku(D/'davranis.kem.in')})


@contextmanager
def ac(w, pc, elf, cpu):
    with pc_ac(w, pc, elf, cpu, ag=('-nic', 'user,model=e1000,restrict=on,ipv6=off')) as (q, p, seri), seri.open('rb') as f:
        c = SurecConsole(w, q, p, seri)
        assert sorted(a['cpu-index'] for a in q.call('query-cpus-fast')) == list(range(cpu))
        assert not q.call('query-kvm')['enabled']
        f.seek(0, 2)
        yield c, SeriAkis(p, f)


def baslat(uart, ad):
    uart.gonder(f'calistir /diskler/usb0p2/bin/s.elf {ad}\r'.encode())


def bitti(uart, kod=0):
    ham = uart.bekle(b'KABUK_HAZIR\n', 25)
    assert re.search(fr'\[s.elf pid=\d+ cikis={kod}\]\nKABUK_HAZIR\n$'.encode(), ham), ham
    return ham


def durumlar(c, adet):
    # KXS_KAYIT_BOYU ve KXS_DURUM_OFS. Taban çekirdeğinde de aynı alan.
    tab = c.mem(c.symbols['kdl_dilim_tablo'], 272*adet)
    return [struct.unpack_from('<Q', tab, 272*i+160)[0] for i in range(adet)]


def bos(c, taban):
    assert c.sayi('kxs_havuz_dolu') == 0
    if not taban:
        assert c.sayi('ks_boru_uyku') == 0


def sira(w, pc, elf, cpu, taban=False):
    with ac(w/str(cpu), pc, elf, cpu) as (c, uart):
        once = c.sayi('kxs_pid_son')
        baslat(uart, cpu)
        ham = bitti(uart)
        assert b'SIRA207 12\n' in ham
        assert c.sayi('kxs_pid_son') == once+13
        bos(c, taban)
        print('SIRA207 OK', cpu, flush=True)
        for ad in ('hata', 'sar', 'adil', 'dolu', 'udp', 'veri', 'kapat'):
            baslat(uart, ad)
            bitti(uart)
            bos(c, taban)
        baslat(uart, 'iptal')
        uart.bekle(b'IPTAL207\n')
        # Yuva seçimi son PID'yle döner. Ön planda tek canlı süreç var.
        durum = bekle('boru beklemesi', lambda: durumlar(c, 8),
                      lambda d: d.count(8) == 1, sure=8, surec=c.p)
        bit = 1 << durum.index(8)
        assert c.sayi('kxs_havuz_dolu') == bit
        if not taban:
            assert c.sayi('ks_boru_uyku') == bit
        uart.gonder(b'\x03')
        ham = uart.bekle(b'KABUK_HAZIR\n', 8)
        assert ham == b'^C\nKABUK_HAZIR\n', ham
        assert seri_komut(uart, 'sonuc') == b'\n143\nKABUK_HAZIR\n'
        bos(c, taban)
        print('DAVRANIS207 OK', cpu, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    parser = argparse.ArgumentParser()
    parser.add_argument('--taban', type=Path, help='Eski k.elf ve esp dizinini içeren önceden hazırlanmış PC')
    taban = parser.parse_args().taban
    os.environ['KEMGU_HIZLANDIRICI'] = 'tcg'
    with TemporaryDirectory(dir='build', prefix='s207-') as td:
        w = Path(td).resolve()
        elf = sinama(w)
        for cpu in (2, 4):
            sira(w, taban or Path('build/onbellek197_pc'), elf, cpu, taban=taban is not None)
