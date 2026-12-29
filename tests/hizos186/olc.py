"""ARM KVM ve yerel Linux için aynı iş sayıları, süreler ns/iş."""
import argparse
from bisect import bisect_right
from collections import Counter
from contextlib import contextmanager
import os
from pathlib import Path
import re
import socket
import socketserver
from statistics import median
import subprocess
from tempfile import TemporaryDirectory
from threading import Thread

from arm_ramfb_kahin import kabuk_ac
from qemu_arm import hizlandirici
from surec_elf import derle

KOK = Path('tests/hizos186')
IS = {'pid': 8192, 'surec': 8, 'sayfa': 128, 'boru': 64, 'boru_akis': 1,
      'tcp': 16, 'tcp_akis': 1, 'dizin': 8, 'olustur_sil': 4,
      'k_ilk': 1, 'k_tekrar': 1, 'b_ilk': 1, 'b_tekrar': 1}
AG = ('-netdev', 'user,id=n0,ipv6=off', '-device', 'virtio-net-device,netdev=n0')


@contextmanager
def sunucu():
    bitti = []

    class Es(socketserver.BaseRequestHandler):
        def handle(self):
            s = self.request
            s.settimeout(10)
            s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            for i in range(17):
                assert s.recv(1) == bytes([i])
                s.sendall(bytes([i]))
            b = bytearray()
            while len(b) < 32768:
                parca = s.recv(32768-len(b))
                assert parca, len(b)
                b.extend(parca)
            assert b == bytes(range(256))*128
            s.sendall(b'\xff')
            bitti.append(1)

    with socketserver.TCPServer(('127.0.0.1', 0), Es) as t:
        t.timeout = 45
        th = Thread(target=t.handle_request, daemon=True)
        th.start()
        yield t.server_address[1]
        th.join(2)
        assert bitti == [1]


def parca(yol, ad):
    s = Path(yol).read_text(encoding='utf-8')
    i = s.index('çıplak işlev '+ad+'(')
    return s[i:s.index('\n}', i)+2]+'\n'


def girdi():
    veri = b''.join(bytes((i+j)&255 for i in range(256))*16 for j in range(256))
    return {'veri': {'k': veri[:4096], 'b': veri}, 'liste': {f'f{i:02}': b'' for i in range(16)}}


def programlar(w, ek=()):
    saat = parca('runtime/kullanici/arm64/parcalar/masaustu.kem', 'masa_profil_saat')
    saat += parca('runtime/mimari/arm64/kem_gic_hw.kem', 'kz_cntfrq')
    d = {}
    for ad in ('bos', 'es', 'is', *ek):
        kaynak = w/(ad+'.kem')
        kaynak.write_text(saat+(KOK/(kaynak.name+'.in')).read_text(encoding='utf-8'), encoding='utf-8', newline='')
        hedef = w/(ad+'.elf')
        derle('build/codegen', kaynak, hedef, arm=True)
        d[hedef.name] = hedef.read_bytes()
    return d


def profil(c, imaj):
    c.komut('profil durdur', b'')
    ham = c.komut('profil oku').splitlines()
    assert ham[0] == f'PROFIL {len(ham)-1}'.encode()
    nm = subprocess.check_output(['llvm-nm', '-n', imaj.with_suffix('.elf')], text=True)
    sim = [(int(a, 16), b) for a, b in re.findall(r'^(\w+) [Tt] (\S+)$', nm, re.M)]
    adres = [a for a, _ in sim]
    print('profil', len(ham)-1, Counter(sim[bisect_right(adres, int(l.split()[1]))-1][1]
                                      for l in ham[1:]).most_common(10))


