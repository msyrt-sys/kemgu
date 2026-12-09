"""HTTP betik ucunu gerçek QEMU ve Python HTTP istemcisiyle ölçer."""
from http.client import HTTPConnection
from pathlib import Path
import os
import re
import sys

from ag_http_kahin import HttpKonsol
from dalga12_kahin import boot, wait_for
from surec_elf import derle
from surec_imaj import imajlar


def kos(w):
    elf = w / 'sunucu.elf'
    derle(os.environ['SUREC_KAHIN_DERLEYICI'], 'test/kullanici/sunucu.kem', elf)
    dosyalar = {'selam.ks': b'# yorum\r\necho Bir\r\nbekle 25\necho iki',
                'zaman.ks': 'bekle 2000\necho ulaşılamaz'.encode(),
                'uzun.ks': b'echo ' + b'x' * 4097 + b'\n',
                'komut.ks': b'bilinmeyen komut\n'}
    u, n, s = imajlar(w, {'sunucu.elf': elf.read_bytes(), 'index.txt': b'statik\n'}, dosyalar=dosyalar)
    net = ('-netdev', 'user,id=n0,restrict=on,hostfwd=tcp:127.0.0.1:0-10.0.2.15:8080',
           '-device', 'e1000,netdev=n0')
    with boot(w, u[0], n, s, ag_aygitlari=net) as (q, p, seri):
        c = HttpKonsol(w, q, p, seri)
        wait_for(p, lambda: int.from_bytes(c.mem(c.sayi('ag_l5'), 4), 'little') == 3, seconds=20)
        yon = q.call('human-monitor-command', {'command-line': 'info usernet'})
        port = int(re.search(r'TCP\[HOST_FORWARD\]\s+\d+\s+127\.0\.0\.1\s+(\d+)\s+10\.0\.2\.15\s+8080', yon)[1])
        c.input('sunucu http /diskler/usb0p2/bin --cgi /diskler/usb0p2/veri')
        wait_for(p, lambda: b'HTTP dinliyor 8080\n' in seri.read_bytes(), seconds=20)
        conn = HTTPConnection('127.0.0.1', port, timeout=8)
        try:
            def iste(ad, kod, icerik=b'', yontem='GET'):
                conn.request(yontem, ad, body=b'' if yontem == 'PUT' else None)
                yanit = conn.getresponse()
                oku = yanit.read()
                assert (yanit.status, oku) == (kod, icerik), (ad, yanit.status, len(oku))
                assert int(yanit.getheader('Content-Length')) == len(icerik)
                return yanit

            assert iste('/cgi/selam.ks', 200, b'Bir\niki\n').getheader('Content-Type') == 'text/plain; charset=utf-8'
            iste('/cgi/yok.ks', 404)
            iste('/cgi/selam', 404)
            iste('/cgi/uzun.ks', 413)
            iste('/cgi/zaman.ks', 504)
            iste('/cgi/komut.ks', 500)
            iste('/index.txt', 200, b'statik\n')
            iste('/cgi/selam.ks', 403, yontem='PUT')
        finally:
            conn.close()
    print('HTTP CGI echo, çıktı sınırı, zaman aşımı ve salt okunur kip doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
