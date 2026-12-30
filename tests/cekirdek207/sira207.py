"""BSP hizmeti, AP işçileri ve seri ön plan."""
from contextlib import contextmanager
import os
from pathlib import Path
import re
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


def sira(w, pc, elf, cpu):
    with ac(w/str(cpu), pc, elf, cpu) as (c, uart):
        once = c.sayi('kxs_pid_son')
        baslat(uart, cpu)
        ham = bitti(uart)
        assert b'SIRA207 12\n' in ham
        assert c.sayi('kxs_pid_son') == once+13
        assert c.sayi('ks_boru_uyku') == c.sayi('kxs_havuz_dolu') == 0
        print('SIRA207 OK', cpu, flush=True)
        for ad in ('hata', 'sar', 'adil', 'udp', 'veri', 'kapat'):
            baslat(uart, ad)
            bitti(uart)
            assert c.sayi('ks_boru_uyku') == c.sayi('kxs_havuz_dolu') == 0
        baslat(uart, 'iptal')
        uart.bekle(b'IPTAL207\n')
        bekle('boru beklemesi', lambda: c.sayi('ks_boru_uyku'), surec=c.p)
        uart.gonder(b'\x03')
        ham = uart.bekle(b'KABUK_HAZIR\n', 8)
        assert ham == b'^C\nKABUK_HAZIR\n', ham
        assert seri_komut(uart, 'sonuc') == b'\n143\nKABUK_HAZIR\n'
        assert c.sayi('ks_boru_uyku') == c.sayi('kxs_havuz_dolu') == 0
        print('DAVRANIS207 OK', cpu, flush=True)


if __name__ == '__main__':
    os.environ['KEMGU_HIZLANDIRICI'] = 'tcg'
    with TemporaryDirectory(dir='build', prefix='s207-') as td:
        w = Path(td).resolve()
        elf = sinama(w)
        for cpu in (2, 4):
            sira(w, Path('build/onbellek197_pc'), elf, cpu)
