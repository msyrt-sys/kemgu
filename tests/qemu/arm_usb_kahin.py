"""ARM virt üzerinde gerçek PCI BAR, HID raporu ve USB BOT sektörünü ölç."""
import argparse
from pathlib import Path
import re

from arm_deney_derle import deney_derle
from bekle import bekle, qmp_baglan
from calisma_dizini import calisma_dizini
from dalga12_kahin import Qmp
from qemu_arm import komut, qemu_ac


def fnv(veri):
    toplam = 2166136261
    for b in veri:
        toplam = ((toplam ^ b) * 16777619) & 0xffffffff
    return toplam


def kos(w, imaj, usb, depola):
    w.mkdir()
    disk, seri, soket = (w / ad for ad in ('usb.img', 'seri', 'qmp'))
    veri = bytes((i*37+(i//17)*5)&255 for i in range(512))
    with disk.open('wb') as f:
        f.truncate(4*1024*1024)
        f.seek(17*512)
        f.write(veri)
    seri.touch()
    sec = ['-display', 'none', '-nic', 'none', '-kernel', str(imaj), '-monitor', 'none',
           '-serial', f'file:{seri}', '-qmp', f'unix:{soket},server=on,wait=off']
    if usb:
        sec += ['-device', 'qemu-xhci,id=xhci', '-device', 'usb-kbd,bus=xhci.0']
        if depola:
            sec += ['-drive', f'if=none,format=raw,id=usbdisk,file={disk}',
                    '-device', 'usb-storage,bus=xhci.0,drive=usbdisk']
    argv = komut(sec)
    argv[argv.index('-M')+1] += ',highmem-ecam=off'
    with qemu_ac(argv) as p, qmp_baglan(soket, p) as s, s.makefile('rwb', buffering=0) as f:
        q = Qmp(f, f)

        def bekle_satir(desen):
            son = bekle(desen, seri.read_bytes,
                       lambda b: re.search(desen, b) or b'ARM USB HATA ' in b, sure=15, surec=p)
            assert re.search(desen, son), son
            return son

        if not usb:
            bekle_satir(rb'ARM USB HATA xhci PCI aygiti yok\r?\n')
            return
        if not depola:
            bekle_satir(rb'ARM USB HATA usb depo yok\r?\n')
            return
        ham = bekle_satir(rb'ARM USB HID HAZIR\r?\n')
        pci = [d for b in q.call('query-pci') for d in b['devices'] if d.get('qdev_id') == 'xhci']
        assert len(pci) == 1 and pci[0]['bus'] == 0, pci
        bar = [(r['address'], r['size']) for r in pci[0]['regions'] if r['bar'] == 0]
        assert bar == [(0x10000000, 16384)], pci
        adres = pci[0]['slot']*8+pci[0]['function']
        assert re.search(rb'ARM USB PCI (\d+)', ham)[1] == str(adres).encode(), ham
        for bas, desen in ((True, rb'ARM USB HID BIRAK\r?\n'), (False, rb'ARM USB SEKTOR \d+\r?\n')):
            q.call('input-send-event', {'events': [{'type': 'key', 'data': {
                'key': {'type': 'qcode', 'data': 'x'}, 'down': bas}}]})
            ham = bekle_satir(desen)
        assert re.findall(rb'ARM USB TUS (\d+)', ham) == [b'27', b'0'], ham
        assert int(re.search(rb'ARM USB SEKTOR (\d+)', ham)[1]) == fnv(veri), ham
        print(f'ARM USB BDF=00:{pci[0]["slot"]:02x}.{pci[0]["function"]} BAR={bar[0]} HID=x ve BOT 512 bayt OK')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--derleyici', choices=('kemgu', 'codegen'))
    a = p.parse_args()
    kaynak = Path('runtime/mimari/arm64/kem_usb_hw.kem').read_text(encoding='utf-8')
    with calisma_dizini(prefix='arm-usb-') as tmp:
        w = Path(tmp)
        for ad in (a.derleyici,) if a.derleyici else ('kemgu', 'codegen'):
            kok = w/ad
            kok.mkdir()
            img = deney_derle(kok, 'arm_usb_konuk.kem', kaynak, derleyici=Path('build')/ad)
            kos(kok/'hid-depo', img, True, True)
            kos(kok/'klavye', img, True, False)
            kos(kok/'aygitsiz', img, False, False)
