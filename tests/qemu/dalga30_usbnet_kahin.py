"""Gerçek QEMU CDC-ECM'de DHCP, ICMP, HTTP ve statik IPv4 yeniden bağlama."""
from pathlib import Path
import os
import sys

from ag_arac_kahin import komut
from ag_http_ham_es import ham_depo
from ag_http_kahin import HttpKonsol
from ag_usb_kahin import AYGIT_MAC, KONUK_MAC
from dalga12_fat import Fat
from dalga12_kahin import boot, fsck, wait_for
from pcap_oku import pcap_kayitlari
from surec_elf import derle
from surec_imaj import imajlar


def kos(w):
    prog = {}
    for ad in ('ping', 'indir'):
        elf = w / f'{ad}.elf'
        derle(os.environ['SUREC_KAHIN_DERLEYICI'], Path(f'test/kullanici/{ad}.kem'), elf)
        prog[elf.name] = elf.read_bytes()
    depo = w / 'depo'
    depo.mkdir()
    veri = bytes(range(256)) * 32
    (depo / 'veri.bin').write_bytes(veri)
    for ad in ('paketler.txt', 'hesapla.elf'):
        (depo / ad).touch()
    u, n, s = imajlar(w, prog)
    pcap = w / 'usbnet.pcap'
    with ham_depo(depo, KONUK_MAC) as (hat, istek):
        args = ('-netdev', hat.qemu_netdev(), '-device', f'usb-net,id=ecm,bus=x.0,port=4,netdev=n0,mac={AYGIT_MAC}',
                '-object', f'filter-dump,id=filtre,netdev=n0,file={pcap}')
        with boot(w, u[0], n, s, ag_aygitlari=args) as (q, p, seri):
            c = HttpKonsol(w, q, p, seri)
            def kira():
                return int.from_bytes(c.mem(c.sayi('ag_l5'), 4), 'little')

            wait_for(p, lambda: kira() == 3, seconds=25)
            assert b'PING alinan 1 / 1' in komut(c, 'ping 192.0.2.1 1 0 1000')
            assert b'AG AYAR OK' in komut(c, 'ag ayarla 192.0.2.2/24 192.0.2.1')
            q.call('device_del', {'id': 'ecm'})
            wait_for(p, lambda: c.sayi('be_kayit') == 0, seconds=15)
            assert b'DHCP 0 ip 0.0.0.0' in komut(c, 'ag durum')
            q.call('device_add', {'driver': 'usb-net', 'id': 'ecm', 'bus': 'x.0', 'port': '4', 'netdev': 'n0', 'mac': AYGIT_MAC})
            wait_for(p, lambda: c.sayi('be_bagli') == 1, seconds=15)
            durum = komut(c, 'ag durum')
            assert b'DHCP 0 ip 192.0.2.2' in durum, durum
            assert b'PING alinan 1 / 1' in komut(c, 'ping 192.0.2.1 1 0 1000')
            komut(c, 'bagla --yazilabilir usb0p2')
            assert b'indir tamam 8192' in komut(c, 'indir http://192.0.2.1:8016/veri.bin /diskler/usb0p2/veri.bin')
            komut(c, 'sync')
            c.expected = c.output()
            c.shutdown()
    assert istek == ['/veri.bin'], istek
    assert Fat(u[1].read()).get('/veri.bin') == veri
    fsck(w, u[1], 'cdc-ecm')
    with pcap.open('rb') as f:
        paket = list(pcap_kayitlari(f))
    assert sum(x.kaynak == KONUK_MAC and x.hedef_port == 67 for x in paket) == 2
    assert sum(x.kaynak == KONUK_MAC and x.icmp_tur == 8 for x in paket) == 2
    print('CDC-ECM DHCP, ICMP, indir ve sök/tak statik IPv4 geçti')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
