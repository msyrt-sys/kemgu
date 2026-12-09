"""AAAA sorgusunu yerel IPv6 DNS eşi ve bağımsız pcap ile sınar."""
from pathlib import Path
import struct
import sys

from ag_arac_kahin import MAC
from ag_es import ES_MAC, EthernetEs
from boru_kahin import BoruConsole
from dalga12_kahin import boot, wait_for
from dalga29_ipv6_kahin import icmp6_frame, paket_al, tasima_frame, yerel
from pcap_oku import pcap_kayitlari
from surec_imaj import imajlar
from ipaddress import IPv6Address

IP = IPv6Address('2001:db8::29').packed


def sorgu(c, hat, komut, ad, var):
    es, konuk = yerel(ES_MAC), yerel(MAC)
    bas = c.ser.stat().st_size
    c.input(komut)
    ns = paket_al(hat, lambda p: p.icmp_tur == 135)
    assert ns.yuk[8:24] == es and ns.ip_kaynak == konuk
    na = bytes((136, 0, 0, 0, 0x60, 0, 0, 0)) + es + bytes((2, 1)) + ES_MAC
    hat.gonder(icmp6_frame(MAC, ES_MAC, es, konuk, 255, na))
    istek = paket_al(hat, lambda p: p.protokol == 17 and p.hedef_port == 53)
    assert (istek.ip_kaynak, istek.ip_hedef) == (konuk, es)
    soru = b''.join(bytes((len(x),)) + x for x in ad.split(b'.')) + b'\0\0\x1c\0\x01'
    kimlik = struct.unpack_from('!H', istek.yuk, 8)[0]
    assert istek.yuk[10:] == struct.pack('!5H', 0x100, 1, 0, 0, 0) + soru

    def cevap(id, bayrak, kayit):
        veri = struct.pack('!6H', id, bayrak, 1, bool(kayit), 0, 0) + soru + kayit
        u = struct.pack('!4H', 53, istek.kaynak_port, len(veri) + 8, 0) + veri
        hat.gonder(tasima_frame(es, konuk, 17, u, 6))

    if var:
        kayit = b'\xc0\x0c' + struct.pack('!HHIH', 28, 1, 60, 16)
        cevap(kimlik ^ 1, 0x8180, kayit + IPv6Address('2001:db8::dead').packed)
        cevap(kimlik, 0x8180, kayit + IP)
        bek = b'AAAA 2001:db8::29\n'
    else:
        cevap(kimlik, 0x8183, b'')
        bek = b'HATA cozumle6 AAAA bulunamadi\n'
    sonuc = wait_for(c.p, lambda: (s if (s := c.ser.read_bytes()[bas:]).endswith(b'KABUK_HAZIR\n') else None))
    assert sonuc == bek + b'KABUK_HAZIR\n', sonuc


def kos(w):
    usb, nvme, sata = imajlar(w, {})
    pcap = w / 'dns6.pcap'
    with EthernetEs(dizin=w) as hat:
        net = ('-netdev', hat.qemu_netdev(), '-device', f'e1000,netdev=n0,mac={MAC.hex(":")}',
               '-object', f'filter-dump,id=dns,netdev=n0,file={pcap}')
        with boot(w, usb[0], nvme, sata, ag_aygitlari=net) as (q, p, seri):
            c = BoruConsole(w, q, p, seri)
            sorgu(c, hat, 'cozumle6 kemgu.test fe80::51:59ff:fe17:1', b'kemgu.test', True)
            sorgu(c, hat, 'cozumle6 yok.test fe80::51:59ff:fe17:1', b'yok.test', False)
    with pcap.open('rb') as f:
        udp = [p for p in pcap_kayitlari(f) if p.protokol == 17 and p.tur == 0x86dd]
    assert [p.hedef_port for p in udp if p.kaynak == MAC] == [53, 53], udp
    assert sum(p.kaynak == ES_MAC and p.kaynak_port == 53 for p in udp) == 3, udp
    print('IPv6 DNS: AAAA, yanlış kimlik, NXDOMAIN ve IPv6 UDP sağlaması doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
