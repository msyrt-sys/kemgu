"""Yalnız Unix dgram bağlantılı QEMU'da IPv6 komşu keşfini ölçer."""
from ipaddress import IPv6Address
import os
from pathlib import Path
import struct
import sys
from time import monotonic

from ag_arac_kahin import MAC, komut
from ag_es import ES_MAC, EthernetEs, ethernet, saglama
from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot, wait_for
from pcap_oku import cerceve_oku, pcap_kayitlari
from surec_imaj import imajlar
from surec_elf import derle


def yerel(mac):
    iid = bytes((mac[0] ^ 2,)) + mac[1:3] + bytes.fromhex('fffe') + mac[3:]
    return IPv6Address('fe80::').packed[:8] + iid


def komsu_grubu(adres):
    return IPv6Address('ff02::1:ff00:0').packed[:13] + adres[-3:]


def icmp6_frame(hmac, kmac, kaynak, hedef, atlama, yuk):
    boy = len(yuk)
    sozde = struct.pack('!16s16sI3xB', kaynak, hedef, boy, 58)
    yuk = yuk[:2] + struct.pack('!H', saglama(sozde + yuk)) + yuk[4:]
    ip = struct.pack('!IHBB16s16s', 6 << 28, boy, 58, atlama, kaynak, hedef)
    return ethernet(hmac, kmac, 0x86dd, ip + yuk)


def paket_al(hat, kosul, sure=5):
    son = monotonic() + sure
    while (kalan := son - monotonic()) > 0:
        p = cerceve_oku(hat.al(kalan))
        if kosul(p):
            return p
    raise TimeoutError('beklenen IPv6 çerçevesi alınamadı')


def ping(c, hat, konuk, es, gecerli):
    bas = c.ser.stat().st_size
    c.input('ping6 fe80::51:59ff:fe17:1')
    ns = paket_al(hat, lambda paket: paket.icmp_tur == 135)
    grup = komsu_grubu(es)
    assert (ns.hedef, ns.ip_hedef, ns.ip_kaynak, ns.ham[21]) == (b'\x33\x33' + grup[-4:], grup, konuk, 255)
    assert ns.yuk[8:] == es + bytes((1, 1)) + MAC
    na = bytes((136, 0, 0, 0, 0x60, 0, 0, 0)) + es + bytes((2, 1)) + ES_MAC
    hat.gonder(icmp6_frame(MAC, ES_MAC, es, konuk, 255, na))
    echo = paket_al(hat, lambda paket: paket.icmp_tur == 128)
    assert (echo.hedef, echo.ip_kaynak, echo.ip_hedef) == (ES_MAC, konuk, es)
    kimlik, sira = struct.unpack_from('!HH', echo.yuk, 4)
    assert sira == 1 and echo.yuk[8:] == b'KEMGUIP6'
    if not gecerli:
        kimlik ^= 1
    yanit = struct.pack('!BBHHH', 129, 0, 0, kimlik, sira) + echo.yuk[8:]
    hat.gonder(icmp6_frame(MAC, ES_MAC, es, konuk, 64, yanit))
    seri = wait_for(c.p, lambda: (x if (x := c.ser.read_bytes()[bas:]).endswith(b'KABUK_HAZIR\n') else None), seconds=6)
    if gecerli:
        assert f'PING6 {IPv6Address(es)} '.encode() in seri, seri
    else:
        assert b'HATA ping6 yanki zaman asimi' in seri, seri


def ra(hat, es, onek, uzunluk):
    bas = struct.pack('!BBHBBHII', 134, 0, 0, 64, 0, 180, 0, 0)
    bilgi = struct.pack('!BBBBIII16s', 3, 4, uzunluk, 0xc0, 3600, 900, 0, onek)
    h = IPv6Address('ff02::1').packed
    hat.gonder(icmp6_frame(bytes.fromhex('333300000001'), ES_MAC, es, h, 255, bas + bilgi))


