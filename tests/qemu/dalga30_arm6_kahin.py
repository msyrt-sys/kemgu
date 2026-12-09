"""ARM virtio-net üzerinde bağımsız IPv6 Ethernet eşi ve pcap kâhini."""
from ipaddress import IPv6Address
from pathlib import Path
from queue import Queue
import struct
import subprocess
from threading import Event, Thread
from time import monotonic

from ag_arm_derle import derle
from ag_es import ES_MAC, EthernetEs
from arm_kabuk_parite import ArmKabuk, ISTEM
from bekle import bekle
from calisma_dizini import calisma_dizini
from dalga12_imaj import DATA, ESP, gpt
from dalga29_ipv6_kahin import icmp6_frame, komsu_grubu, ra, yerel
from pcap_oku import cerceve_oku, pcap_kayitlari
from qemu_arm import komut, qemu_ac
from surec_imaj import dosyali_fat

MAC = bytes.fromhex('525400123456')
KONUK = yerel(MAC)
ES = yerel(ES_MAC)


def paket(kuyruk, tur, sure=4):
    son = monotonic() + sure
    while (kalan := son - monotonic()) > 0:
        p = kuyruk.get(timeout=kalan)
        if p.icmp_tur == tur:
            return p
    raise AssertionError(f'ICMPv6 tür {tur} gelmedi')


def ping(c, hat, kuyruk, gecerli):
    assert IPv6Address(ES) == IPv6Address('fe80::51:59ff:fe17:1')
    c.yaz(b'ping6 fe80::51:59ff:fe17:1\n')
    ns = paket(kuyruk, 135)
    grup = komsu_grubu(ES)
    assert (ns.hedef, ns.ip_hedef, ns.ip_kaynak, ns.ham[21]) == (b'\x33\x33' + grup[-4:], grup, KONUK, 255)
    assert ns.yuk[8:] == ES + bytes((1, 1)) + MAC
    na = bytes((136, 0, 0, 0, 0x60, 0, 0, 0)) + ES + bytes((2, 1)) + ES_MAC
    hat.gonder(icmp6_frame(MAC, ES_MAC, ES, KONUK, 255, na))
    echo = paket(kuyruk, 128)
    kimlik, sira = struct.unpack_from('!HH', echo.yuk, 4)
    assert (echo.hedef, echo.ip_kaynak, echo.ip_hedef, sira, echo.yuk[8:]) == (ES_MAC, KONUK, ES, 1, b'KEMGUIP6')
    kimlik = kimlik if gecerli else kimlik ^ 1
    yanit = struct.pack('!BBHHH', 129, 0, 0, kimlik, sira) + echo.yuk[8:]
    hat.gonder(icmp6_frame(MAC, ES_MAC, ES, KONUK, 64, yanit))
    cikti = c.bekle(ISTEM)
    beklenen = f'PING6 {IPv6Address(ES)} '.encode() if gecerli else b'HATA ping6 yanki zaman asimi'
    assert beklenen in cikti, cikti


