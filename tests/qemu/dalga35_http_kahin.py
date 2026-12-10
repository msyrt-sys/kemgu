"""Konak curl isteği ve Python sunucusuyla HTTP bağlantı ömrünü ölçer."""
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
import subprocess
import sys
import threading

from ag_http_kahin import HttpKonsol, komut
from dalga12_kahin import boot, fsck, wait_for
from dalga12_fat import Fat
from surec_imaj import imajlar


GOVDE = {'/ilk': b'ilk dosya\n', '/iki': b'ikinci dosya\n', '/son': b'son dosya\n'}


@contextmanager
def es_sunucu():
    istekler = []

    class Sunucu(BaseHTTPRequestHandler):
        protocol_version = 'HTTP/1.1'

        def log_message(self, *args):
            pass

        def do_GET(self):
            istekler.append((self.path, self.client_address[1]))
            assert self.headers.get('Connection') == 'keep-alive', self.headers
            if self.path == '/kirik':
                self.wfile.write(b'HTTP/1.1 2')
                self.close_connection = True
                return
            veri = GOVDE[self.path]
            self.send_response(200)
            self.send_header('Content-Length', str(len(veri)))
            self.end_headers()
            self.wfile.write(veri)
            if self.path == '/iki':
                # İkinci gövde tamdır. Eş, Connection: close göndermeden soketi kapatır.
                self.close_connection = True

    with ThreadingHTTPServer(('127.0.0.1', 0), Sunucu) as s:
        isci = threading.Thread(target=s.serve_forever)
        isci.start()
        try:
            yield s.server_address[1], istekler
        finally:
            s.shutdown()
            isci.join()


def curl_kos(w, port):
    cikti = [w/'curl-ilk', w/'curl-iki', w/'curl-son']
    komutlar = ['curl', '--keepalive', '--noproxy', '*', '--http1.1', '--silent', '--show-error',
                '--max-time', '30', '--write-out', '%{http_code} %{num_connects}\n']
    for yol, hedef in zip(GOVDE, cikti):
        komutlar.extend(('--output', str(hedef), f'http://127.0.0.1:{port}{yol}.txt'))
    sonuc = subprocess.run(komutlar, capture_output=True, check=True, timeout=40)
    assert sonuc.stdout == b'200 1\n200 0\n200 0\n', sonuc.stdout
    assert [p.read_bytes() for p in cikti] == list(GOVDE.values())


def kos(w):
    programlar = {ad+'.elf': (w/(ad+'.elf')).read_bytes() for ad in ('indir', 'sunucu')}
    programlar.update({yol[1:]+'.txt': veri for yol, veri in GOVDE.items()})
    usb, nvme, sata = imajlar(w, programlar)
    net = ('-netdev', 'user,id=n0,hostfwd=tcp:127.0.0.1:0-:8080', '-device', 'e1000,netdev=n0')
    with es_sunucu() as (port, istekler), boot(w, usb[0], nvme, sata, ag_aygitlari=net) as (q, p, seri):
        c = HttpKonsol(w, q, p, seri)
        wait_for(p, lambda: int.from_bytes(c.mem(c.sayi('ag_l5'), 4), 'little') == 3, seconds=15)
        komut(c, 'bagla --yazilabilir usb0p2')
        komut(c, 'cd /diskler/usb0p2/bin')
        url = f'http://10.0.2.2:{port}'
        cikti = komut(c, f'indir {url}/ilk ilk.bin {url}/iki iki.bin {url}/son son.bin', 35)
        assert all(f'indir tamam {len(b)}\n'.encode() in cikti for b in GOVDE.values()), cikti
        assert [yol for yol, _ in istekler] == list(GOVDE), istekler
        assert istekler[0][1] == istekler[1][1] != istekler[2][1], istekler
        cikti = komut(c, f'indir {url}/kirik ilk.bin', 35)
        assert b'indir hata -74\n' in cikti and istekler[-1][0] == '/kirik', cikti
        assert len(istekler) == 4, istekler

        ag = q.call('human-monitor-command', {'command-line': 'info usernet'})
        k = re.search(r'TCP\[HOST_FORWARD\]\s+\d+\s+127\.0\.0\.1\s+(\d+)\s+10\.0\.2\.15\s+8080', ag)
        assert k, ag
        ilk = seri.stat().st_size
        c.input('sunucu http /diskler/usb0p2/bin')
        wait_for(p, lambda: b'HTTP dinliyor 8080\n' in seri.read_bytes()[ilk:], seconds=20)
        curl_kos(w, int(k[1]))
        c.key('ctrl', True); c.key('c', True); c.key('c', False); c.key('ctrl', False)
        wait_for(p, lambda: seri.read_bytes()[ilk:].endswith(b'KABUK_HAZIR\n'), seconds=15)
        c.expected = c.output()
        c.shutdown()
    fat = Fat(usb[1].read())
    for yol, veri in GOVDE.items():
        assert fat.get('/BIN'+yol+'.bin') == veri, yol
    fsck(w, usb[1], 'http-kalici')
    print('HTTP kalıcı OK curl bağlantı sayısı 1/0/0, indir bağlantı grupları 2+1, bozuk yanıt hedefi korudu')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
