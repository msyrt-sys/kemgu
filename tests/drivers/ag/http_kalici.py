"""HTTP/1.1 soket kimliğini ve konuk sunucunun boşta kapanışını ölçer."""

from contextlib import closing
from http.client import HTTPConnection
from pathlib import Path
import re
import sys

from ag_http_kahin import HttpKonsol
from dalga12_kahin import boot, wait_for
from pcap_oku import pcap_kayitlari
from surec_imaj import imajlar


DOSYALAR = {'bir.txt': b'ilk yanit\n', 'iki.txt': b'ikinci yanit\n'}


def istek(h, ad, kapat=False):
    h.request('GET', '/' + ad, headers={'Connection': 'close'} if kapat else {})
    r = h.getresponse()
    assert r.version == 11 and r.status == 200, (ad, r.version, r.status)
    assert r.getheader('Connection') == ('close' if kapat else 'keep-alive')
    assert r.read() == DOSYALAR[ad], ad


def kos(w):
    usb, nvme, sata = imajlar(w, {'sunucu.elf': (w / 'sunucu.elf').read_bytes(), **DOSYALAR})
    pcap = w / 'http-kalici.pcap'
    ag = ('-netdev', 'user,id=n0,hostfwd=tcp:127.0.0.1:0-10.0.2.15:8080',
          '-device', 'e1000,netdev=n0', '-object', f'filter-dump,id=f0,netdev=n0,file={pcap}')
    with boot(w, usb[0], nvme, sata, ag_aygitlari=ag) as (q, p, seri):
        c = HttpKonsol(w, q, p, seri)
        wait_for(p, lambda: int.from_bytes(c.mem(c.sayi('ag_l5'), 4), 'little') == 3, seconds=15)
        yon = q.call('human-monitor-command', {'command-line': 'info usernet'})
        port = int(re.search(r'TCP\[HOST_FORWARD\]\s+\d+\s+127\.0\.0\.1\s+(\d+)\s+10\.0\.2\.15\s+8080\b', yon)[1])
        konum = seri.stat().st_size
        c.input('sunucu http /diskler/usb0p2/bin')
        wait_for(p, lambda: b'HTTP dinliyor 8080\n' in seri.read_bytes()[konum:], seconds=20)
        with closing(HTTPConnection('127.0.0.1', port, timeout=180)) as h:   # hüküm konuk tikiyle verilir; bu yalnız takılma sınırı
            h.connect()
            soket = h.sock
            istek(h, 'bir.txt')
            assert h.sock is soket, 'birinci yanıtta soket değişti'
            istek(h, 'iki.txt')
            assert h.sock is soket, 'ikinci istek aynı sokette tamamlanmadı'
            once = c.tik()
            assert soket.recv(1) == b'', 'bekleme sonunda TCP kapanmadı'
            tik = c.tik() - once
            assert 2800 <= tik <= 3400, ('HTTP boşta kapanış tiki', tik)
        with closing(HTTPConnection('127.0.0.1', port, timeout=15)) as h:
            istek(h, 'bir.txt', kapat=True)
        for ad, bas in (('ctrl', True), ('c', True), ('c', False), ('ctrl', False)):
            c.key(ad, bas)
        wait_for(p, lambda: seri.read_bytes()[konum:].endswith(b'KABUK_HAZIR\n'), seconds=12)
        c.expected = c.output()
        c.shutdown()
    with pcap.open('rb') as f:
        tcp = [p for p in pcap_kayitlari(f) if p.protokol == 6]
    portlar = {p.kaynak_port for p in tcp if p.hedef_port == 8080 and p.bayrak == 2}
    assert len(portlar) == 2, portlar
    assert all(any(p.kaynak_port == 8080 and p.hedef_port == port and p.bayrak & 1
                   for p in tcp) for port in portlar), portlar
    print(f'HTTP/1.1 aynı TCP soketinde iki istek, boşta FIN {tik} konuk tiki')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
