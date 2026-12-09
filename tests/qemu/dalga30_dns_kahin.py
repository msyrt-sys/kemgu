"""Yerel Python istemcisinden A/AAAA, NODATA ve NXDOMAIN sorguları."""
from ipaddress import ip_address
from pathlib import Path
import struct
import sys

from ag_es import ES_IP, ES_MAC, KONUK_IP, EthernetEs, ethernet, ipv4, udp
from ag_iki_konuk import pc
from pcap_oku import cerceve_oku
from surec_imaj import imajlar

MAC = '52:54:00:30:02:01'


def kos(w):
    dosyalar = {'dns.txt': b'# iki aile\r\nKemgu.Test A 192.0.2.7\r\nkemgu.test AAAA 2001:db8::7\na.test A 192.0.2.8',
                'bozuk.txt': b'kemgu.test A 192.0.2.999\n'}
    disk = imajlar(w, {}, dosyalar=dosyalar)
    with EthernetEs(dizin=w) as es, pc(w, disk, es.qemu_netdev(), MAC) as c:
        c.run('ag ayarla 192.0.2.2/24 0.0.0.0', b'AG AYAR OK\n')
        c.run('ag dns sunucu /diskler/usb0p2/veri/dns.txt', b'DNS SUNUCU KAYIT 3\n')
        c.run('ag dns sunucu /diskler/usb0p2/veri/bozuk.txt', b'HATA DNS kayit dosyasi gecersiz\n')

        def sorgu(kimlik, ad, tur, rcode, ip=None, edns=False):
            soru = b''.join(bytes([len(x)]) + x for x in ad.split(b'.')) + b'\0' + struct.pack('!HH', tur, 1)
            veri = struct.pack('!6H', kimlik, 0x100, 1, 0, 0, int(edns)) + soru
            if edns:
                veri += struct.pack('!BHHIH', 0, 41, 1232, 0, 0)
            dgram = udp(ES_IP, KONUK_IP, 53000, 53, veri)
            es.gonder(ethernet(bytes.fromhex(MAC.replace(':', '')), ES_MAC, 0x0800, ipv4(ES_IP, KONUK_IP, 17, dgram)))
            while True:
                p = cerceve_oku(es.al(5))
                if p.kaynak_port == 53:
                    break
            yanit = p.yuk[8:]
            assert p.ip_kaynak == KONUK_IP and p.hedef_port == 53000
            assert struct.unpack_from('!6H', yanit) == (kimlik, 0x8500 | rcode, 1, int(ip is not None), 0, 0), yanit.hex()
            assert yanit[12:12 + len(soru)] == soru
            rr = yanit[12 + len(soru):]
            if ip:
                bek = ip_address(ip).packed
                assert rr == struct.pack('!HHHIH', 0xc00c, tur, 1, 60, len(bek)) + bek, rr.hex()
            else:
                assert not rr, rr.hex()

        sorgu(411, b'KEMGU.test', 1, 0, '192.0.2.7')
        sorgu(412, b'kemgu.test', 28, 0, '2001:db8::7', edns=True)
        sorgu(413, b'a.test', 28, 0)
        sorgu(414, b'yok.test', 1, 3)
        c.run('ag dns sunucu kapat', b'DNS SUNUCU KAPALI\n')
    print('DNS A, AAAA, EDNS sorusu, NODATA, NXDOMAIN ve RA=0 doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
