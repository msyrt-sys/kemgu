"""Tek vCPU, yalnız yerel eş. TCG komutları ile kopya çağrılarını birlikte say."""
from contextlib import ExitStack
from http.client import parse_headers
import os
from pathlib import Path
import re
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/cekirdek207')
import olc207 as q
from yas115 import Sayac
from bekle import bekle
from imaj197 import bagla

D = Path(__file__).resolve().parent
VERI = bytes(range(256))*4096
KOK = b'/diskler/usb0p2/bin/'
ADRES = '127.0.0.1'


class Say249(Sayac):
    def __init__(self, w, pc, elf):
        super().__init__(w, pc/'k.elf', elf)
        # Alt 32 bit komut, üst 32 bit simge giriş sayısı. Tek penceredeki
        # toplam komut sayısı 2^32'ye yaklaşırsa ölçüm geçersiz.
        kod = q.oku(Path('tests/qemu/say115.c'))
        ara = 'qemu_plugin_tb_n_insns(tb));'
        assert kod.count(ara) == 1
        kod = kod.replace(ara, 'qemu_plugin_tb_n_insns(tb) + ((uint64_t)(alt && pc == tablo[alt].bas) << 32));')
        subprocess.run(['cc', '-O2', '-Wall', '-Werror', '-shared', '-fPIC',
                        '-x', 'c', '-', '-o', w/'say.so'], input=kod.encode(), check=True)
        self.on = elf.stem+'/'

    def bildir(self, ad, once, adet=1):
        fark = self.fark(once)
        komut = {k: n & 0xffffffff for k, n in fark.items()}
        assert 0 < sum(komut.values()) < 2**31
        kul = {k[len(self.on):]: n for k, n in komut.items() if k.startswith(self.on)}
        kopya = fark.get(self.on+'memcpy', 0) >> 32
        assert kul and kopya > 0, (ad, kul)
        deger = tuple(round(n/adet, 2) for n in (sum(komut.values()), sum(kul.values()), kopya))
        print(ad, *deger, sorted(kul.items(), key=lambda x: -x[1])[:12], flush=True)
        return deger


def yanit(f, veri, son):
    assert f.readline() == b'HTTP/1.1 200 OK\r\n'
    h = parse_headers(f)
    assert h.get_all('Content-Length') == [str(len(veri))]
    assert h.get_all('Connection') == ['close' if son else 'keep-alive']
    assert f.read(len(veri)) == veri


def sunucu(w, pc):
    elf = w/'sunucu.elf'
    q.derle('build/codegen', Path('test/kullanici/sunucu.kem'), elf)
    say = Say249(w, pc, elf)
    dosya = {'sayfa.html': VERI[:1024], 'dosya.bin': VERI}
    ag = ['-netdev', 'user,id=n0,restrict=on,ipv6=off,hostfwd=tcp:127.0.0.1:0-10.0.2.15:8080',
          '-device', 'virtio-net-pci,netdev=n0']
    sonuc = {}
    with q.pc_ac(w/'q', pc, {elf.name: elf.read_bytes(), **dosya}, 1, say.ek, ag) as (m, p, seri), seri.open('rb') as f:
        c, uart = hazir(w, m, p, seri, f)
        yon = m.call('human-monitor-command', {'command-line': 'info usernet'})
        port = int(re.search(r'TCP\[HOST_FORWARD\]\s+\d+\s+127\.0\.0\.1\s+(\d+)\s+10\.0\.2\.15\s+8080\b', yon)[1])
        uart.gonder(b'calistir '+KOK+b'sunucu.elf http '+KOK[:-1]+b'\r')
        uart.bekle(b'HTTP dinliyor 8080\n', 15)
        with socket.create_connection((ADRES, port), timeout=25) as s, s.makefile('rb') as ak:
            for ad, yollar in [('sayfa', ['sayfa.html']), ('dosya', ['dosya.bin']), ('ardisik', ['sayfa.html']*8)]:
                istek = b''.join(f'GET /{y} HTTP/1.1\r\nHost: ornek.test\r\nConnection: keep-alive\r\n\r\n'.encode() for y in yollar)
                once = say.oku()
                s.sendall(istek)
                for y in yollar:
                    yanit(ak, dosya[y], False)
                sonuc[ad] = say.bildir(ad, once, len(yollar))
            s.sendall(b'GET /sayfa.html HTTP/1.1\r\nHost: ornek.test\r\nConnection: close\r\n\r\n')
            yanit(ak, dosya['sayfa.html'], True)
            assert ak.read(1) == b''
        # Konuk ilk parçayı işlemeden ikinci parçayı bırakma.
        with socket.create_connection((ADRES, port), timeout=10) as s, s.makefile('rb') as ak:
            once = say.oku()
            i = say.ad.index('sunucu/hs_iste')
            s.sendall(b'GET /sayfa.html HTTP/1.1\r\nHost: ornek.test\r')
            bekle('ilk parça', lambda: say.oku()[i]-once[i], lambda x: x >= 1 << 32, sure=5, surec=p)
            s.sendall(b'\n\r\nGET /sayfa.html HTTP/1.1\r\nHost: a\r\nHost: b\r\n\r\n')
            yanit(ak, dosya['sayfa.html'], False)
            assert ak.readline() == b'HTTP/1.1 400 Bad Request\r\n'
            h = parse_headers(ak)
            assert h.get_all('Connection') == ['close'] and h.get_all('Content-Length') == ['0']
            assert ak.read(1) == b''
        assert c.output().count(b'HTTP 200 OK GET ') == 12
    return sonuc


