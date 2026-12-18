"""Yalnız sanal PCI UART girişinden UEFI menüsünü yönet."""
from pathlib import Path
import select
import sys

from ag_iki_konuk import hazir
from bekle import qmp_baglan, seri_oku
from dalga12_fat import Fat
from dalga12_kahin import boot, wait_for
from dalga54_model import tani_disk


def dene(kok, ad, kip, tus, arayuz=2, kara=False):
    w = hazir(kok, ad)
    soket, gunluk = w / 'sol.sock', w / 'sol.log'
    ayar = b'acilis_menu=1\n' + (b'surucu_kapali=sol\n' if kara else b'')
    usb, nvme, sata = tani_disk(w, ayar)
    ek = ('-nic', 'none', '-chardev', f'socket,id=sol,path={soket},server=on,wait=off,logfile={gunluk}',
          '-device', f'pci-serial,chardev=sol,prog_if={arayuz}')
    etkin = arayuz == 2 and not kara
    with boot(w, usb[0], nvme, sata, seri_var=ad != 'tek', ag_aygitlari=ek) as (q, p, ser):
        with qmp_baglan(soket, p) as sol:
            tampon = bytearray()

            def pci():
                while select.select([sol], [], [], 0)[0]:
                    veri = sol.recv(8192)
                    assert veri, 'PCI seri kapandı'
                    tampon.extend(veri)
                return bytes(tampon)

            cikti = pci if etkin else lambda: seri_oku(ser)
            wait_for(p, lambda: b'5 Seri konsol' in cikti() or b'KABUK_HAZIR' in cikti(),
                     seconds=45)
            assert (b'KEMGU ACILIS MENUSU' in pci()) == etkin, ad
            if ad == 'kaydet':
                sol.sendall(b'5')
                wait_for(p, lambda: b'5 SERI KONSOL COM1' in pci())
            sol.sendall(tus)
            if ad == 'yerel':
                q.call('send-key', {'keys': [{'type': 'qcode', 'data': '2'}]})
            son = pci if ad == 'tek' else lambda: seri_oku(ser)
            wait_for(p, lambda: b'KABUK_HAZIR\n' in son(), seconds=45)
            assert b'KEMGU EFI KIP ' + kip + b'\r\n' in cikti(), ad
            assert (b'TANI ACILIS' in son()) == (kip == b'AYRINTILI')
            assert (b'KABUK_HAZIR' in pci()) == (ad == 'tek')
        q.call('quit')
        assert p.wait(timeout=5) == 0
    if ad == 'kaydet':
        assert Fat(usb[0].read()).get('/EFI/KEMGU/SERI.CFG') == b'1'
    print('DALGA54 SOL menü', ad, kip.decode(), flush=True)


if __name__ == '__main__':
    kok = Path(sys.argv[1]).resolve()
    dene(kok, 'tek', b'AYRINTILI', b'x3')
    dene(kok, 'kaydet', b'GUVENLI', b'2')
    dene(kok, 'yasak', b'NORMAL', b'3', kara=True)
    dene(kok, 'yerel', b'GUVENLI', b'3', kara=True)
    dene(kok, 'uyumsuz', b'NORMAL', b'3', arayuz=0)
