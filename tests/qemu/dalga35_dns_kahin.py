"""QEMU guestfwd ile yalnız konaktaki geri döngü DNS/TCP kâhinini sınar."""
from ipaddress import ip_address
from pathlib import Path
import socketserver
import struct
import sys
import threading

from ag_es import dns_a_yanit
from dalga12_kahin import boot, wait_for
from surec_imaj import imajlar
from surec_kahin import SurecConsole


CACHE = b'\x05cache\x04test\x00'
EKSIK = b'\x05eksik\x04test\x00'
YOK = b'\x03yok\x04test\x00'
AAAA = b'\x04ipv6\x04test\x00'


def ptr_soru(ip):
    return b''.join(bytes([len(et)]) + et for et in ip_address(ip).reverse_pointer.encode().split(b'.')) + b'\0'


PTR4 = ptr_soru('192.0.2.17')
PTR6 = ptr_soru('2001:db8::17')
PTR_BOZUK = ptr_soru('192.0.2.18')


def ek_kayitlar(komut, sunucu):
    komut('cozumle --aaaa ipv6.test', b'2001:db8::17\n')
    komut('cozumle --ters 192.0.2.17', b'srv.in-addr.arpa\n')
    komut('cozumle --ters 2001:db8::17', b'srv.ip6.arpa\n')
    komut('cozumle --ters anlamsiz', b'HATA DNS adi veya adresi gecersiz\n')
    komut('cozumle --ters 192.0.2.18', b'HATA DNS TCP gecersiz yanit\n')
    assert sunucu.kayitlar == [(28, AAAA), (12, PTR4), (12, PTR6), (12, PTR_BOZUK)], sunucu.kayitlar


class DnsSunucu(socketserver.StreamRequestHandler):
    def handle(self):
        self.request.settimeout(4)
        boy = self.rfile.read(2)
        assert len(boy) == 2, boy
        n, = struct.unpack('!H', boy)
        assert 16 <= n <= 272, n
        soru = self.rfile.read(n)
        assert len(soru) == n and soru[-2:] == b'\0\1', soru
        ad = soru[12:-4]
        tur, = struct.unpack('!H', soru[-4:-2])
        if tur == 1:
            self.server.sorgular.append(ad)
        else:
            self.server.kayitlar.append((tur, ad))
        if tur == 28:
            assert ad == AAAA, ad
            govde = ip_address('2001:db8::17').packed
        elif tur == 12:
            assert ad in (PTR4, PTR6, PTR_BOZUK), ad
            son = b'\x03ip6' if ad == PTR6 else b'\x07in-addr'
            govde = b'\xc0\xff' if ad == PTR_BOZUK else b'\x03srv' + struct.pack('!H', 0xc000 | soru.index(son))
        else:
            assert tur == 1, tur
        if tur in (12, 28):
            yanit = soru[:2] + struct.pack('!5H', 0x8180, 1, 1, 0, 0) + soru[12:]
            yanit += struct.pack('!HHHIH', 0xc00c, tur, 1, 3, len(govde)) + govde
        elif ad == CACHE:
            ilk = self.server.sorgular.count(CACHE) == 1
            yanit = dns_a_yanit(soru, bytes((192, 0, 2, 17 if ilk else 19)), 3 if ilk else 0)
        elif ad == YOK:
            yanit = soru[:2] + struct.pack('!5H', 0x8183, 1, 0, 0, 0) + soru[12:]
        else:
            assert ad == EKSIK, ad
            self.wfile.write(struct.pack('!H', 512) + soru[:7])
            return
        baslik = struct.pack('!H', len(yanit))
        for parca in (baslik[:1], baslik[1:] + yanit[:9], yanit[9:]):
            self.wfile.write(parca)


def kos(w):
    usb, nvme, sata = imajlar(w, {})
    with socketserver.TCPServer(('127.0.0.1', 0), DnsSunucu) as s:
        s.sorgular = []
        s.kayitlar = []
        port = s.server_address[1]
        isci = threading.Thread(target=s.serve_forever)
        isci.start()
        try:
            # `cmd` her konuk TCP akışı için ayrı bir konak bağlantısı açar.
            ag = ('-netdev', f'user,id=n0,restrict=on,guestfwd=tcp:10.0.2.100:53-cmd:nc 127.0.0.1 {port}',
                  '-device', 'e1000,netdev=n0')
            with boot(w, usb[0], nvme, sata, ag_aygitlari=ag) as (q, p, seri):
                c = SurecConsole(w, q, p, seri)
                c.run('ag ayarla 10.0.2.15/24 10.0.2.2', b'AG AYAR OK\n')
                c.run('ag dns tcp 10.0.2.100', b'DNS TCP 10.0.2.100\n')
                c.run('cozumle Cache.TEST.', b'192.0.2.17\n')
                c.run('cozumle cache.test', b'192.0.2.17\n')
                assert s.sorgular == [CACHE], s.sorgular
                bitis = c.sayi('ag_dns_on_son')
                assert bitis > 0 and c.sayi('ag_dns_ttl') == 3

                def saat():
                    deger = []
                    c.run('ag saat', lambda yanit: deger.append(int(yanit.split()[-1])))
                    return deger[0]

                wait_for(p, lambda: saat() >= bitis, seconds=8)
                for _ in range(2):
                    c.run('cozumle cache.test', b'192.0.2.19\n')
                c.run('cozumle yok.test', b'HATA DNS kaydi bulunamadi\n')
                c.run('cozumle eksik.test', b'HATA DNS TCP eksik yanit\n')
                ek_kayitlar(c.run, s)
                c.run('ag dns tcp kapat', b'DNS TCP KAPALI\n')
                c.run('ag dns', b'DNS ONBELLEK BOS\n')
                c.shutdown()
        finally:
            s.shutdown()
            isci.join()
        assert s.sorgular == [CACHE, CACHE, CACHE, YOK, EKSIK], s.sorgular
    print('DNS TCP guestfwd OK TTL 3 → 0, NXDOMAIN, yarım yanıt, AAAA ve IPv4/IPv6 PTR')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
