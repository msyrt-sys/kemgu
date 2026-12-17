"""Seri menü tercihi, kapalı konsolda bile RAM'den gözlenen kabuk ve kalıcılık."""
import os
from pathlib import Path
import sys

from bekle import seri_oku
from dalga12_fat import Fat
from dalga12_kahin import boot, screendump, wait_for
from dalga54_model import tani_disk
from psf_kahin import font_yukle, glif_ciz
from smp_kahin import bellek, sayac, semboller


def menu(q, w, no, derleyici):
    yol = w / 'menu.ppm'
    gen, _, px = screendump(q.f, yol, q.response)
    ad = '5 SERI KONSOL ' + ('OTOMATIK', 'COM1', 'PCI SERI', 'KAPALI')[no]
    font = font_yukle()
    en = 24 * 8
    hedef = [0x17283b] * (en * 16)
    for i, c in enumerate(ad):
        glif_ciz(hedef, en, 16, font, i * 8, 0, ord(c), 0xe6eef5, 0x17283b)
    veri = b''.join(px[(y * gen + 36) * 3:(y * gen + 36 + en) * 3] for y in range(180, 196))
    assert veri == b''.join(p.to_bytes(3, 'big') for p in hedef), ad
    if no == 2 and (d := os.environ.get('D54_EKRAN')):
        from PIL import Image
        Image.open(yol).save(Path(d) / f'menu-{derleyici.name}.png')


def dene(w, derleyici):
    ayar = b'acilis_menu=1\n'
    usb, nvme, sata = tani_disk(w, ayar)
    sim = semboller(w / 'k.elf')
    for tur, no in enumerate((1, 2, 3, 0)):
        pci = w / f'pci{tur}.txt'
        ek = ('-nic', 'none', '-chardev', f'file,id=sol,path={pci}', '-device', 'pci-serial,chardev=sol')
        with boot(w, usb[0], nvme, sata, ag_aygitlari=ek) as (q, p, ser):
            wait_for(p, lambda: b'5 Seri konsol' in seri_oku(ser), seconds=45)
            menu(q, w, tur, derleyici)
            q.call('send-key', {'keys': [{'type': 'qcode', 'data': '5'}]})
            wait_for(p, lambda: b'5 SERI KONSOL ' in seri_oku(ser))
            menu(q, w, no, derleyici)
            q.call('send-key', {'keys': [{'type': 'qcode', 'data': 'ret'}]})
            hazir = b'KABUK_HAZIR\n'

            def basladi():
                if no != 3:
                    return hazir in seri_oku(ser if no == 1 else pci)
                a = sayac(q, w, sim['kgun_adres'])
                if not 0x100000 <= a < 256 * 1024 * 1024 - 8192:
                    return False
                b = bellek(q, w, a, 8192)
                return hazir in b + b[:len(hazir)]

            wait_for(p, basladi, seconds=45)
            if no == 0:
                wait_for(p, lambda: hazir in seri_oku(ser))
            for yol, etkin in ((ser, no in (0, 1)), (pci, no in (0, 2))):
                assert (hazir in seri_oku(yol)) == etkin, (no, yol)
                assert (b'KEMGU-OS UEFI\n' in seri_oku(yol)) == etkin, (no, yol)
            q.call('quit')
            assert p.wait(timeout=5) == 0
        fat = Fat(usb[0].read())
        assert fat.get('/EFI/KEMGU/SERI.CFG') == str(no).encode()
        assert fat.get('/EFI/KEMGU/AYAR.TXT') == ayar
        print('DALGA54 seri tercihi', no, flush=True)


if __name__ == '__main__':
    dene(Path(sys.argv[1]).resolve(), Path(sys.argv[2]))
