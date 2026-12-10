"""Intel NIC kâhini: OVMF, DHCP ve konak loopback HTTP üzerinden doğrulanır."""

import argparse
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'uart'))
from dalga36_pty_qemu import bekle, qemu_pty, uefi_komutu
from ag_acilis_sunucu import sun
from dalga12_fat import Fat
from seri_kosucu import SeriKosucu
from surec_imaj import usb_hazirla

VERI = bytes(range(256)) * 7


def deney(kok, model):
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
        with qemu_pty(kok, komut) as (p, qmp, hedef), (kok / 'intel.jsonl').open('w', encoding='utf-8') as gunluk:
            with SeriKosucu(hedef, gunluk) as seri:
                qmp.call('cont')
                seri.bekle()
                bekle('DHCP kiralı', lambda: seri.komut('ag durum'),
                      lambda s: b'\nDHCP 3 ip 10.0.2.15 ' in s, sure=22, aralik=0.15, surec=p)
                phy = seri.komut('ag phy')
                es = re.search(rb'\nPHY ([^\n]+)\n', phy)
                assert es and es[1] == f'{model} link 1 Mbps 1000 duplex tam BMSR-link 1'.encode(), phy[-500:]
                assert b'\n' + f'indir tamam {len(VERI)}'.encode() in seri.komut(
                    f'indir http://10.0.2.100:{port}/CEKIRDEK.ELF /diskler/usb0p2/intel.bin')
                seri.komut('sync')
    fat = Fat(veri.read())
    assert fat.get('/intel.bin') == VERI
    fat.verify_info()
    print(f'INTEL {model}: {es[1].decode()}, DHCP, yerel HTTP, FAT32 birebir', flush=True)


if __name__ == '__main__':
    secenek = argparse.ArgumentParser(description=__doc__)
    secenek.add_argument('kok', type=Path)
    secenek.add_argument('model', choices=('e1000e', 'igb'))
    a = secenek.parse_args()
    deney(a.kok.resolve(), a.model)
