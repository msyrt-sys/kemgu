"""Yalnız QEMU kullanıcı ağı, konuk içi trafik ve 127.0.0.1 uçları."""
from contextlib import contextmanager
from pathlib import Path
from socketserver import ThreadingTCPServer, BaseRequestHandler
from tempfile import TemporaryDirectory
from threading import Thread
import re
import shutil
import socket
import struct
import sys

from arm_ramfb_kahin import kabuk_ac
from bekle import bekle
from dalga43_arm import veri_fat
from dalga12_kahin import boot
from dalga43_surec import CEKIRDEK, cekirdek_derle
from kabuk100 import seri_komut
from seri_akis import SeriAkis
from surec_imaj import imajlar
from surec_kahin import SurecConsole
from smp_kahin import arm_fdler, arm_soket_bos, bellek, sayac, semboller
from surec_elf import derle

VERI = b'KEMGU104\n'
IP = '10.0.2.100'


class Yerel(BaseRequestHandler):
    def handle(self):
        self.request.settimeout(10)
        if self.server.http:
            b = b''
            while b'\r\n\r\n' not in b and len(b) < 8192:
                parca = self.request.recv(1024)
                if not parca:
                    return
                b += parca
            self.server.istek.append(b.split(b'\r\n')[0])
            self.request.sendall(b'HTTP/1.0 200 OK\r\nContent-Length: '+str(len(VERI)).encode()+b'\r\n\r\n')
        self.request.sendall(VERI)


@contextmanager
def yerel(http):
    with ThreadingTCPServer(('127.0.0.1', 0), Yerel) as srv:
        srv.http, srv.istek = http, []
        t = Thread(target=srv.serve_forever, daemon=True)
        t.start()
        try:
            yield srv
        finally:
            srv.shutdown()
            t.join()


def yonlendir(http, nc):
    return (f'user,id=n0,restrict=on,hostfwd=tcp:127.0.0.1:0-:8080'
            f',guestfwd=tcp:{IP}:80-cmd:nc -N 127.0.0.1 {http.server_address[1]}'
            f',guestfwd=tcp:{IP}:9000-cmd:nc -d 127.0.0.1 {nc.server_address[1]}')


def sunucu(q):
    ag = q.call('human-monitor-command', {'command-line': 'info usernet'})
    port = re.search(r'HOST_FORWARD\]\s+\d+\s+127\.0\.0\.1\s+(\d+)\s+\S+\s+8080', ag)
    assert port, ag
    with socket.create_connection(('127.0.0.1', int(port[1])), timeout=10) as s:
        s.sendall(b'GET /a.txt HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n')
        b = b''
        while not b.endswith(VERI):
            p = s.recv(4096)
            if not p:
                break
            b += p
        assert b' 200 ' in b and b.partition(b'\r\n\r\n')[2] == VERI, b
    print('sunucu HTTP 200 OK')


def omur(c, q, w, img, tekrar):
    sim = semboller(img.with_suffix('.elf'))
    tablo = sayac(q, w, sim['ael_isler'])

    def isler():
        return [r for r in struct.unpack('<8Q', bellek(q, w, tablo, 64)) if r]

    def soketler():
        # AFD tablosunu doğrudan QMP üzerinden oku.
        return sum(tur in (-5, -6, -7) for r in isler() for tur in arm_fdler(q, w, r)[1])

    # Önceki istemcilerin kayıtları da kalkmalı; ag104 dinleyicisini 0. yuvada arar.
    arm_soket_bos(q, w, sim, c.surec)
    ilk = soketler()
    assert ilk == 0 and not isler()
    for i in range(tekrar):
        cevap = c.komut('baslat ag104 &')
        pid = int(re.fullmatch(rb'pid=(\d+)\n', cevap)[1])
        def hazir():
            xs = isler()
            if not xs:
                return -1
            kanal = sayac(q, w, xs[0]+96)
            return sayac(q, w, kanal+16) if kanal else 0
        n = bekle('Dinleme', hazir, lambda n: n < 0 or n >= len(b'AG104 HAZIR\n'), surec=c.surec)
        if n < 0:
            raise AssertionError((i, c.komut(f'bekle %{pid}')))
        assert n == len(b'AG104 HAZIR\n') and soketler() == ilk+2, (i, n, soketler())
        c.komut(f'sonlandir %{pid}', b'')
        b = c.komut(f'bekle %{pid}')
        assert b'SONLANDIRILDI' in b and soketler() == ilk and not isler(), (i, b)
    print('Soket iadesi', tekrar, 'tur', ilk, '→', ilk+2, '→', soketler())


def dhcp_al(seri, surec):
    """DHCP OK isteğin gönderildiğini söyler. Süreç, adres kiralanmadan da açılabilir."""
    b = seri_komut(seri, 'ag dhcp')
    assert b'DHCP OK' in b, b
    bekle('DHCP kirası', lambda: seri_komut(seri, 'ag durum'),
          lambda b: b'DHCP 3 ip 10.0.2.15' in b, sure=20, surec=surec, aralik=.1)


