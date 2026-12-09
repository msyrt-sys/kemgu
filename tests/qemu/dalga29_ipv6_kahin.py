"""Yalnız Unix dgram bağlantılı QEMU'da IPv6 komşu keşfini ölçer."""
from ipaddress import IPv6Address
from pathlib import Path
import struct
import sys
from time import monotonic

from ag_arac_kahin import MAC
from ag_es import ES_MAC, EthernetEs, ethernet, saglama
from dalga12_kahin import boot, wait_for
from pcap_oku import cerceve_oku, pcap_kayitlari
from surec_imaj import imajlar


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


def kos(w):
    usb, nvme, sata = imajlar(w, {})
    konuk, es = yerel(MAC), yerel(ES_MAC)
    grup = komsu_grubu(konuk)
    hedef_mac = b'\x33\x33' + grup[-4:]
    istek = bytes([135, 0]) + bytes(6) + konuk + bytes([1, 1]) + ES_MAC
    pcap = w / 'ndp.pcap'
    with EthernetEs(dizin=w) as hat:
        net = ('-netdev', hat.qemu_netdev(),
               '-device', f'e1000,id=n,netdev=n0,mac={MAC.hex(":")}',
               '-object', f'filter-dump,id=f0,netdev=n0,file={pcap}')
        with boot(w, usb[0], nvme, sata, ag_aygitlari=net) as (_, p, seri):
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
    with pcap.open('rb') as f:
        pcap6 = [p for p in pcap_kayitlari(f) if p.tur == 0x86dd]
    assert sum(p.icmp_tur == 135 for p in pcap6) == 4
    assert [p.yuk for p in pcap6 if p.icmp_tur == 136] == [cevap.yuk, dad.yuk]
    print(f'IPv6 {IPv6Address(konuk)}: 4 NS / 2 NA, atlama/hedef filtresi ve DAD geçti', flush=True)


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