def slaac(c, hat, konuk, es):
    komut(c, 'ag ayarla 192.0.2.2/24 192.0.2.1')
    adresler = komut(c, 'ag adres')
    assert b'IPv4 192.0.2.2/24\n' in adresler
    assert f'IPv6 {IPv6Address(konuk)}/64\n'.encode() in adresler
    assert adresler.count(b'IPv6 ') == 1, adresler

    def onek_durumu(ad):
        return int.from_bytes(c.mem(c.symbols['ag_ip6_onek'], 8), 'little') == int.from_bytes(ad[:8], 'big')

    ra(hat, es, IPv6Address('2001:db8:0:bad::').packed, 63)
    onek = IPv6Address('2001:db8:0:cafe::').packed
    aday = onek[:8] + konuk[8:]
    ra(hat, es, onek, 64)
    ns = paket_al(hat, lambda paket: paket.icmp_tur == 135)
    assert ns.ip_kaynak == bytes(16) and ns.yuk[8:] == aday, ns
    wait_for(c.p, lambda: onek_durumu(aday), seconds=5)
    na = bytes((136, 0, 0, 0, 0x20, 0, 0, 0)) + aday + bytes((2, 1)) + ES_MAC
    hat.gonder(icmp6_frame(bytes.fromhex('333300000001'), ES_MAC, aday,
                          IPv6Address('ff02::1').packed, 255, na))
    wait_for(c.p, lambda: onek_durumu(bytes(16)), seconds=5)
    assert komut(c, 'ag adres').count(b'IPv6 ') == 1, 'DAD çakışması adresi kaldırmadı'

    onek = IPv6Address('2001:db8:1234:56::').packed
    adres = onek[:8] + konuk[8:]
    ra(hat, es, onek, 64)
    ns = paket_al(hat, lambda paket: paket.icmp_tur == 135)
    assert ns.ip_kaynak == bytes(16) and ns.yuk[8:] == adres, ns
    wait_for(c.p, lambda: onek_durumu(adres), seconds=5)
    wait_for(c.p, lambda: int.from_bytes(c.mem(c.symbols['ag_ip6_aday_son'], 8), 'little') == 0, seconds=5)
    assert f'IPv6 {IPv6Address(adres)}/64\n'.encode() in komut(c, 'ag adres')
    uzak = onek[:-1] + bytes((1,))
    echo = struct.pack('!BBHHH', 128, 0, 0, 55, 1) + b'SLAAC'
    hat.gonder(icmp6_frame(MAC, ES_MAC, uzak, adres, 64, echo))
    yanit = paket_al(hat, lambda paket: paket.icmp_tur == 129)
    assert (yanit.ip_kaynak, yanit.ip_hedef, yanit.yuk[4:]) == (adres, uzak, echo[4:])
    return adres


def tasima_frame(kaynak, hedef, protokol, yuk, kontrol_ofs):
    sozde = struct.pack('!16s16sI3xB', kaynak, hedef, len(yuk), protokol)
    kontrol = saglama(sozde + yuk)
    if protokol == 17 and kontrol == 0:
        kontrol = 65535
    yuk = yuk[:kontrol_ofs] + struct.pack('!H', kontrol) + yuk[kontrol_ofs + 2:]
    ip = struct.pack('!IHBB16s16s', 6 << 28, len(yuk), protokol, 64, kaynak, hedef)
    return ethernet(MAC, ES_MAC, 0x86dd, ip + yuk)


def udp6(hat, c, konuk, es):
    komut(c, 'ag yanki')
    veri = b'IPv6-UDP-tek'
    for hedef in (9001, 9000):
        bas = struct.pack('!4H', 18001, hedef, 8 + len(veri), 0)
        hat.gonder(tasima_frame(es, konuk, 17, bas + veri, 6))
    yanit = paket_al(hat, lambda paket: paket.protokol == 17 and paket.ip_kaynak == konuk)
    assert (yanit.kaynak_port, yanit.hedef_port, yanit.yuk[8:]) == (9000, 18001, veri)


