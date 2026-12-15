"""PCI 16550 üzerinden çekirdek günlüğü ve kabuk girdi/çıktısı."""

from pathlib import Path
import select
import sys

from ag_iki_konuk import hazir
from bekle import bekle, qmp_baglan, seri_oku
from dalga12_kahin import boot
from smp_kahin import sayac, semboller
from surec_imaj import imajlar


HAZIR = b'KABUK_HAZIR\n'


def dene(kok, ad, com1, arayuz):
    w = hazir(kok, ad)
    soket = w / 'sol.sock'
    gunluk = w / 'sol.log'
    usb, nvme, sata = imajlar(w, {})
    aygitlar = ('-nic', 'none', '-chardev',
                f'socket,id=sol,path={soket},server=on,wait=off,logfile={gunluk}',
                '-device', f'pci-serial,chardev=sol,prog_if={arayuz}')
    with boot(w, usb[0], nvme, sata, seri_var=com1, ag_aygitlari=aygitlar) as (q, p, ser):
        with qmp_baglan(soket, p) as seri:
            sim = semboller(w / 'k.elf')
            biriken = bytearray()

            def oku():
                while select.select([seri], [], [], 0)[0]:
                    parca = seri.recv(8192)
                    assert parca, 'PCI seri bağlantısı kapandı'
                    biriken.extend(parca)
                return bytes(biriken) if arayuz == 2 else seri_oku(ser)

            ilk = bekle('Kabuk hazır', oku, lambda b: HAZIR in b, sure=45, surec=p)
            if arayuz != 2:
                assert HAZIR not in biriken
                assert sayac(q, w, sim['kem_uart_pci_port'], 4) == 0
            else:
                assert b'KEMGU-OS UEFI\n' in ilk, ilk
                assert sayac(q, w, sim['kem_uart_pci_port'], 4) >= 256
                seri.sendall(b'echo dalga46-sol\r')
                son = bekle('PCI seri kabuk yanıtı', lambda: oku()[len(ilk):],
                            lambda b: HAZIR in b, sure=10, surec=p)
                assert b'\ndalga46-sol\n' in son, son
                if com1:
                    assert b'\ndalga46-sol\n' in seri_oku(ser)
                else:
                    assert sayac(q, w, sim['kem_uart_durum'], 4) == 2
        q.call('quit')
        assert p.wait(timeout=5) == 0
    print(f'DALGA46 PCI 16550 {ad} tamam', flush=True)


if __name__ == '__main__':
    kok = Path(sys.argv[1]).resolve()
    dene(kok, 'sol', False, 2)
    dene(kok, 'cift', True, 2)
    dene(kok, 'uyumsuz', True, 0)