def kos(w, cekirdek):
    w.mkdir()
    seri, pcap = w / 'seri', w / 'tel.pcap'
    esp, veri, disk = (w / ad for ad in ('esp.fat', 'veri.fat', 'disk.img'))
    dosyali_fat(esp, {})
    dosyali_fat(veri, {})
    gpt(disk, [(esp, 0, ESP), (veri, 0, DATA)])
    dur = Event()
    kuyruk = Queue()
    hatalar = []
    with EthernetEs(dizin=w) as hat, seri.open('wb') as f:
        def tel():
            try:
                while not dur.is_set():
                    try:
                        ham = hat.al(.05)
                    except TimeoutError:
                        continue
                    p = cerceve_oku(ham)
                    if p.tur == 0x86dd:
                        kuyruk.put(p)
                    elif yanit := hat.yanit(ham):
                        hat.gonder(yanit)
            except Exception as e:
                hatalar.append(e)

        argv = komut(['-display', 'none', '-monitor', 'none', '-kernel', str(cekirdek), '-serial', 'stdio',
                      '-global', 'virtio-mmio.force-legacy=false',
                      '-drive', f'file={disk},format=raw,if=none,id=d0', '-device', 'virtio-blk-device,drive=d0',
                      '-netdev', hat.qemu_netdev(),
                      '-device', f'virtio-net-device,netdev=n0,mac={MAC.hex(":")}',
                      '-object', f'filter-dump,id=tel,netdev=n0,file={pcap}'])
        with qemu_ac(argv, stdin=subprocess.PIPE, stdout=f) as p:
            isci = Thread(target=tel)
            isci.start()
            try:
                c = ArmKabuk(seri, p)
                c.bekle(ISTEM)
                assert f'IPv6 {IPv6Address(KONUK)}/64\n'.encode() in c.komut('ag adres')
                rs = paket(kuyruk, 133)
                assert rs.ip_hedef == IPv6Address('ff02::2').packed and rs.ham[21] == 255
                assert rs.ip_kaynak == KONUK and rs.yuk[8:] == bytes((1, 1)) + MAC
                grup = komsu_grubu(KONUK)
                hedef_mac = b'\x33\x33' + grup[-4:]
                ns = bytes((135, 0)) + bytes(6) + KONUK + bytes((1, 1)) + ES_MAC
                hat.gonder(icmp6_frame(hedef_mac, ES_MAC, ES, grup, 64, ns))
                hat.gonder(icmp6_frame(hedef_mac, ES_MAC, ES, grup, 255, ns))
                na = paket(kuyruk, 136)
                assert (na.ip_kaynak, na.ip_hedef, na.ham[21], na.yuk[8:]) == (KONUK, ES, 255, KONUK + bytes((2, 1)) + MAC)
                ping(c, hat, kuyruk, True)
                ping(c, hat, kuyruk, False)

                ra(hat, ES, IPv6Address('2001:db8:0:bad::').packed, 63)
                onek = IPv6Address('2001:db8:0:cafe::').packed
                aday = onek[:8] + KONUK[8:]
                ra(hat, ES, onek, 64)
                dad = paket(kuyruk, 135)
                assert dad.ip_kaynak == bytes(16) and dad.yuk[8:] == aday
                na = bytes((136, 0, 0, 0, 0x20, 0, 0, 0)) + aday + bytes((2, 1)) + ES_MAC
                hat.gonder(icmp6_frame(bytes.fromhex('333300000001'), ES_MAC, aday, IPv6Address('ff02::1').packed, 255, na))

                # DAD bekleme süresi dolduktan sonra çakışan adres görünmemeli.
                dur.wait(1.1)
                assert c.komut('ag adres').count(b'IPv6 ') == 1

                onek = IPv6Address('2001:db8:1234:56::').packed
                adres = onek[:8] + KONUK[8:]
                ra(hat, ES, onek, 64)
                dad = paket(kuyruk, 135)
                assert dad.ip_kaynak == bytes(16) and dad.yuk[8:] == adres
                satir = f'IPv6 {IPv6Address(adres)}/64\n'.encode()
                cikti = bekle('ARM SLAAC DAD', lambda: c.komut('ag adres'), lambda z: satir in z, sure=4, surec=p)
                assert str(IPv6Address(aday)).encode() not in cikti
                uzak = onek[:-1] + b'\x01'
                echo = struct.pack('!BBHHH', 128, 0, 0, 55, 1) + b'ARM SLAAC'
                hat.gonder(icmp6_frame(MAC, ES_MAC, uzak, adres, 64, echo))
                yanit = paket(kuyruk, 129)
                assert (yanit.ip_kaynak, yanit.ip_hedef, yanit.yuk[4:]) == (adres, uzak, echo[4:])
                c.komut('ping6 ::gg', b'HATA ping6 IPv6 adresi\n')
            finally:
                dur.set()
                isci.join()

    assert not hatalar, hatalar
    with pcap.open('rb') as f:
        cikis = [p for p in pcap_kayitlari(f) if p.kaynak == MAC and p.tur == 0x86dd]
    assert [p.icmp_tur for p in cikis] == [133, 136, 135, 128, 135, 128, 135, 135, 129]
    print(f'ARM IPv6 {IPv6Address(adres)}/64: RS, ND, ping6, geçersiz yankı, DAD ve tel sayıları eşit', flush=True)


if __name__ == '__main__':
    with calisma_dizini(prefix='d30-arm6-') as td:
        w = Path(td)
        hatalar = []
        for ad in ('kemgu', 'codegen'):
            try:
                imaj = derle(w / ad, Path('build') / ad, Path('build/kem_os_comb.kem'))
                kos(w / (ad + '-kos'), imaj)
            except Exception as e:
                print(f'{ad}: {e!r}', flush=True)
                hatalar.append(e)
        assert not hatalar, hatalar