def http6(c, hat, konuk, es):
    komut(c, 'bagla --yazilabilir usb0p2')
    komut(c, 'cd /diskler/usb0p2')
    govde = 'yerel IPv6 aktarımı\n'.encode()
    port = 8123
    bas = c.ser.stat().st_size
    c.input('indir http://[fe80::51:59ff:fe17:1]:8123/veri v6.txt')
    ns = paket_al(hat, lambda paket: paket.icmp_tur == 135)
    assert ns.yuk[8:24] == es and ns.ip_kaynak == konuk
    na = bytes((136, 0, 0, 0, 0x60, 0, 0, 0)) + es + bytes((2, 1)) + ES_MAC
    hat.gonder(icmp6_frame(MAC, ES_MAC, es, konuk, 255, na))
    syn = paket_al(hat, lambda paket: paket.protokol == 6 and paket.hedef_port == port)
    assert syn.ip_kaynak == konuk and syn.ip_hedef == es and syn.bayrak == 2
    assert syn.yuk[20:24] == struct.pack('!BBH', 2, 4, 1440)

    def tcp_yolla(sira, onay, bayrak, veri=b'', secenek=b''):
        baslik = struct.pack('!HHIIBBHHH', port, syn.kaynak_port, sira, onay,
                             (5 + len(secenek) // 4) << 4, bayrak, 8192, 0, 0)
        hat.gonder(tasima_frame(es, konuk, 6, baslik + secenek + veri, 16))

    tcp_yolla(341, (syn.sira + 1) & 0xffffffff, 18, secenek=struct.pack('!BBH', 2, 4, 1440))
    istek = paket_al(hat, lambda paket: paket.protokol == 6 and paket.hedef_port == port and
                     len(paket.yuk) > (paket.yuk[12] >> 4) * 4)
    yuk = istek.yuk[(istek.yuk[12] >> 4) * 4:]
    assert yuk.startswith(b'GET /veri HTTP/1.1\r\n') and b'Host: [fe80::51:59ff:fe17:1]:8123\r\n' in yuk
    yanit = b'HTTP/1.1 200 OK\r\nConnection: close\r\nContent-Length: %d\r\n\r\n' % len(govde) + govde
    tcp_yolla(342, (istek.sira + len(yuk)) & 0xffffffff, 25, yanit)
    bitis = paket_al(hat, lambda paket: paket.protokol == 6 and paket.hedef_port == port and paket.bayrak & 1)
    assert bitis.onay == 343 + len(yanit)
    tcp_yolla(343 + len(yanit), (bitis.sira + 1) & 0xffffffff, 16)
    seri = wait_for(c.p, lambda: (x if (x := c.ser.read_bytes()[bas:]).endswith(b'KABUK_HAZIR\n') else None), seconds=8)
    assert b'indir tamam %d\n' % len(govde) in seri and b'cikis=0]' in seri, seri
    return govde


def kos(w):
    indir = w / 'indir.elf'
    derle(os.environ['SUREC_KAHIN_DERLEYICI'], Path('test/kullanici/indir.kem'), indir)
    usb, nvme, sata = imajlar(w, {'indir.elf': indir.read_bytes()})
    konuk, es = yerel(MAC), yerel(ES_MAC)
    grup = komsu_grubu(konuk)
    hedef_mac = b'\x33\x33' + grup[-4:]
    istek = bytes([135, 0]) + bytes(6) + konuk + bytes([1, 1]) + ES_MAC
    pcap = w / 'ndp.pcap'
    with EthernetEs(dizin=w) as hat:
        net = ('-netdev', hat.qemu_netdev(),
               '-device', f'e1000,id=n,netdev=n0,mac={MAC.hex(":")}',
               '-object', f'filter-dump,id=f0,netdev=n0,file={pcap}')
        with boot(w, usb[0], nvme, sata, ag_aygitlari=net) as (q, p, seri):
            wait_for(p, lambda: b'KABUK_HAZIR\n' in seri.read_bytes(), seconds=35)

            # Sağlaması geçerli olsa da hatalı atlama ve yanlış hedefe yanıt verilmez.
            hat.gonder(icmp6_frame(hedef_mac, ES_MAC, es, grup, 64, istek))
            yanlis = IPv6Address('fe80::42').packed
            yanlis_grup = komsu_grubu(yanlis)
            hat.gonder(icmp6_frame(b'\x33\x33' + yanlis_grup[-4:], ES_MAC, es, yanlis_grup,
                                   255, istek[:8] + yanlis + istek[24:]))
            hat.gonder(icmp6_frame(hedef_mac, ES_MAC, es, grup, 255, istek))
            cevap = paket_al(hat, lambda c: c.icmp_tur == 136)
            assert (cevap.kaynak, cevap.hedef, cevap.ip_kaynak, cevap.ip_hedef) == (MAC, ES_MAC, konuk, es)
            assert cevap.ham[21] == 255 and cevap.yuk[4:] == b'\x60' + bytes(3) + konuk + bytes([2, 1]) + MAC

            # DAD isteğinin hedefi tüm düğümler, Solicited biti sıfırdır.
            hat.gonder(icmp6_frame(hedef_mac, ES_MAC, bytes(16), grup, 255, istek[:24]))
            dad = paket_al(hat, lambda c: c.icmp_tur == 136)
            assert dad.hedef == bytes.fromhex('333300000001')
            assert dad.ip_hedef == IPv6Address('ff02::1').packed and dad.yuk[4] == 0x20
            c = BoruConsole(w, q, p, seri)
            ping(c, hat, konuk, es, True)
            ping(c, hat, konuk, es, False)
            # Konuk gelen Echo Request'i de tek sayıda yük baytı ile yansıtır.
            echo = struct.pack('!BBHHH', 128, 0, 0, 828, 25) + b'konuk'
            hat.gonder(icmp6_frame(MAC, ES_MAC, es, konuk, 64, echo))
            yansima = paket_al(hat, lambda paket: paket.icmp_tur == 129)
            assert yansima.yuk[4:] == echo[4:] and yansima.ip_hedef == es
            adres = slaac(c, hat, konuk, es)
            udp6(hat, c, konuk, es)
            govde = http6(c, hat, konuk, es)
            assert b'indir hata -22' in komut(c, 'indir http://[::gg]/veri yok.txt')
    assert Fat(usb[1].read()).get('/v6.txt') == govde
    with pcap.open('rb') as f:
        pcap6 = [p for p in pcap_kayitlari(f) if p.tur == 0x86dd]
    assert sum(p.icmp_tur == 135 and p.kaynak == ES_MAC for p in pcap6) == 4
    assert [p.yuk for p in pcap6 if p.icmp_tur == 136 and p.kaynak == MAC] == [cevap.yuk, dad.yuk]
    assert sum(p.icmp_tur == 128 and p.kaynak == MAC for p in pcap6) == 2
    assert sum(p.icmp_tur == 129 and p.kaynak == MAC for p in pcap6) == 2
    assert sum(p.icmp_tur == 134 and p.kaynak == ES_MAC for p in pcap6) == 3
    assert sum(p.icmp_tur == 135 and p.kaynak == MAC and p.ip_kaynak == bytes(16) for p in pcap6) == 2
    assert sum(p.protokol == 17 and p.kaynak == MAC for p in pcap6) == 1
    assert any(p.protokol == 6 and p.kaynak == MAC and p.bayrak == 2 for p in pcap6)
    print('IPv6 UDP yankı ve TCP üzerinden indir: pcap sağlamaları ve FAT baytları eşit', flush=True)
    print(f'SLAAC {IPv6Address(adres)}/64: /63 reddi, DAD çakışma ve olumlu Echo onaylandı', flush=True)
    print(f'IPv6 {IPv6Address(konuk)}: NDP, DAD, ping6, yanlış Echo kimliği ve tek baytlı dolgu geçti', flush=True)


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