def hazir(w, m, p, seri, f):
    c = q.Console(w/'q', m, p, seri)
    assert len(m.call('query-cpus-fast')) == 1 and not m.call('query-kvm')['enabled']
    f.seek(0, 2)
    uart = q.SeriAkis(p, f)
    assert b'AG AYAR OK' in q.seri_komut(uart, 'ag ayarla 10.0.2.15/24 10.0.2.2')
    return c, uart


def istemci(w, pc):
    w.mkdir()
    elf = w/'indir.elf'
    (w/'indir.kem').write_bytes((D/'istemci.kem.in').read_bytes())
    q.derle('build/codegen', w/'indir.kem', elf)
    say = Say249(w, pc, elf)
    with socket.create_server((ADRES, 0), backlog=40) as t, ExitStack() as es:
        t.settimeout(8)
        yon = f'guestfwd=tcp:10.0.2.100:9249-cmd:nc -N 127.0.0.1 {t.getsockname()[1]}'
        ag = ['-netdev', 'user,id=n0,restrict=on,ipv6=off,'+yon, '-device', 'virtio-net-pci,netdev=n0']
        with q.pc_ac(w/'q', pc, {elf.name: elf.read_bytes()}, 1, say.ek, ag) as (m, p, seri), seri.open('rb') as f:
            c, uart = hazir(w, m, p, seri, f)
            assert b'TCP dinle 9001 32' in q.seri_komut(uart, 'ag tcp dinle 32')
            for i in range(4):
                uart.gonder(b'baslat '+KOK+b'indir.elf &\r')
                ham = uart.bekle(b'KABUK_HAZIR\n', 10)
                assert b'pid=' in ham, ham
            bag = []
            try:
                for _ in range(32):
                    s = es.enter_context(t.accept()[0])
                    s.settimeout(10)
                    bag.append((s, es.enter_context(s.makefile('rb'))))
            except TimeoutError:
                raise AssertionError((len(bag), c.output()[-500:]))
            assert int.from_bytes(c.mem(c.symbols['ag_tcp_etkin'], 4), 'little') == 32
            once = say.oku()
            for s, _ in bag:
                s.sendall(b'!')
            for _, r in bag:
                assert r.readline() == b'GET /sayfa.html HTTP/1.1\r\n'
                h = parse_headers(r)
                assert dict(h) == {'Host': 'ornek.test', 'Connection': 'keep-alive', 'Accept-Encoding': 'gzip'}
            for s, _ in bag:
                s.sendall(b'HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nContent-Length: 1024\r\nConnection: keep-alive\r\n\r\n'+VERI[:1024])
            for _, r in bag:
                assert r.read(1024) == VERI[:1024]
            sonuc = say.bildir('istemci32', once, 32)
            for s, _ in bag:
                s.sendall(b'.')
            for _, r in bag:
                assert not r.read(1)
            return sonuc


def kos(pc=None):
    os.environ['KEMGU_HIZLANDIRICI'] = 'tcg'
    with TemporaryDirectory(dir='build', prefix='h249-') as td:
        w = Path(td).resolve()
        if pc is None:
            pc = w/'pc'
            bagla(pc)
        sonuc = sunucu(w, pc)
        sonuc['istemci32'] = istemci(w/'i', pc)
        return sonuc


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    print(kos(Path(sys.argv[1]) if len(sys.argv) > 1 else None))
