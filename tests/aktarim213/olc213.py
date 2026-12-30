"""Tek vCPU, q35, TCG. Yalnız yerel sunucu, QEMU kullanıcı ağı."""
import argparse
from contextlib import contextmanager
from hashlib import sha256
import os
from pathlib import Path
import re
import socket
import struct
import sys
from tempfile import TemporaryDirectory
from threading import Thread

sys.path.insert(0, 'tests/cekirdek207')
import olc207
from olc import parca
from imaj197 import bagla

D = Path(__file__).resolve().parent
IS = ['tur', 'al', 'yaz', 'kisa']


def tam(s, n):
    b = bytearray()
    while len(b) < n:
        p = s.recv(n-len(b))
        assert p, (len(b), n)
        b.extend(p)
    return b


@contextmanager
def sunucu(adet, kisa, model):
    veri = b''.join(struct.pack('<2048Q', *(j*1000000007 for j in range(i, i+2048)))
                    for i in range(0, adet*2048, 2048))
    son = []

    def hizmet():
        with t.accept()[0] as s:
            s.settimeout(45)
            s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            for i in range(16):
                assert tam(s, 1) == bytes([i])
                s.sendall(bytes([i]))
            assert tam(s, 1) == b'*'
            s.sendall(veri)
            b = tam(s, len(veri))
            assert b == veri
            s.sendall(b'\xff')
        for i in range(kisa):
            with t.accept()[0] as s:
                s.settimeout(10)
                b = tam(s, 1)
                assert b == bytes([i % 256])
                s.sendall(b)
        son.append(sha256(veri).hexdigest())

    with socket.create_server(('127.0.0.1', 0)) as t:
        t.settimeout(60)
        th = Thread(target=hizmet, daemon=True)
        th.start()
        yon = f'guestfwd=tcp:10.0.2.100:9213-cmd:nc -N 127.0.0.1 {t.getsockname()[1]}'
        yield ['-netdev', 'user,id=n0,restrict=on,ipv6=off,'+yon,
               '-device', model+',netdev=n0']
        th.join(3)
        assert len(son) == 1
        print('SHA256', son[0])


def kemgu(w, pc, adet, kisa, ag):
    kod = parca('runtime/mimari/x86_64/kem_pci_hw.kem', 'bm_tsc_oku').replace('bm_tsc_oku', 'masa_profil_saat')
    kod += olc207.govde(olc207.oku(olc207.KOK/'is.kem.in'), 'bildir')
    elf = olc207.derle207(w, False, {'is': kod+olc207.oku(D/'akis.kem.in')})
    olc207.IS = IS
    ek, say = olc207.sayac(w, pc/'k.elf')
    d = w/'q'
    with olc207.pc_ac(d, pc, elf, 1, ek, ag) as (q, p, seri), seri.open('rb') as f:
        c = olc207.Console(d, q, p, seri)
        assert len(q.call('query-cpus-fast')) == 1 and not q.call('query-kvm')['enabled']
        f.seek(0, 2)
        uart = olc207.SeriAkis(p, f)
        assert b'AG AYAR OK' in olc207.seri_komut(uart, 'ag ayarla 10.0.2.15/24 10.0.2.2')

        def oku(ad, n=8):
            return int.from_bytes(c.mem(c.symbols[ad], n), 'little', signed=True)

        def durum():
            v = oku('ag_vektor', 4)
            irq = int.from_bytes(c.mem(oku('kesme_tablo')+32*v+8, 8), 'little') if v >= 66 else 0
            return [irq, *(oku('ag_'+s) for s in ('rx_bildirim', 'tx_bildirim', 'rx_sayi', 'tx_sayi', 'atilan'))]

        ilk = durum()
        uart.gonder(f'calistir /diskler/usb0p2/bin/is.elf {adet} {kisa}\r'.encode())
        ham = uart.bekle(b'KABUK_HAZIR\n', 160)
        assert re.search(rb'\[is.elf pid=\d+ cikis=0\]\nKABUK_HAZIR\n$', ham), ham
        print('IRQ RXZ TXZ RX TX düşen', [b-a for a, b in zip(ilk, durum())], ham.splitlines()[-6:])
        c.expected = c.output()
        c.shutdown()
    return dict(say())


def kos(w, pc, model, adet, kisa, linux=None):
    os.environ['KEMGU_HIZLANDIRICI'] = 'tcg'
    with sunucu(adet, kisa, model) as ag:
        if linux:
            from linux import konuk
            v = konuk(w, linux, adet, kisa, ag)
        else:
            v = kemgu(w, pc, adet, kisa, ag)
    for ad, n in zip(IS, [32, adet*16384, adet*16384, 2*kisa]):
        k, u, simge = v[ad]
        assert k > 0 and u > 0
        print(ad, k, u, round((k+u)/n, 4), simge)
    return {ad: sum(v[ad][:2])/n for ad, n in zip(IS, [32, adet*16384, adet*16384, 2*kisa])}


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    p = argparse.ArgumentParser()
    p.add_argument('--pc', type=Path)
    p.add_argument('--linux', type=Path)
    p.add_argument('--model', choices=['virtio-net-pci', 'e1000'], default='virtio-net-pci')
    p.add_argument('--hizli', action='store_true')
    a = p.parse_args()
    with TemporaryDirectory(dir='build', prefix='a213-') as td:
        w = Path(td).resolve()
        if not a.linux and not a.pc:
            a.pc = w/'pc'
            bagla(a.pc)
        kos(w, a.pc, a.model, *((32, 8) if a.hizli else (1024, 1000)), a.linux)