def istemciler(adlar, calistir, http):
    if 'cozumle' in adlar:
        calistir('cozumle localhost', b'127.0.0.1\n')
    if 'ping' in adlar:
        calistir('ping 127.0.0.1 2 0 500', b'PING alinan 2 / 2\n')
    if 'nc' in adlar:
        calistir(f'nc -z 3000 {IP} 9000', VERI)
    if 'indir' in adlar:
        calistir(f'indir http://{IP}/a.txt /ev/indi.txt', f'indir tamam {len(VERI)}\n'.encode())
        assert len(http.istek) == 1 and http.istek[0].startswith(b'GET /a.txt '), http.istek


def x86(w, derleyici, adlar):
    programlar = {}
    cekirdek_derle(w, derleyici, CEKIRDEK)
    for ad in adlar:
        if ad != 'ag104':
            elf = w/(ad+'.elf')
            derle(derleyici, Path('test/kullanici')/(ad+'.kem'), elf)
            programlar[elf.name] = elf.read_bytes()
    usb, nvme, sata = imajlar(w, programlar, dosyalar={'a.txt': VERI})
    with yerel(True) as http, yerel(False) as nc:
        ag = ('-netdev', yonlendir(http, nc), '-device', 'e1000,netdev=n0')
        with boot(w, usb[0], nvme, sata, klavye='ps2', seri_stdio=True,
                  ag_aygitlari=ag, smp=1) as (q, p, ser):
            SurecConsole(w, q, p, ser)
            with ser.open('rb') as f:
                f.seek(0, 2)
                seri = SeriAkis(p, f)
                dhcp_al(seri, p)

                def calistir(komut, cikti):
                    b = seri_komut(seri, 'baslat '+komut)
                    print(komut, b)
                    assert b' cikis=0]' in b and cikti in b, (komut, b)

                istemciler(adlar, calistir, http)
                if 'sunucu' in adlar:
                    ham = b'baslat sunucu 8080 /ev/veri'
                    for i, tus in enumerate(ham, 1):
                        seri.gonder(bytes([tus]))
                        seri.bekle(b'> '+ham[:i], 5)
                    seri.gonder(b'\r')
                    seri.bekle(b'HTTP dinliyor 8080\n', 20)
                    sunucu(q)


def kos(w, derleyici, img, adlar):
    programlar = {}
    for ad in adlar:
        kaynak = 'tests/qemu' if ad == 'ag104' else 'test/kullanici'
        elf = w/(ad+'.elf')
        derle(derleyici, Path(kaynak)/(ad+'.kem'), elf, arm=True)
        programlar[elf.name] = elf.read_bytes()
    dosya = {'bin': programlar, 'www': {'a.txt': VERI}}
    with yerel(True) as http, yerel(False) as nc:
        ag = ('-netdev', yonlendir(http, nc), '-device', 'virtio-net-device,netdev=n0')
        with kabuk_ac(w/'vm', img, dosyalar=dosya, ag=ag, ek=('-no-reboot',)) as (c, q, _):
            def calistir(komut, cikti):
                b = c.komut('baslat '+komut, sure=25)
                rc = c.komut('sonuc')
                print(komut, b, rc)
                assert rc == b'0\n' and cikti in b, (komut, b, rc)
            istemciler(adlar, calistir, http)
            if 'ag104' in adlar:
                # İlk arka plan işinden önce de tablo ayrılmış olsun.
                if len(adlar) == 1:
                    c.komut('baslat ag104 &', b'pid=1\n')
                    c.komut('sonlandir %1')
                    c.komut('bekle %1')
                omur(c, q, w, img, 100)
            if 'sunucu' in adlar:
                c.yaz(b'baslat sunucu 8080 /ev/www\n')
                c.bekle(b'HTTP dinliyor 8080\n')
                sunucu(q)
    if 'indir' in adlar:
        fat = veri_fat(w/'vm/disk.img')
        fat.verify_info()
        assert fat.get('/indi.txt') == VERI


if __name__ == '__main__':
    if not shutil.which('nc'):
        print('ATLANDI (nc yok): ag104')
    else:
        adlar = sys.argv[2:] or ['cozumle', 'ping', 'nc', 'indir', 'ag104', 'sunucu']
        for mimari in ('aarch64', 'x86_64'):
            if not shutil.which('qemu-system-'+mimari):
                print('ATLANDI (qemu-system-'+mimari+' yok): ag104')
                continue
            with TemporaryDirectory(dir='build', prefix='ag104-') as tmp:
                w = Path(tmp).resolve()
                if mimari == 'aarch64':
                    kos(w, sys.argv[1], Path('build/kem_os.img').resolve(), adlar)
                elif adlar != ['ag104']:
                    x86(w, sys.argv[1], adlar)
