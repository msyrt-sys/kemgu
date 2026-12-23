"""Aynı kabul betiğini PXE ve yalıtılmış QEMU kullanıcı ağıyla çalıştır."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from io import StringIO
from unittest.mock import patch
import json
from pathlib import Path
import re
import socketserver
from tempfile import TemporaryDirectory
from threading import Thread
from time import monotonic

import shutil
if __name__ == '__main__' and not (shutil.which('qemu-system-x86_64') and Path('/usr/share/OVMF/OVMF_CODE_4M.fd').exists()):   # CI koşucusunda yok; öbür QEMU kâhinleriyle aynı bildirim
    print('ATLANDI (QEMU veya OVMF yok): dalga78')
    raise SystemExit(0)

from dalga76 import hazirla, paketle, pxe, gop_kipi, gpt, DATA, oku
from dalga73_pxe import karma
from masa_soket import oturum
from dalga35_dns_kahin import DnsSunucu, CACHE
from kabul import kos, parametre, GECTI, YOK, SATIR


@contextmanager
def dns():
    with socketserver.TCPServer(('127.0.0.1', 0), DnsSunucu) as sunucu:
        sunucu.sorgular = []
        sunucu.kayitlar = []
        isci = Thread(target=sunucu.serve_forever)
        isci.start()
        try:
            yield sunucu
        finally:
            sunucu.shutdown()
            isci.join()


def deney(w, c):
    bas = monotonic()
    hazirla(w, c)
    d = paketle(w, c, 'kabul')
    cmd = pxe(d, d)+['-no-reboot']
    cmd[cmd.index('-vga')+1] = 'std'
    gop_kipi(d/'vars.fd', (1024, 768))
    (d/'bos').mkdir()
    (d/'bos.fat').write_bytes(oku(d/'bos'))
    diskler = {}
    for ad, aygit in [('n','nvme,serial=K78'), ('u','usb-storage,bus=x.0,bootindex=2')]:
        yol = d/(ad+'.img')
        gpt(yol, [(d/'bos.fat', 0, DATA)])
        diskler[yol] = karma(yol)
        cmd.extend(['-drive', f'if=none,file={yol},format=raw,id={ad}', '-device', f'{aygit},drive={ad}'])
    with dns() as sunucu:
        port = sunucu.server_address[1]
        cmd[cmd.index('-netdev')+1] += (',hostfwd=tcp:127.0.0.1:0-:9001'
            f',guestfwd=tcp:10.0.2.100:53-cmd:nc 127.0.0.1 {port}')
        with oturum(d, cmd, True) as (q, s):
            ag = q.call('human-monitor-command', {'command-line': 'info usernet'})
            tcp, = re.findall(r'TCP\[HOST_FORWARD\]\s+\d+\s+127\.0\.0\.1\s+(\d+)\s+10\.0\.2\.15\s+9001\b', ag)
            a = parametre(['--qemu', '--baglanti', 'unix:'+str(d/'seri.sock'), '--adres', '127.0.0.1',
                           '--port', tcp, '--dns', '10.0.2.100', '--dns-port', '53', '--ad', 'cache.test',
                           '--yanit', '192.0.2.17', '--durum', str(d/'durum.json')])
            q.call('cont')
            # Aynı canlı açılışta bağlantı kaybını DHCP öncesinde enjekte et.
            # İlk tablonun yazılıp yazılmadığını ve RAM adımının korunmasını doğrula.
            komut = s.komut

            def kes(metin, **kw):
                if metin == 'ag dhcp':
                    raise EOFError('prova')
                return komut(metin, **kw)

            # İş parçacıkları aynı stdout'u paylaşır. Yalnız kendi ara tablomuzu tut.
            ara = StringIO()
            with patch.object(s, 'komut', kes):
                assert kos(s, a, cikti=ara) == 3
            assert ara.getvalue().splitlines()[-1] == 'Genel | ÖLÇÜLMEDİ | 13 ölçülmedi'
            once = json.loads(a.durum.read_text(encoding='utf-8'))['sonuc']
            assert once['RAM diski'][0] == GECTI and 'DHCP' not in once, once
            a.surdur = True
            rc = kos(s, a)
            durum = json.loads(a.durum.read_text(encoding='utf-8'))['sonuc']
            assert once.items() <= durum.items()
            assert rc == 2 and set(durum) == set(SATIR), durum
            assert [durum[ad][0] for ad in SATIR] == [GECTI]+[YOK]*4+[GECTI]*9+[YOK], durum
            assert sunucu.sorgular == [CACHE]
            bloklar = q.call('query-blockstats')
            for ad in ('n', 'u'):
                ist, = [b['stats'] for b in bloklar if b['device'] == ad]
                assert ist['wr_operations'] == ist['wr_bytes'] == 0, ist
    assert all(karma(yol) == ozet for yol, ozet in diskler.items())
    print('KABUL PROVA OK', c, round(monotonic()-bas, 2), 'sn', flush=True)


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='kabul78-') as td, ThreadPoolExecutor(2) as havuz:
        isler = [havuz.submit(deney, Path(td).resolve()/c, c) for c in ('kemgu','codegen')]
        for islem in isler:
            islem.result()
