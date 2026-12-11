"""Intel NIC kâhini: OVMF, DHCP ve konak loopback HTTP üzerinden doğrulanır."""

import argparse
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'uart'))
from dalga36_pty_qemu import bekle, qemu_pty, uefi_komutu
from ag_acilis_sunucu import sun
from ag_es import dhcp_secenekleri
from dalga12_fat import Fat
from pcap_oku import pcap_kayitlari
from seri_kosucu import SeriKosucu
from surec_imaj import usb_hazirla

VERI = bytes(range(256)) * 7


def dhcp_teli(yol):
    islemler = {}
    with yol.open('rb') as akis:
        for p in pcap_kayitlari(akis):
            if (p.kaynak_port, p.hedef_port) in ((67, 68), (68, 67)):
                b = p.yuk[8:]
                islem = islemler.setdefault(b[4:8], set())
                sec = dhcp_secenekleri(b)
                islem.add(sec[53][0])
    tam = [k for k, turler in islemler.items() if {1, 2, 3, 5} <= turler]
    assert len(tam) >= 2, islemler


def deney(kok, model, bag_kopar=False):
    esp, veri = usb_hazirla(kok, {'indir.elf': (kok / 'indir.elf').read_bytes()})
    http_kok = kok / 'http'
    http_kok.mkdir(exist_ok=True)
    (http_kok / 'CEKIRDEK.ELF').write_bytes(VERI)
    with sun(http_kok, tftp_port=0, http_port=0) as (_, http):
        port = http[1]
        ag = f'user,id=lan,restrict=on,guestfwd=tcp:10.0.2.100:{port}-tcp:127.0.0.1:{port}'
        komut = uefi_komutu(kok) + ['-device', 'qemu-xhci,id=x', '-netdev', ag,
                  '-device', f'{model},id=nic,netdev=lan', '-device', 'usb-kbd,bus=x.0',
                  '-drive', f'file={esp.disk},if=none,id=d,format=raw',
                  '-device', 'usb-storage,bus=x.0,drive=d,bootindex=1']
        if bag_kopar:
            komut += ['-object', f'filter-dump,id=dhcptel,netdev=lan,file={kok}/dhcp.pcap']
        with qemu_pty(kok, komut) as (p, qmp, hedef), (kok / 'intel.jsonl').open('w', encoding='utf-8') as gunluk:
            with SeriKosucu(hedef, gunluk) as seri:
                qmp.call('cont')
                seri.bekle()
                bekle('DHCP kiralı', lambda: seri.komut('ag durum'),
                      lambda s: b'\nDHCP 3 ip 10.0.2.15 ' in s, sure=22, aralik=0.15, surec=p)
                phy = seri.komut('ag phy')
                es = re.search(rb'\nPHY ([^\n]+)\n', phy)
                assert es and es[1] == f'{model} link 1 Mbps 1000 duplex tam BMSR-link 1'.encode(), phy[-500:]
                if bag_kopar:
                    qmp.call('set_link', {'name': 'nic', 'up': False})
                    bekle('taşıyıcı kaybında kira ve DNS temizlendi', lambda: seri.komut('ag durum'),
                          lambda s: b'\nDHCP 0 ip 0.0.0.0 dns 0.0.0.0 ' in s, sure=8, aralik=0.15, surec=p)
                    assert b'link 0 Mbps 0' in seri.komut('ag phy')
                    qmp.call('set_link', {'name': 'nic', 'up': True})
                    bekle('taşıyıcı geri gelince yeni DHCP kirası', lambda: seri.komut('ag durum'),
                          lambda s: b'\nDHCP 3 ip 10.0.2.15 ' in s, sure=25, aralik=0.15, surec=p)
                assert b'\n' + f'indir tamam {len(VERI)}'.encode() in seri.komut(
                    f'indir http://10.0.2.100:{port}/CEKIRDEK.ELF /diskler/usb0p2/intel.bin')
                seri.komut('sync')
    fat = Fat(veri.read())
    assert fat.get('/intel.bin') == VERI
    fat.verify_info()
    if bag_kopar:
        dhcp_teli(kok / 'dhcp.pcap')
        print(f'DHCP {model}: link kapalı/açık, iki ayrı DORA işlemi ve tekrar yerel HTTP', flush=True)
    print(f'INTEL {model}: {es[1].decode()}, DHCP, yerel HTTP, FAT32 birebir', flush=True)


if __name__ == '__main__':
    secenek = argparse.ArgumentParser(description=__doc__)
    secenek.add_argument('kok', type=Path)
    secenek.add_argument('model', choices=('e1000e', 'igb'))
    secenek.add_argument('--bag-kopar', action='store_true')
    a = secenek.parse_args()
    deney(a.kok.resolve(), a.model, a.bag_kopar)
