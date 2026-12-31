"""Bağlama, tek baytlık yankı ve kapatma çağrılarını ayrı say."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os
import re
import socket
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/ag227')
from olc227 import kaynak, q, OKU

EVRE = ('kur', 'yanki', 'kapat')


def sun(t):
    for i in range(16):
        with t.accept()[0] as s:
            s.settimeout(10)
            b = s.recv(1)
            assert b == bytes([i])
            s.sendall(b)


def kos(w, pc):
    os.environ['KEMGU_HIZLANDIRICI'] = 'tcg'
    kod = kaynak(False)+OKU(Path(__file__).with_suffix('.kem.in'))
    elf = q.derle207(w, False, {'is': kod})
    q.IS = list(EVRE)*16
    ek, say = q.sayac(w, pc/'k.elf')
    with socket.create_server(('127.0.0.1', 0)) as t, ThreadPoolExecutor(1) as havuz:
        t.settimeout(10)
        yon = f'guestfwd=tcp:10.0.2.100:9213-cmd:nc -N 127.0.0.1 {t.getsockname()[1]}'
        ag = ['-netdev', 'user,id=n0,restrict=on,ipv6=off,'+yon, '-device', 'virtio-net-pci,netdev=n0']
        with q.pc_ac(w/'q', pc, elf, 1, ek, ag) as (m, p, seri), seri.open('rb') as f:
            c = q.Console(w/'q', m, p, seri)
            assert len(m.call('query-cpus-fast')) == 1 and not m.call('query-kvm')['enabled']
            f.seek(0, 2)
            uart = q.SeriAkis(p, f)
            assert b'AG AYAR OK' in q.seri_komut(uart, 'ag ayarla 10.0.2.15/24 10.0.2.2')
            es = havuz.submit(sun, t)
            uart.gonder(b'calistir /diskler/usb0p2/bin/is.elf\r')
            ham = uart.bekle(b'KABUK_HAZIR\n', 30)
            assert re.search(rb'\[is.elf pid=\d+ cikis=0\]\nKABUK_HAZIR\n$', ham), ham[-300:]
            es.result(timeout=3)
            c.expected = c.output()
            c.shutdown()
    v = list(say())
    assert [a for a, _ in v] == q.IS and all(k > 0 and u > 0 for _, (k, u, _) in v)
    for ad in EVRE:
        print(ad, sum(k+u for a, (k, u, _) in v if a == ad)/16)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    with TemporaryDirectory(dir='build', prefix='e236-') as td:
        kos(Path(td).resolve(), Path(sys.argv[1]))