def konuk(w, elf, dosyalar, imaj, izle, cpu):
    sonuc = {}
    with kabuk_ac(w, imaj, dosyalar={'bin': elf, **dosyalar}, ek=('-no-reboot',), ag=AG) as (c, q, ms):
        assert len(q.call('query-cpus-fast')) == 1 and q.call('query-kvm')['enabled']
        os.sched_setaffinity(q.call('query-cpus-fast')[0]['thread-id'], {cpu})
        print('istem ms', ms)
        for ad in ('cpu', 'disk', 'dizin', 'ag'):
            if ad == 'disk':
                with (w/'disk.img').open('rb') as f:
                    os.fsync(f.fileno())
                    os.posix_fadvise(f.fileno(), 0, 0, os.POSIX_FADV_DONTNEED)
            if izle:
                c.komut('profil baslat', b'')
            if ad == 'ag':
                with sunucu() as port:
                    b = c.komut(f'baslat is {port}', sure=40)
            else:
                b = c.komut('baslat is '+ad, sure=40)
            kod = c.komut('sonuc')
            print(ad, b, kod)
            assert kod == b'0\n'
            if izle:
                profil(c, imaj)
            satir = [l.split() for l in b.decode().splitlines()]
            assert satir[0][0] == 'hz'
            for k, v in satir[1:]:
                assert k not in sonuc and int(v) > 0
                sonuc[k] = int(v)*1e9/int(satir[0][1])/IS[k]
    assert sonuc.keys() == IS.keys()
    sonuc['istem'] = ms*1e6
    sonuc['kalici'] = sonuc['olustur_sil']
    return sonuc


def linux(w, dosyalar, cpu):
    for dizin, grup in dosyalar.items():
        (w/dizin).mkdir()
        for ad, b in grup.items():
            (w/dizin/ad).write_bytes(b)
    with sunucu() as port:
        ham = subprocess.check_output([w.parent/'linux', str(port), str(cpu)], cwd=w, text=True, timeout=35)
    t = {k: int(v)/4 if k == 'kalici' else int(v)/IS[k] for k, v in (l.split() for l in ham.splitlines())}
    assert t.keys() == IS.keys() | {'kalici'} and min(t.values()) > 0
    return t


def tablo(k, l):
    for grup in (k, l):
        for satir in grup:
            satir['gecis'] = satir['boru']/2
    oran = []
    for ad in k[0]:
        konuk_ns = median(r[ad] for r in k)
        if ad not in l[0]:
            print(ad, konuk_ns)
            continue
        linux_ns = median(r[ad] for r in l)
        oran.append((konuk_ns/linux_ns, ad, konuk_ns, linux_ns))
    for kat, ad, x, y in sorted(oran, reverse=True):
        print(f'{ad:15} {x:12.1f} {y:12.1f} {kat:9.2f}')


def main():
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cpu', type=int, default=min(os.sched_getaffinity(0)))
    p.add_argument('--tekrar', type=int, default=1)
    p.add_argument('--profil', action='store_true')
    p.add_argument('--imaj', type=Path, default=Path('build/kem_os.img'))
    p.add_argument('--taban', type=Path, help='Sırası değişen çiftler için önceki ARM imajı')
    a = p.parse_args()
    assert hizlandirici() == 'kvm' and a.tekrar > 0
    assert a.cpu in os.sched_getaffinity(0) and 0 <= a.cpu < 1024
    print('vCPU ve Linux istemcisi', a.cpu)
    with TemporaryDirectory(dir='build', prefix='h186-') as td:
        w = Path(td).resolve()
        elf = programlar(w)
        dosyalar = girdi()
        subprocess.run(['cc', '-O2', '-std=c11', '-Wall', '-Wextra', '-Werror', '-Wpedantic',
                        KOK/'linux.c', '-o', w/'linux'], check=True)
        k, l, once = [], [], []
        for i in range(a.tekrar):
            d = w/str(i)
            img = [(k, a.imaj, d)]
            if a.taban:
                img.append((once, a.taban, w/f'taban{i}'))
            for sonuclar, imaj, yer in (img if i % 2 else reversed(img)):
                print(imaj)
                sonuclar.append(konuk(yer, elf, dosyalar, imaj, a.profil, a.cpu))
            l.append(linux(d, dosyalar, a.cpu))
            print('Linux', l[-1])
        if once:
            print('Önce ve Linux')
            tablo(once, l)
        print('Sonra ve Linux')
        tablo(k, l)


if __name__ == '__main__':
    main()
