"""Yerel HTTP istemcisi ile tarih, koşullu GET ve boş 304 yanıtı."""
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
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
    veri = b'yeni statik veri\n'
    u, n, s = imajlar(w, {'sunucu.elf': elf.read_bytes()}, dosyalar={'saat.txt': veri})
    net = ('-netdev', 'user,id=n0,restrict=on,hostfwd=tcp:127.0.0.1:0-10.0.2.15:8080',
           '-device', 'e1000,netdev=n0')
    with boot(w, u[0], n, s, ag_aygitlari=net) as (q, p, seri):
        c = HttpKonsol(w, q, p, seri)
        wait_for(p, lambda: int.from_bytes(c.mem(c.sayi('ag_l5'), 4), 'little') == 3, seconds=20)
        yon = q.call('human-monitor-command', {'command-line': 'info usernet'})
        port = int(re.search(r'TCP\[HOST_FORWARD\]\s+\d+\s+127\.0\.0\.1\s+(\d+)\s+10\.0\.2\.15\s+8080', yon)[1])
        c.input('sunucu http /diskler/usb0p2/veri')
        wait_for(p, lambda: b'HTTP dinliyor 8080\n' in seri.read_bytes(), seconds=20)
        # FAT kâhini dosyaları 2026-01-01 00:00:00 UTC damgasıyla oluşturur.
        damga = datetime(2026, 1, 1, tzinfo=timezone.utc)
        bicim = lambda t: format_datetime(t, usegmt=True)
        conn = HTTPConnection('127.0.0.1', port, timeout=8)
        try:
            for tarih, kod, ek in ((None, 200, {}), (bicim(damga), 304, {}),
                                   (bicim(damga - timedelta(seconds=1)), 200, {}),
                                   (bicim(damga + timedelta(seconds=1)), 304, {}),
                                   ('Per, 01 Jan 2026 00:00:00 GMT', 200, {}),
                                   (bicim(damga), 200, {'If-None-Match': '"guncel-degil"'}),
                                   (None, 200, {})):
                basliklar = dict(ek)
                if tarih is not None:
                    basliklar['If-Modified-Since'] = tarih
                conn.request('GET', '/saat.txt', headers=basliklar)
                r = conn.getresponse()
                assert (r.status, r.getheader('Last-Modified'), r.read()) == (
                    kod, bicim(damga), veri if kod == 200 else b''), (basliklar, r.status, r.getheaders())
                if kod == 304:
                    assert r.getheader('Content-Length') is None
        finally:
            conn.close()
    print('HTTP Last-Modified ve If-Modified-Since: 200/304, GMT ve kalıcı bağlantı doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
